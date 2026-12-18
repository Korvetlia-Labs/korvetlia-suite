# Korvetlia Suite

<p align="center">
  <img src="assets/brand/original/CP_logo-com-tipografia.png" alt="Korvetlia Suite — logotipo oficial" width="360">
</p>

**Ecossistema empresarial proprietário**: planilha universal (ODS/XLSX) + aplicativo
Python/Kivy multiplataforma com CRM, ERP, calculadoras, dashboards, templates e kits
operacionais. Offline-first, local, sem telemetria, sem servidor obrigatório.

> Produto e materiais originais são **proprietários** (ver `LICENSE`, `LICENSE-COMMERCIAL.md` e `EULA.md`).
> O código é público para visualização; isso **não** concede licença de uso.
> Repositório: `Korvetlia-Labs/korvetlia-suite`.

## Componentes

| Camada | Entrega | Estado |
|---|---|---|
| Planilha universal | `workbook/ods/korvetlia-suite.ods` + `workbook/xlsx/korvetlia-suite.xlsx` | Funcional, sem macros (28 abas visíveis + 78 tabelas técnicas) |
| Contrato de dados | `schema/` (JSON + SQL, gerado de `app/domain/schema_def.py`) | 78 entidades, 1.114 campos, 124 relações |
| Aplicativo | `app/` (Kivy + SQLite) | Linux x86_64/ARM64, Windows x64/ARM64, macOS Intel/Apple Silicon/Universal2, Android e iOS compilados no CI |
| Templates/Kits | `app/catalogs/` (30 templates, 12 kits originais) | Proprietários, semeados no banco |
| Licenciamento | `app/infrastructure/licensing.py` + `license_gate.py` (Ed25519, `.lic`) | Licença vitalícia obrigatória; offline; bloqueio sem licença; chave privada fora do repo |
| API | Interna (`KorvetliaService`) + REST local opcional (127.0.0.1) | Desktop apenas |

## Início rápido

```bash
# Ambiente (Python >= 3.11)
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt   # ou: uv pip install -r requirements.txt

# Validar sem abrir janela
python -m app.main --check

# Aplicativo (Kivy)
python -m app.main

# Testes
python -m pytest tests -q

# Regenerar schema e planilha
python scripts/generate_schema.py
python scripts/build_workbook.py   # requer LibreOffice para o ODS
```

## Documentação

Índice completo (os documentos mais úteis primeiro):

- **Usuário**:
  - [Guia completo](docs/user/GUIA_COMPLETO.md) — instalação, ativação, uso de todos os módulos, backup, importação e problemas.
  - [Instalação](docs/user/instalacao.md) · [Planilha](docs/user/planilha.md) · [Indicadores](docs/user/indicadores.md) · [Calculadoras](docs/user/calculadoras.md) · [Templates e kits](docs/user/templates-kits.md) · [Backup](docs/user/backup-importacao.md) · [Licenciamento](docs/user/licenciamento.md)
- **Arquitetura**: [arquitetura completa](docs/architecture/ARCHITECTURE.md) · [visão geral](docs/architecture/overview.md)
- **Referência**: [módulos e entidades](docs/reference/MODULOS_E_ENTIDADES.md) · [31 calculadoras](docs/reference/CALCULADORAS.md)
- **Licenciamento**: [modelo vitalício](docs/licensing/LIFETIME_LICENSE_MODEL.md) · [chaves](docs/licensing/KEY_MANAGEMENT.md) · [emissor](docs/licensing/ISSUER_OPERATIONS.md) · [transferência/recuperação](docs/licensing/TRANSFER_AND_RECOVERY.md) · [limitações](docs/licensing/SECURITY_LIMITATIONS.md)
- **Desenvolvimento e produção**: [builds](docs/developer/builds.md) · [portão de produção](docs/developer/PRODUCTION_GATE.md) · [checklist v1.0.0](docs/developer/V1_CHECKLIST.md) · [assinatura](docs/developer/SIGNING_AND_NOTARIZATION.md)
- **Jurídico e comercial**: [auditoria jurídica](docs/legal/LEGAL_AUDIT.md) · [estrutura comercial](docs/commercial/COMMERCIAL_STRUCTURE.md) · [proposta de preços](docs/commercial/PRICING_PROPOSAL.md) · [política de atualizações](docs/commercial/UPDATES_POLICY.md)
- **API**: [REST local](docs/api/rest-local.md) · [OpenAPI](docs/api/openapi.json) · [Connector Hub](docs/api/connector-hub.md)
- **Benchmarking**: `docs/benchmark/`
- **Auditoria e estado**: `docs/PROJECT_AUDIT.md`, `docs/EXECUTION_STATUS.md`, `docs/TEST_EVIDENCE.md`
- **Licenças**: `EULA.md`, `LICENSE-COMMERCIAL.md`, `PRIVACY_POLICY.md`, `THIRD_PARTY_NOTICES.md`
- **Licenciamento comercial**: `docs/licensing/` (formato `.lic`, ativação offline, emissor administrativo, gestão/rotação de chaves; chave de desenvolvedor preservada)

## Princípios

Offline-first · SQLite local por dispositivo · Decimal para dinheiro (centavos no banco) ·
sem telemetria/analytics/rastreamento · sem login externo obrigatório · sem funcionalidades
simuladas · histórico preservado (arquivamento lógico, snapshots, auditoria).

## Site institucional

Publicado no repositório público irmão `Korvetlia-Labs/korvetlia-suite-website`
(presença institucional em tons de cinza oficiais; sem downloads públicos, sem
telemetria). O Gate de conclusão do software (seção 26 da especificação) continua
sendo o marco para releases e distribuição; o site não publica código do Suite.

