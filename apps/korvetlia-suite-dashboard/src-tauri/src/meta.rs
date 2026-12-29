use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::collections::BTreeMap;

pub const ENTITIES_JSON: &str = include_str!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../../shared/dashboard/entities.json"
));
pub const CALCULATORS_JSON: &str = include_str!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../../shared/dashboard/calculators.json"
));
pub const LIBRARY_JSON: &str = include_str!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../../shared/dashboard/library.json"
));

#[derive(Deserialize, Serialize, Clone, Debug, Default)]
#[serde(default)]
pub struct FieldDef {
    pub key: String,
    pub label: String,
    #[serde(rename = "type")]
    pub typ: String,
    pub required: bool,
    pub readonly: bool,
    pub computed: bool,
    pub auto: bool,
    pub unique: bool,
    pub options: Option<Vec<String>>,
    pub suggest: Option<Vec<String>>,
    #[serde(rename = "ref")]
    pub reference: Option<String>,
    pub ref_label: Option<String>,
    pub default: Option<Value>,
    pub help: Option<String>,
    pub format: Option<String>,
    pub min: Option<f64>,
    pub max: Option<f64>,
}

impl FieldDef {
    pub fn is_number_like(&self) -> bool {
        matches!(
            self.typ.as_str(),
            "number" | "integer" | "percent" | "money"
        )
    }
}

#[derive(Deserialize, Serialize, Clone, Debug, Default)]
#[serde(default)]
pub struct EntityDef {
    pub label: String,
    pub table: Option<String>,
    pub module: String,
    #[serde(rename = "virtual")]
    pub is_virtual: bool,
    pub readonly: bool,
    pub prefix: Option<String>,
    pub id_label: Option<String>,
    pub id_editable: bool,
    pub fields: Vec<FieldDef>,
    pub computed: Vec<FieldDef>,
    pub default_order: Option<String>,
    pub help: Option<String>,
    pub managed: bool,
}

impl EntityDef {
    pub fn table(&self) -> Option<&str> {
        self.table.as_deref()
    }

    /// Campos que virarão colunas no SQLite (exclui id, virtuais, computados e somente-leitura).
    pub fn writable_fields(&self) -> Vec<&FieldDef> {
        self.fields
            .iter()
            .filter(|f| f.typ != "id" && !f.computed && !f.readonly && !f.auto)
            .collect()
    }

    /// Campos derivados (não persistidos), na ordem de exibição.
    pub fn computed_fields(&self) -> Vec<&FieldDef> {
        self.fields
            .iter()
            .chain(self.computed.iter())
            .filter(|f| f.computed && f.typ != "id")
            .collect()
    }

    pub fn field(&self, key: &str) -> Option<&FieldDef> {
        self.fields
            .iter()
            .find(|f| f.key == key)
            .or_else(|| self.computed.iter().find(|f| f.key == key))
    }

    /// Campo usado para exibir o registro em selects/refs.
    pub fn display_field(&self) -> String {
        for cand in ["nome", "descricao", "titulo", "razao_social"] {
            if self.fields.iter().any(|f| f.key == cand && !f.computed) {
                return cand.to_string();
            }
        }
        "id".to_string()
    }

    pub fn auto_fields(&self) -> Vec<&FieldDef> {
        self.fields.iter().filter(|f| f.auto).collect()
    }
}

#[derive(Deserialize, Serialize, Clone, Debug)]
pub struct ModuleDef {
    pub id: String,
    pub label: String,
}

#[derive(Deserialize, Serialize, Clone, Debug)]
pub struct Meta {
    pub product: String,
    pub product_id: String,
    pub schema_version: String,
    pub modules: Vec<ModuleDef>,
    pub entities: serde_json::Map<String, Value>,
    #[serde(default)]
    pub config_defaults: Vec<Value>,
    #[serde(skip)]
    pub defs: BTreeMap<String, EntityDef>,
}

impl Meta {
    pub fn load() -> Meta {
        let mut meta: Meta =
            serde_json::from_str(ENTITIES_JSON).expect("entities.json embutido inválido");
        for (name, val) in &meta.entities {
            let def: EntityDef = serde_json::from_value(val.clone())
                .unwrap_or_else(|e| panic!("entidade {name} inválida: {e}"));
            meta.defs.insert(name.clone(), def);
        }
        meta
    }

    pub fn def(&self, name: &str) -> Option<&EntityDef> {
        self.defs.get(name)
    }

    pub fn entity_names(&self) -> Vec<String> {
        self.defs.keys().cloned().collect()
    }

    /// Nome da tabela SQL de uma entidade (erro se não existir ou for virtual).
    pub fn table(&self, name: &str) -> Option<&str> {
        self.defs.get(name).and_then(|d| d.table.as_deref())
    }

    /// Metadados para a UI: módulos com a lista de entidades na ordem original.
    pub fn to_api(&self) -> Value {
        let mut modules: Vec<Value> = Vec::new();
        for m in &self.modules {
            let ents: Vec<Value> = self
                .defs
                .iter()
                .filter(|(_, d)| d.module == m.id)
                .map(|(name, _)| json!({"name": name}))
                .collect();
            modules.push(json!({"id": m.id, "label": m.label, "entities": ents}));
        }
        json!({
            "product": self.product,
            "product_id": self.product_id,
            "schema_version": self.schema_version,
            "modules": modules,
            "entities": self.entities,
            "config_defaults": self.config_defaults,
        })
    }
}
