# Arquitetura completa do Korvetlia Suite

Documento técnico de referência. Descreve o código real em `app/` (29 arquivos
Python, ~5.858 linhas), o contrato de dados e os fluxos de execução.

## 1. Visão geral

O Korvetlia Suite é um aplicativo **desktop/mobile offline-first** escrito em
Python com Kivy, persistência em SQLite e uma planilha universal (ODS/XLSX)
gerada do mesmo contrato de dados do banco. É software proprietário: o código
visível não concede licença de uso.

Princípios de projeto:

- **Offline-first**: nenhuma operação essencial depende de servidor ou conta.
- **Sem telemetria/analytics**: nada é enviado para fora do dispositivo.
- **SQLite local por dispositivo**: sem sincronização automática da base.
- **Decimal para dinheiro**: valores monetários em centavos inteiros no banco.
- **Contrato canônico único**: `app/domain/schema_def.py` gera schema JSON, SQL
  de migração e as tabelas da planilha.
- **Arquivamento lógico**: registros são arquivados (reversível), preservando
  histórico; não há exclusão física indiscriminada.
- **Licença proprietária obrigatória**: as funcionalidades protegidas só
  funcionam com uma licença válida ativada.

## 2. Camadas e estrutura

```
korvetlia-suite/
├── app/
│   ├── main.py                 # entrada: --check ou UI
│   ├── bootstrap.py            # abre banco, catálogos, portão e serviços
│   ├── config.py               # configurações/caminhos
│   ├── domain/                 # regras puras
│   │   ├── schema_def.py       # 78 entidades, 1.114 campos, 124 relações
│   │   ├── calculations.py     # 31 calculadoras (Decimal)
│   │   ├── validators.py       # CPF/CNPJ/CEP/UF, dinheiro
│   │   ├── money.py            # centavos <-> Decimal
│   │   └── errors.py           # catálogo de erros com códigos permanentes
│   ├── application/
│   │   ├── services.py         # KorvetliaService (45 métodos de negócio)
│   │   ├── i18n.py             # tradução pt-BR/en-US/es-419
│   │   └── ...
│   ├── infrastructure/
│   │   ├── database.py         # SQLite, schema, migrações, backup/restore
│   │   ├── licensing.py        # Ed25519, .lic/.req, TRUSTED_KEYS, edições
│   │   ├── license_gate.py     # portão obrigatório + GatedDatabase
│   │   ├── secure_storage.py   # DPAPI/Keychain/Keystore/Secret Service
│   │   ├── catalogs.py         # 30 templates + 12 kits
│   │   ├── workbook.py         # importação/exportação XLSX/CSV/JSON
│   │   └── rest_local.py       # API REST local (loopback + token)
│   └── ui/
│       ├── app_shell.py        # shell Kivy (40 telas)
│       ├── modules.py          # lista de módulos (sem Kivy)
│       ├── theme.py            # temas claro/escuro/auto
│       └── branding.py         # caminhos da identidade visual oficial
├── schema/                     # JSON + SQL gerados do schema_def
├── workbook/                   # ODS/XLSX gerados
├── packaging/                  # PyInstaller, Inno, nfpm, buildozer, hooks
├── scripts/                    # geração, emissor, release, validação
├── tests/                      # 22 arquivos de teste
└── docs/                       # documentação técnica, usuário, jurídica
```

## 3. Inicialização e ciclo de vida

```
python -m app.main [--check] [--db CAMINHO]
        │
        ▼
main() ── argparse ──► bootstrap.open_application(db_path, enforce_license=not --check)
        │
        ├─ Database(path)            # cria diretório, aplica schema, migra colunas
        ├─ seed_catalogs(db)         # 30 templates + 12 kits (idempotente)
        ├─ LicenseGate(dir_dados)    # lê license.lic + identidade segura
        ├─ GatedDatabase(db, gate)   # bloqueia o banco sem licença válida
        └─ KorvetliaService(db)      # regras de negócio; gate anexado
        │
        ├─ --check → integrity_check + diagnóstico de licença → exit 0
        └─ UI → KorvetliaApp(service).run() → Kivy
```

