//! Motor seguro de calculadoras: interpreta as fórmulas do schema.json oficial
//! (subconjunto de funções estilo Excel) sem `eval` e sem execução de código.
//!
//! Funções suportadas: IF, IFERROR, ISNUMBER, NOT, AND, OR, ROUND, ROUNDUP,
//! SQRT, ABS, MAX, MIN, SUM, POWER, MOD. Operadores: + - * / ^ & = <> < > <= >=.
//! Referências `{chave}` vêm de entradas/saídas/memória; identificadores como
//! `CFG_ABC_A` vêm dos parâmetros do sistema; `{__total_estoque}` é injetado
//! pelo backend a partir dos saldos derivados de estoque.

use crate::error::{AppError, AppResult};
use crate::meta::CALCULATORS_JSON;
use serde::{Deserialize, Serialize};
use serde_json::{json, Map, Value};
use std::collections::HashMap;
use std::sync::OnceLock;

#[derive(Deserialize, Serialize, Clone, Debug)]
pub struct CalcInput {
    pub key: String,
    pub label: String,
    #[serde(default)]
    pub unit: Option<String>,
    #[serde(default)]
    pub default: Option<Value>,
    #[serde(default)]
    pub fmt: Option<String>,
    #[serde(default)]
    pub desc: Option<String>,
    #[serde(default)]
    pub min: Option<f64>,
    #[serde(default)]
    pub max: Option<f64>,
    #[serde(default)]
    pub options: Option<Vec<String>>,
    #[serde(default)]
    pub example: Option<String>,
}

#[derive(Deserialize, Serialize, Clone, Debug, Default)]
pub struct CalcOutputDef {
    pub key: String,
    pub label: String,
    #[serde(default)]
    pub unit: Option<String>,
    #[serde(default)]
    pub formula: Option<String>,
    #[serde(default)]
    pub formula_text: Option<String>,
    #[serde(default)]
    pub fmt: Option<String>,
    #[serde(default)]
    pub desc: Option<String>,
    #[serde(default)]
    pub bold: bool,
}

#[derive(Deserialize, Serialize, Clone, Debug)]
pub struct CalculatorDef {
    pub code: String,
    #[serde(default)]
    pub sheet: Option<String>,
    pub title: String,
    pub category: String,
    #[serde(default)]
    pub objective: Option<String>,
    #[serde(default)]
    pub inputs: Vec<CalcInput>,
    #[serde(default)]
    pub outputs: Vec<CalcOutputDef>,
    #[serde(default)]
    pub memory: Vec<CalcOutputDef>,
    #[serde(default)]
    pub interpretation: Option<String>,
    #[serde(default)]
    pub example: Option<String>,
    #[serde(default)]
    pub warnings: Vec<String>,
}

// ------------------------------------------------------------------ AST & parser

#[derive(Debug, Clone, PartialEq)]
pub enum Val {
    Num(f64),
    Txt(String),
    Bool(bool),
    Empty,
}

#[derive(Debug, Clone, Copy, PartialEq)]
enum UnOp {
    Neg,
}

#[derive(Debug, Clone, Copy, PartialEq)]
enum BinOp {
    Add,
    Sub,
    Mul,
    Div,
    Pow,
    Concat,
    Eq,
    Ne,
    Lt,
    Le,
    Gt,
    Ge,
}

#[derive(Debug, Clone)]
enum Expr {
    Num(f64),
    Txt(String),
    Ref(String),
    Ident(String),
    Unary(UnOp, Box<Expr>),
    Binary(BinOp, Box<Expr>, Box<Expr>),
    Call(String, Vec<Expr>),
}

