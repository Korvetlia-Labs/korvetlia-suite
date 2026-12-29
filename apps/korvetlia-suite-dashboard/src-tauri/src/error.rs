use serde_json::{json, Value};
use std::fmt;

/// Erro de aplicação com status HTTP sugerido. Todas as mensagens são em pt-BR.
#[derive(Debug, Clone)]
pub struct AppError {
    pub status: u16,
    pub message: String,
    pub details: Option<Value>,
}

impl AppError {
    pub fn new(status: u16, message: impl Into<String>) -> Self {
        AppError {
            status,
            message: message.into(),
            details: None,
        }
    }
    pub fn bad_request(msg: impl Into<String>) -> Self {
        Self::new(400, msg)
    }
    pub fn not_found(msg: impl Into<String>) -> Self {
        Self::new(404, msg)
    }
    pub fn conflict(msg: impl Into<String>) -> Self {
        Self::new(409, msg)
    }
    pub fn validation(msg: impl Into<String>) -> Self {
        Self::new(422, msg)
    }
    pub fn with_details(mut self, details: Value) -> Self {
        self.details = Some(details);
        self
    }
    pub fn internal(msg: impl Into<String>) -> Self {
        Self::new(500, msg)
    }
    pub fn to_json(&self) -> Value {
        match &self.details {
            Some(d) => json!({"error": self.message, "details": d}),
            None => json!({"error": self.message}),
        }
    }
}

impl fmt::Display for AppError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}", self.message)
    }
}

impl std::error::Error for AppError {}

impl From<rusqlite::Error> for AppError {
    fn from(e: rusqlite::Error) -> Self {
        match &e {
            rusqlite::Error::SqliteFailure(err, msg) => {
                let text = msg.clone().unwrap_or_default();
                match err.code {
                    rusqlite::ErrorCode::ConstraintViolation => {
                        if text.contains("UNIQUE") {
                            AppError::conflict(format!(
                                "Já existe um registro com valor duplicado ({text})."
                            ))
                        } else if text.contains("FOREIGN KEY") {
                            AppError::conflict(
                                "Operação bloqueada: o registro está vinculado a outros cadastros.",
                            )
                        } else {
                            AppError::validation(format!("Restrição violada: {text}"))
                        }
                    }
                    _ => AppError::internal(format!("Erro no banco de dados: {text}")),
                }
            }
            _ => AppError::internal(format!("Erro no banco de dados: {e}")),
        }
    }
}

impl From<serde_json::Error> for AppError {
    fn from(e: serde_json::Error) -> Self {
        AppError::bad_request(format!("JSON inválido: {e}"))
    }
}

pub type AppResult<T> = Result<T, AppError>;