- `--check` **não abre janela** e é diagnóstico: funciona mesmo sem licença.
- A UI, sem licença ativa, abre somente a tela de ativação/estado.
- Ao fechar, `db.close()` é chamado no `finally`.

## 4. Domínio

- **`schema_def.py`** é a fonte única: 78 entidades, 1.114 campos, 124 relações,
  enums, prefixos de código e metadados. `scripts/generate_schema.py` produz
  `schema/*.json` e o SQL de migração; `scripts/build_workbook.py` usa o mesmo
  contrato para as abas da planilha.
- **`calculations.py`**: 31 funções puras (preço, margem, fluxo, juros, LTV,
  ROI, estoque, produtividade...), todas em `Decimal`, retornando
  `{calculadora, formula, premissas, resultado...}`. Referência completa em
  `docs/reference/CALCULADORAS.md`.
- **`money.py`**: conversão centavos↔Decimal com arredondamento HALF_UP.
- **`validators.py`**: CPF/CNPJ, CEP, UF, e-mail, tipos.
- **`errors.py`**: código permanente → descrição/causa/ação recomendada.

## 5. Aplicação

`KorvetliaService` (45 métodos) orquestra o domínio sobre o banco:

- CRM: clientes, contatos, leads, oportunidades, interações, fidelidade.
- Vendas: produtos, serviços, pacotes, vendas, orçamentos, pedidos.
- Financeiro: títulos, contas, liquidações, DRE gerencial, inadimplência,
  orçamento vs realizado.
- Estoque e compras: movimentações, fornecedores.
- Serviços: agenda, equipe, tarefas, projetos, metas, campanhas, pós-venda.
- Documentos: templates, kits, formulários, checklists, POPs, briefings,
  manuais, treinamentos.
- Utilitários: dashboard, busca global, importação de planilha, importação OFX,
  indicadores.

As regras ficam no serviço (não na UI); a UI chama o serviço e o banco.

## 6. Persistência

`Database` (SQLite):

- `apply_schema()` cria tabelas/índices/constraints a partir do schema canônico.
- `_migrate_columns()` adiciona colunas novas sem destruir dados.
- `insert/get/get_by_code/list/count/update/archive/unarchive`.
- `integrity_check()`: `PRAGMA integrity_check` + `foreign_key_check` + contagens.
- `backup_zip()`: ZIP com banco consistente, checksums e manifesto.
- `restore_from_zip()`: valida checksums antes de restaurar.
- Todas as consultas usam SQL parametrizado; nomes de tabela/coluna vêm do
  schema (allowlist), nunca de entrada do usuário.
- Códigos de registro (`CLI-000001` etc.) são gerados por prefixo da entidade.

## 7. Interface (Kivy)

- Shell adaptativo: sidebar vertical (desktop) ou barra horizontal rolável
  (largura < 720 px), conteúdo rolável, topbar com busca global.
- Tema claro/escuro/automático (`resolve_theme`), com cores de fundo, texto,
  botões e entradas aplicadas a todos os widgets.
- 40 módulos: dashboard, 34 telas de entidade, calculadoras, relatórios,
  importação/exportação, licenciamento e configurações.
- Telas de entidade: formulário dinâmico do schema, salvar/atualizar,
  filtrar, listar, arquivar em 2 passos, mostrar arquivados e reabrir.
- Licenciamento: estado, exportação `.req`, ativação por colagem ou arquivo,
  diagnóstico de suporte.
- Identidade visual oficial: ícone da janela, símbolo na sidebar, wordmark no
  dashboard e na tela "sobre" (arquivos originais nunca redesenhados).
- i18n: 49 chaves em pt-BR, en-US e es-419.

## 8. Planilha universal

`scripts/build_workbook.py` gera `workbook/xlsx/korvetlia-suite.xlsx` e
`workbook/ods/korvetlia-suite.ods` a partir do schema: **106 abas**, 725
fórmulas, validações, formatação e o logotipo oficial CP na capa.

Validação empírica (LibreOffice headless): recálculo sem células de erro e
**zero divergências** de valores entre ODS e XLSX recalculados.