#[derive(Debug, Clone, PartialEq)]
enum Tok {
    Num(f64),
    Txt(String),
    Ref(String),
    Ident(String),
    LParen,
    RParen,
    Comma,
    Op(&'static str),
}

fn tokenize(src: &str) -> Result<Vec<Tok>, String> {
    let chars: Vec<char> = src.chars().collect();
    let mut i = 0usize;
    let mut out = Vec::new();
    while i < chars.len() {
        let c = chars[i];
        if c.is_whitespace() {
            i += 1;
            continue;
        }
        match c {
            '(' => {
                out.push(Tok::LParen);
                i += 1;
            }
            ')' => {
                out.push(Tok::RParen);
                i += 1;
            }
            ',' => {
                out.push(Tok::Comma);
                i += 1;
            }
            '+' | '-' | '*' | '/' | '^' | '&' => {
                out.push(Tok::Op(match c {
                    '+' => "+",
                    '-' => "-",
                    '*' => "*",
                    '/' => "/",
                    '^' => "^",
                    _ => "&",
                }));
                i += 1;
            }
            '=' => {
                out.push(Tok::Op("="));
                i += 1;
            }
            '<' => {
                if i + 1 < chars.len() && chars[i + 1] == '>' {
                    out.push(Tok::Op("<>"));
                    i += 2;
                } else if i + 1 < chars.len() && chars[i + 1] == '=' {
                    out.push(Tok::Op("<="));
                    i += 2;
                } else {
                    out.push(Tok::Op("<"));
                    i += 1;
                }
            }
            '>' => {
                if i + 1 < chars.len() && chars[i + 1] == '=' {
                    out.push(Tok::Op(">="));
                    i += 2;
                } else {
                    out.push(Tok::Op(">"));
                    i += 1;
                }
            }
            '"' => {
                let mut s = String::new();
                i += 1;
                let mut closed = false;
                while i < chars.len() {
                    if chars[i] == '"' {
                        if i + 1 < chars.len() && chars[i + 1] == '"' {
                            s.push('"');
                            i += 2;
                            continue;
                        }
                        i += 1;
                        closed = true;
                        break;
                    }
                    s.push(chars[i]);
                    i += 1;
                }
                if !closed {
                    return Err("texto entre aspas não fechado".to_string());
                }
                out.push(Tok::Txt(s));
            }
            '{' => {
                let mut name = String::new();
                i += 1;
                while i < chars.len() && chars[i] != '}' {
                    name.push(chars[i]);
                    i += 1;
                }
                if i >= chars.len() {
                    return Err("referência '{' não fechada".to_string());
                }
                i += 1;
                out.push(Tok::Ref(name));
            }
            '0'..='9' | '.' => {
                let start = i;
                while i < chars.len() && (chars[i].is_ascii_digit() || chars[i] == '.') {
                    i += 1;
                }
                // expoente opcional (ex.: 1e-3)
                if i < chars.len() && (chars[i] == 'e' || chars[i] == 'E') {
                    let save = i;
                    i += 1;
                    if i < chars.len() && (chars[i] == '+' || chars[i] == '-') {
                        i += 1;
                    }
                    if i < chars.len() && chars[i].is_ascii_digit() {
                        while i < chars.len() && chars[i].is_ascii_digit() {
                            i += 1;
                        }
                    } else {
                        i = save;
                    }
                }
                let s: String = chars[start..i].iter().collect();
                let n: f64 = s.parse().map_err(|_| format!("número inválido: {s}"))?;
                out.push(Tok::Num(n));
            }
            c if c.is_alphabetic() || c == '_' => {
                let start = i;
                while i < chars.len()
                    && (chars[i].is_alphanumeric() || chars[i] == '_' || chars[i] == '.')
                {
                    i += 1;
                }
                let s: String = chars[start..i].iter().collect();
                out.push(Tok::Ident(s));
            }
            other => return Err(format!("caractere inesperado na fórmula: '{other}'")),
        }
    }
    Ok(out)
}

struct Parser {
    toks: Vec<Tok>,
    pos: usize,
}

impl Parser {
    fn peek(&self) -> Option<&Tok> {
        self.toks.get(self.pos)
    }
    fn next(&mut self) -> Option<Tok> {
        let t = self.toks.get(self.pos).cloned();
        if t.is_some() {
            self.pos += 1;
        }
        t
    }
    fn eat_op(&mut self, ops: &[&'static str]) -> Option<&'static str> {
        if let Some(Tok::Op(o)) = self.peek() {
            if ops.contains(o) {
                let o = *o;
                self.pos += 1;
                return Some(o);
            }
        }
        None
    }

    fn parse_cmp(&mut self) -> Result<Expr, String> {
        let mut left = self.parse_concat()?;
        while let Some(op) = self.eat_op(&["=", "<>", "<", ">", "<=", ">="]) {
            let right = self.parse_concat()?;
            let b = match op {
                "=" => BinOp::Eq,
                "<>" => BinOp::Ne,
                "<" => BinOp::Lt,
                "<=" => BinOp::Le,
                ">" => BinOp::Gt,
                _ => BinOp::Ge,
            };
            left = Expr::Binary(b, Box::new(left), Box::new(right));
        }
        Ok(left)
    }

    fn parse_concat(&mut self) -> Result<Expr, String> {
        let mut left = self.parse_add()?;
        while self.eat_op(&["&"]).is_some() {
            let right = self.parse_add()?;
            left = Expr::Binary(BinOp::Concat, Box::new(left), Box::new(right));
        }
        Ok(left)
    }

    fn parse_add(&mut self) -> Result<Expr, String> {
        let mut left = self.parse_mul()?;
        while let Some(op) = self.eat_op(&["+", "-"]) {
            let right = self.parse_mul()?;
            let b = if op == "+" { BinOp::Add } else { BinOp::Sub };
            left = Expr::Binary(b, Box::new(left), Box::new(right));
        }
        Ok(left)
    }

    fn parse_mul(&mut self) -> Result<Expr, String> {
        let mut left = self.parse_pow()?;
        while let Some(op) = self.eat_op(&["*", "/"]) {
            let right = self.parse_pow()?;
            let b = if op == "*" { BinOp::Mul } else { BinOp::Div };
            left = Expr::Binary(b, Box::new(left), Box::new(right));
        }
        Ok(left)
    }

    fn parse_pow(&mut self) -> Result<Expr, String> {
        let left = self.parse_unary()?;
        if self.eat_op(&["^"]).is_some() {
            let right = self.parse_pow()?;
            return Ok(Expr::Binary(BinOp::Pow, Box::new(left), Box::new(right)));
        }
        Ok(left)
    }

    fn parse_unary(&mut self) -> Result<Expr, String> {
        if self.eat_op(&["-"]).is_some() {
            let e = self.parse_unary()?;
            return Ok(Expr::Unary(UnOp::Neg, Box::new(e)));
        }
        if self.eat_op(&["+"]).is_some() {
            return self.parse_unary();
        }
        self.parse_primary()
    }

    fn parse_primary(&mut self) -> Result<Expr, String> {
        match self.next() {
            Some(Tok::Num(n)) => Ok(Expr::Num(n)),
            Some(Tok::Txt(s)) => Ok(Expr::Txt(s)),
            Some(Tok::Ref(r)) => Ok(Expr::Ref(r)),
            Some(Tok::Ident(name)) => {
                if self.peek() == Some(&Tok::LParen) {
                    self.next();
                    let mut args = Vec::new();
                    if self.peek() == Some(&Tok::RParen) {
                        self.next();
                    } else {
                        loop {
                            args.push(self.parse_cmp()?);
                            match self.next() {
                                Some(Tok::Comma) => continue,
                                Some(Tok::RParen) => break,
                                other => {
                                    return Err(format!(
                                        "esperado ',' ou ')' em chamada de {name}, veio {other:?}"
                                    ))
                                }
                            }
                        }
                    }
                    Ok(Expr::Call(name.to_uppercase(), args))
                } else {
                    if name.contains('.') {
                        return Err(format!("referência de intervalo não suportada: {name}"));
                    }
                    Ok(Expr::Ident(name))
                }
            }
            Some(Tok::LParen) => {
                let e = self.parse_cmp()?;
                match self.next() {
                    Some(Tok::RParen) => Ok(e),
                    other => Err(format!("esperado ')', veio {other:?}")),
                }
            }
            other => Err(format!("expressão inesperada: {other:?}")),
        }
    }
}

/// Compila uma fórmula do schema em AST. Retorna descrição do erro se inválida.
fn compile_formula(raw: &str) -> Result<Expr, String> {
    let s = raw.trim();
    let s = s.strip_prefix('=').unwrap_or(s);
    // Fórmula E09 usa uma referência de intervalo da planilha; é substituída pelo
    // total de estoque derivado do banco (injetado como variável __total_estoque).
    let s = s.replace("SUM({rng:EST_SALDOS.VALOR_ESTOQUE})", "{__total_estoque}");
    let toks = tokenize(&s)?;
    if toks.is_empty() {
        return Err("fórmula vazia".to_string());
    }
    let mut p = Parser { toks, pos: 0 };
    let e = p.parse_cmp()?;
    if p.pos < p.toks.len() {
        return Err(format!(
            "tokens sobrando na fórmula: {:?}",
            &p.toks[p.pos..]
        ));
    }
    Ok(e)
}

// ------------------------------------------------------------------ evaluator

fn num_of(v: &Val) -> Result<f64, String> {
    match v {
        Val::Num(n) => Ok(*n),
        Val::Bool(b) => Ok(if *b { 1.0 } else { 0.0 }),
        Val::Empty => Ok(0.0),
        Val::Txt(s) => s
            .trim()
            .replace(',', ".")
            .parse::<f64>()
            .map_err(|_| format!("valor numérico esperado, veio texto \"{s}\"")),
    }
}

fn truthy(v: &Val) -> Result<bool, String> {
    match v {
        Val::Num(n) => Ok(*n != 0.0),
        Val::Bool(b) => Ok(*b),
        Val::Empty => Ok(false),
        Val::Txt(s) => Ok(!s.is_empty()),
    }
}

pub fn fmt_num(n: f64) -> String {
    if !n.is_finite() {
        return String::new();
    }
    if n.fract() == 0.0 && n.abs() < 1e15 {
        return format!("{}", n as i64);
    }
    let s = format!("{n:.10}");
    let s = s.trim_end_matches('0').trim_end_matches('.');
    if s == "-0" {
        "0".to_string()
    } else {
        s.to_string()
    }
}

fn to_text(v: &Val) -> String {
    match v {
        Val::Num(n) => fmt_num(*n),
        Val::Txt(s) => s.clone(),
        Val::Bool(b) => if *b { "VERDADEIRO" } else { "FALSO" }.to_string(),
        Val::Empty => String::new(),
    }
}

fn is_number(v: &Val) -> bool {
    matches!(v, Val::Num(_))
}

fn round_half_away(x: f64, digits: i64) -> f64 {
    let p = 10f64.powi(digits as i32);
    let y = x * p;
    let r = if y >= 0.0 {
        (y + 1e-9).round()
    } else {
        (y - 1e-9).round()
    };
    r / p
}

fn round_up(x: f64, digits: i64) -> f64 {
    let p = 10f64.powi(digits as i32);
    let y = x * p;
    let r = if y >= 0.0 {
        (y - 1e-9).ceil()
    } else {
        (y + 1e-9).floor()
    };
    r / p
}

fn eval(expr: &Expr, vars: &HashMap<String, Val>, depth: usize) -> Result<Val, String> {
    if depth > 64 {
        return Err("profundidade máxima de avaliação excedida".to_string());
    }
    match expr {
        Expr::Num(n) => Ok(Val::Num(*n)),
        Expr::Txt(s) => Ok(Val::Txt(s.clone())),
        Expr::Ref(name) => vars
            .get(name)
            .cloned()
            .ok_or_else(|| format!("referência desconhecida {{{name}}}")),
        Expr::Ident(name) => vars
            .get(name)
            .cloned()
            .ok_or_else(|| format!("parâmetro desconhecido {name}")),
        Expr::Unary(UnOp::Neg, e) => Ok(Val::Num(-num_of(&eval(e, vars, depth + 1)?)?)),
        Expr::Binary(op, a, b) => {
            let av = eval(a, vars, depth + 1)?;
            let bv = eval(b, vars, depth + 1)?;
            match op {
                BinOp::Concat => Ok(Val::Txt(format!("{}{}", to_text(&av), to_text(&bv)))),
                BinOp::Add | BinOp::Sub | BinOp::Mul | BinOp::Div | BinOp::Pow => {
                    let x = num_of(&av)?;
                    let y = num_of(&bv)?;
                    let r = match op {
                        BinOp::Add => x + y,
                        BinOp::Sub => x - y,
                        BinOp::Mul => x * y,
                        BinOp::Div => {
                            if y == 0.0 {
                                return Err("divisão por zero".to_string());
                            }
                            x / y
                        }
                        _ => {
                            let r = x.powf(y);
                            if !r.is_finite() {
                                return Err("potência inválida".to_string());
                            }
                            r
                        }
                    };
                    if !r.is_finite() {
                        return Err("resultado numérico inválido".to_string());
                    }
                    Ok(Val::Num(r))
                }
                BinOp::Eq | BinOp::Ne | BinOp::Lt | BinOp::Le | BinOp::Gt | BinOp::Ge => {
                    let ord = match (&av, &bv) {
                        (Val::Txt(x), Val::Txt(y)) => {
                            let x = x.to_lowercase();
                            let y = y.to_lowercase();
                            x.partial_cmp(&y).unwrap_or(std::cmp::Ordering::Equal)
                        }
                        (Val::Txt(_), _) => std::cmp::Ordering::Greater,
                        (_, Val::Txt(_)) => std::cmp::Ordering::Less,
                        _ => num_of(&av)?
                            .partial_cmp(&num_of(&bv)?)
                            .unwrap_or(std::cmp::Ordering::Equal),
                    };
                    let res = match op {
                        BinOp::Eq => ord == std::cmp::Ordering::Equal,
                        BinOp::Ne => ord != std::cmp::Ordering::Equal,
                        BinOp::Lt => ord == std::cmp::Ordering::Less,
                        BinOp::Le => ord != std::cmp::Ordering::Greater,
                        BinOp::Gt => ord == std::cmp::Ordering::Greater,
                        _ => ord != std::cmp::Ordering::Less,
                    };
                    Ok(Val::Bool(res))
                }
            }
        }
        Expr::Call(name, args) => {
            // Funções com avaliação preguiçosa
            match name.as_str() {
                "IF" => {
                    if args.len() != 3 {
                        return Err("IF espera 3 argumentos".to_string());
                    }
                    let cond = truthy(&eval(&args[0], vars, depth + 1)?)?;
                    return eval(if cond { &args[1] } else { &args[2] }, vars, depth + 1);
                }
                "IFERROR" => {
                    if args.len() != 2 {
                        return Err("IFERROR espera 2 argumentos".to_string());
                    }
                    return match eval(&args[0], vars, depth + 1) {
                        Ok(v) if !matches!(v, Val::Empty) => Ok(v),
                        _ => eval(&args[1], vars, depth + 1),
                    };
                }
                _ => {}
            }
            let mut vals = Vec::with_capacity(args.len());
            for a in args {
                vals.push(eval(a, vars, depth + 1)?);
            }
            let nums = |vals: &[Val]| -> Result<Vec<f64>, String> {
                vals.iter()
                    .filter(|v| !matches!(v, Val::Empty))
                    .map(num_of)
                    .collect()
            };
            match name.as_str() {
                "ISNUMBER" => {
                    if vals.len() != 1 {
                        return Err("ISNUMBER espera 1 argumento".to_string());
                    }
                    Ok(Val::Bool(is_number(&vals[0])))
                }
                "NOT" => {
                    if vals.len() != 1 {
                        return Err("NOT espera 1 argumento".to_string());
                    }
                    Ok(Val::Bool(!truthy(&vals[0])?))
                }
                "AND" => {
                    let mut acc = true;
                    for v in &vals {
                        acc = acc && truthy(v)?;
                    }
                    Ok(Val::Bool(acc))
                }
                "OR" => {
                    let mut acc = false;
                    for v in &vals {
                        acc = acc || truthy(v)?;
                    }
                    Ok(Val::Bool(acc))
                }
                "ROUND" | "ROUNDUP" => {
                    if vals.len() != 2 {
                        return Err(format!("{name} espera 2 argumentos"));
                    }
                    let x = num_of(&vals[0])?;
                    let d = num_of(&vals[1])? as i64;
                    Ok(Val::Num(if name == "ROUND" {
                        round_half_away(x, d)
                    } else {
                        round_up(x, d)
                    }))
                }
                "SQRT" => {
                    if vals.len() != 1 {
                        return Err("SQRT espera 1 argumento".to_string());
                    }
                    let x = num_of(&vals[0])?;
                    if x < 0.0 {
                        return Err("raiz de número negativo".to_string());
                    }
                    Ok(Val::Num(x.sqrt()))
                }
                "ABS" => {
                    if vals.len() != 1 {
                        return Err("ABS espera 1 argumento".to_string());
                    }
                    Ok(Val::Num(num_of(&vals[0])?.abs()))
                }
                "MAX" | "MIN" | "SUM" => {
                    let ns = nums(&vals)?;
                    if ns.is_empty() {
                        return Ok(Val::Num(0.0));
                    }
                    let r = match name.as_str() {
                        "MAX" => ns.iter().cloned().fold(f64::NEG_INFINITY, f64::max),
                        "MIN" => ns.iter().cloned().fold(f64::INFINITY, f64::min),
                        _ => ns.iter().sum(),
                    };
                    Ok(Val::Num(r))
                }
                "POWER" => {
                    if vals.len() != 2 {
                        return Err("POWER espera 2 argumentos".to_string());
                    }
                    let r = num_of(&vals[0])?.powf(num_of(&vals[1])?);
                    if !r.is_finite() {
                        return Err("potência inválida".to_string());
                    }
                    Ok(Val::Num(r))
                }
                "MOD" => {
                    if vals.len() != 2 {
                        return Err("MOD espera 2 argumentos".to_string());
                    }
                    let y = num_of(&vals[1])?;
                    if y == 0.0 {
                        return Err("divisão por zero".to_string());
                    }
                    Ok(Val::Num(num_of(&vals[0])? % y))
                }
                other => Err(format!("função não suportada: {other}")),
            }
        }
    }
}

// ------------------------------------------------------------------ registry

#[derive(Debug, Clone)]
struct CompiledItem {
    def: CalcOutputDef,
    ast: Option<Expr>,
    compile_error: Option<String>,
}

#[derive(Debug, Clone)]
struct CompiledCalc {
    def: CalculatorDef,
    outputs: Vec<CompiledItem>,
    memory: Vec<CompiledItem>,
    interp: Option<Result<Expr, String>>,
}

pub struct CalcRegistry {
    calcs: Vec<CompiledCalc>,
}

fn compile_items(defs: &[CalcOutputDef]) -> Vec<CompiledItem> {
    defs.iter()
        .map(|d| match &d.formula {
            Some(f) => match compile_formula(f) {
                Ok(ast) => CompiledItem {
                    def: d.clone(),
                    ast: Some(ast),
                    compile_error: None,
                },
                Err(e) => CompiledItem {
                    def: d.clone(),
                    ast: None,
                    compile_error: Some(e),
                },
            },
            None => CompiledItem {
                def: d.clone(),
                ast: None,
                compile_error: Some("sem fórmula".to_string()),
            },
        })
        .collect()
}

impl CalcRegistry {
    pub fn load() -> CalcRegistry {
        let root: Value =
            serde_json::from_str(CALCULATORS_JSON).expect("calculators.json embutido inválido");
        let defs: Vec<CalculatorDef> =
            serde_json::from_value(root.get("calculators").cloned().unwrap_or(Value::Null))
                .expect("lista de calculadoras inválida");
        let calcs = defs
            .into_iter()
            .map(|def| {
                let outputs = compile_items(&def.outputs);
                let memory = compile_items(&def.memory);
                let interp = def.interpretation.as_ref().map(|s| compile_formula(s));
                CompiledCalc {
                    def,
                    outputs,
                    memory,
                    interp,
                }
            })
            .collect();
        CalcRegistry { calcs }
    }

    fn get(&self, code: &str) -> Option<&CompiledCalc> {
        self.calcs
            .iter()
            .find(|c| c.def.code.eq_ignore_ascii_case(code))
    }

    pub fn list(&self) -> Vec<&CalculatorDef> {
        self.calcs.iter().map(|c| &c.def).collect()
    }

    pub fn len(&self) -> usize {
        self.calcs.len()
    }

    pub fn is_empty(&self) -> bool {
        self.calcs.is_empty()
    }
}

static REGISTRY: OnceLock<CalcRegistry> = OnceLock::new();

pub fn registry() -> &'static CalcRegistry {
    REGISTRY.get_or_init(CalcRegistry::load)
}

fn val_to_json(v: &Val) -> Value {
    match v {
        Val::Num(n) => {
            if !n.is_finite() {
                return Value::Null;
            }
            let r = (n * 1e10).round() / 1e10;
            json!(if r == 0.0 { 0.0 } else { r })
        }
        Val::Txt(s) => {
            if s.is_empty() {
                Value::Null
            } else {
                json!(s)
            }
        }
        Val::Bool(b) => json!(b),
        Val::Empty => Value::Null,
    }
}

/// Converte um valor JSON de entrada em `Val`.
pub fn input_to_val(v: &Value) -> Result<Val, String> {
    match v {
        Value::Null => Ok(Val::Empty),
        Value::Bool(b) => Ok(Val::Num(if *b { 1.0 } else { 0.0 })),
        Value::Number(n) => n
            .as_f64()
            .map(Val::Num)
            .ok_or_else(|| "número inválido".to_string()),
        Value::String(s) => {
            let t = s.trim();
            if t.is_empty() {
                return Ok(Val::Empty);
            }
            let norm = if t.contains(',') && !t.contains('.') {
                t.replace(',', ".")
            } else {
                t.replace(',', "")
            };
            norm.parse::<f64>()
                .map(Val::Num)
                .map_err(|_| format!("valor numérico inválido: {s}"))
        }
        _ => Err("valor deve ser número".to_string()),
    }
}

fn eval_items(
    items: &[CompiledItem],
    vars: &mut HashMap<String, Val>,
    warnings: &mut Vec<String>,
) -> Vec<Value> {
    let mut out = Vec::new();
    for it in items {
        let value = match (&it.ast, &it.compile_error) {
            (Some(ast), _) => match eval(ast, vars, 0) {
                Ok(v) => {
                    vars.insert(it.def.key.clone(), v.clone());
                    val_to_json(&v)
                }
                Err(e) => {
                    warnings.push(format!(
                        "Não foi possível calcular '{}': {}",
                        it.def.label, e
                    ));
                    vars.insert(it.def.key.clone(), Val::Empty);
                    Value::Null
                }
            },
            (None, Some(e)) => {
                warnings.push(format!("Fórmula inválida em '{}': {}", it.def.label, e));
                vars.insert(it.def.key.clone(), Val::Empty);
                Value::Null
            }
            _ => Value::Null,
        };
        out.push(json!({
            "key": it.def.key,
            "label": it.def.label,
            "value": value,
            "unit": it.def.unit,
            "fmt": it.def.fmt,
            "desc": it.def.desc,
            "formula_text": it.def.formula_text,
            "bold": it.def.bold,
        }));
    }
    out
}

/// Avalia uma calculadora com as entradas informadas.
/// `config`: parâmetros numéricos do sistema (ex.: CFG_ABC_A).
/// `extra`: variáveis extras (ex.: __total_estoque).
pub fn evaluate(
    code: &str,
    provided: &Map<String, Value>,
    config: &HashMap<String, f64>,
    extra: &HashMap<String, f64>,
) -> AppResult<Value> {
    let reg = registry();
    let calc = reg
        .get(code)
        .ok_or_else(|| AppError::not_found(format!("Calculadora '{code}' não encontrada.")))?;
    let mut vars: HashMap<String, Val> = HashMap::new();
    for (k, v) in config {
        vars.insert(k.clone(), Val::Num(*v));
    }
    for (k, v) in extra {
        vars.insert(k.clone(), Val::Num(*v));
    }

    let mut inputs_api = Vec::new();
    let mut warnings: Vec<String> = Vec::new();
    let mut errors: Vec<Value> = Vec::new();
    for inp in &calc.def.inputs {
        let raw = provided
            .get(&inp.key)
            .cloned()
            .or_else(|| inp.default.clone())
            .unwrap_or(Value::Null);
        let val = match input_to_val(&raw) {
            Ok(v) => v,
            Err(e) => {
                errors.push(json!({"field": inp.key, "error": e}));
                Val::Empty
            }
        };
        // Limites do schema são avisos (como a validação branda da planilha), não bloqueiam o cálculo.
        if let Val::Num(n) = val {
            if let Some(min) = inp.min {
                if n < min {
                    warnings.push(format!(
                        "Aviso: '{}' abaixo do mínimo recomendado ({min}).",
                        inp.label
                    ));
                }
            }
            if let Some(max) = inp.max {
                if n > max {
                    warnings.push(format!(
                        "Aviso: '{}' acima do máximo recomendado ({max}).",
                        inp.label
                    ));
                }
            }
        }
        vars.insert(inp.key.clone(), val.clone());
        inputs_api.push(json!({
            "key": inp.key,
            "label": inp.label,
            "value": val_to_json(&val),
            "unit": inp.unit,
            "fmt": inp.fmt,
            "desc": inp.desc,
        }));
    }
    if !errors.is_empty() {
        return Err(
            AppError::validation("Entradas inválidas para a calculadora.")
                .with_details(json!(errors)),
        );
    }

    let outputs = eval_items(&calc.outputs, &mut vars, &mut warnings);
    let memory = eval_items(&calc.memory, &mut vars, &mut warnings);
    let interpretation = match &calc.interp {
        Some(Ok(ast)) => match eval(ast, &vars, 0) {
            Ok(Val::Txt(s)) => json!(s),
            Ok(other) => json!(to_text(&other)),
            Err(e) => {
                warnings.push(format!("Não foi possível gerar a interpretação: {e}"));
                Value::Null
            }
        },
        Some(Err(e)) => {
            warnings.push(format!("Interpretação inválida no schema: {e}"));
            Value::Null
        }
        None => Value::Null,
    };

    let mut all_warnings: Vec<String> = calc.def.warnings.clone();
    all_warnings.extend(warnings);

    Ok(json!({
        "code": calc.def.code,
        "title": calc.def.title,
        "category": calc.def.category,
        "objective": calc.def.objective,
        "sheet": calc.def.sheet,
        "inputs": inputs_api,
        "outputs": outputs,
        "memory": memory,
        "interpretation": interpretation,
        "example": calc.def.example,
        "warnings": all_warnings,
    }))
}