## 9. Segurança

- Sem telemetria, analytics ou serviços externos obrigatórios.
- SQL parametrizado; entradas de planilha tratadas como não confiáveis
  (formula injection neutralizada na exportação).
- API REST local: bind somente em loopback e **token obrigatório** (gerado
  aleatoriamente se não informado).
- Segredos nunca no repositório; chaves de instalação no armazenamento seguro
  do SO (DPAPI/Credential Locker, Keychain, Android Keystore envelope,
  Secret Service).
- Licenciamento Ed25519: o app contém apenas chaves públicas.
- `pip-audit` sem vulnerabilidades conhecidas; `bandit` sem achados altos.

## 10. Licenciamento proprietário

- Formato `korvetlia-license/2` (JSON canônico assinado).
- Identidades separadas: desenvolvimento (`dev-…`), produção (`prod-…`) e
  instalação (par gerado no dispositivo).
- `TRUSTED_KEYS` contém apenas chaves públicas (dev preservada + produção).
- Ativação offline: `.req` assinada pela instalação → emissor gera `.lic` →
  app valida assinatura, produto e vínculo com a instalação.
- Licença perpétua não expira; manutenção é separada e não bloqueia o uso.
- `activation.json`: recibo assinado pela instalação, registrado no ledger do
  emissor.
- `scripts/issuer.py`: emissão, inspeção, transferência, ativações, revogação,
  backup/restauração do ledger e `keygen` de produção.
- Limitações offline documentadas: não há revogação instantânea remota; cópia
  integral da instalação (licença + identidade) é tecnicamente possível.

## 11. Empacotamento e distribuição

- **Desktop**: PyInstaller onedir → Windows (Inno Setup), Linux (DEB próprio,
  RPM via nfpm, AppImage via linuxdeploy), macOS (`.app`/DMG/Universal2 via
  lipo).
- **Mobile**: Android via buildozer/python-for-android (APK/AAB, ABIs
  arm64-v8a e x86_64); iOS via kivy-ios/Xcode (simulador + IPA).
- Arquiteturas: Linux x86_64/ARM64, Windows x64/ARM64, macOS Intel/AS/Universal2,
  Android ARM64/x86_64, iOS arm64.
- Assinaturas: opcionais para Windows/macOS/iOS/Linux (modalidade sem
  assinatura comercial permitida), obrigatória para Android (keystore de
  release própria).

## 12. CI/CD

| Workflow | Função |
|---|---|
| `ci.yml` | lint, compileall, drift de schema, testes (xvfb), `--check`, planilha, SBOM |
| `build-linux.yml` | DEB/RPM/AppImage + instalação e execução reais |
| `build-windows.yml` | x64/ARM64: PyInstaller, ZIP, Inno, smoke do instalado |
| `build-macos.yml` | arm64/x86_64 + Universal2, assinatura/notarização opcionais |
| `build-ios.yml` | toolchain, simulador, IPA assinado ou não assinado |
| `build-android.yml` | APK/AAB, keystore de produção, APK universal |
| `build-matrix.yml` | executa todos os builds |
| `release-gate.yml` | portão de produção + publicação condicionada |

Actions fixadas por SHA completo; permissões mínimas; concorrência cancela
execuções obsoletas.

## 13. Testes e qualidade

22 arquivos de teste cobrindo domínio, banco, serviços, REST, licenciamento,
portão de produção, empacotamento, branding, UI headless e CRUD dos 34 módulos
de entidade. Comandos:

```bash
python -m pytest tests -q
ruff check app scripts tests
python -m app.main --check
```

## 14. Extensibilidade

- Novo campo/entidade: editar `schema_def.py` → `python scripts/generate_schema.py`
  → rebuild da planilha → testes de drift.
- Nova calculadora: função pura em `calculations.py` + teste; a UI a lista
  automaticamente no seletor.
- Novo módulo de UI: adicionar à lista em `app/ui/modules.py` e tratar em
  `show_module` (ou usar tela genérica de entidade).
- Nova dependência: auditar licença/segurança e registrar em
  `THIRD_PARTY_NOTICES.md`.
