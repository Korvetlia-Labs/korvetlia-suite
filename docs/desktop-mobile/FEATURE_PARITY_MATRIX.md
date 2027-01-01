# Matriz de paridade funcional — Desktop × Mobile × Planilha (0.4.0)

Atualizado em 30/12/2026 para o Dashboard 0.4.0 (candidato a release, não
publicado). Legenda: **Implementado** (código + teste/evidência), **Parcial**,
**Pendente**, **Bloqueado externo** (credencial/conta/ambiente), **Não aplicável**.

## 1. Cobertura das 58 entidades / 15 módulos

Todas as 58 entidades têm tabela SQLite, CRUD, validações de tipo/obrigatório/FK,
auditoria e interface genérica schema-driven; 57 entidades físicas têm modelo CSV
e todas as 58 são exportadas para 68 abas mapeadas do workbook de 139 abas.

| Módulo | Entidades | CRUD/regras | Desktop | Mobile | Lacuna principal |
|---|---|---|---|---|---|
| CRM | 4 (`pipeline_stages`, `leads`, `clients`, `activities`) | Implementado; CPF/CNPJ/CEP validados | Implementado/testado | Implementado | inscrição estadual/CNPJ alfanumérico |
| Vendas | 5 (`products`, `services`, `orders`, `order_items`, `sales_goals`) | Implementado; reconciliação de parcelas/estoque; metas por vendedor/ano/mês | Implementado/testado | Implementado | orçamento como entidade própria; metafiltro por filial |
| Compras | 3 (`suppliers`, `purchases`, `quotes`) | Implementado; títulos/estoque reconciliados; CNPJ/CPF validado | Implementado/testado | Implementado | rateios fiscais finos |
| Estoque | 4 (`stock_movements`, `stock_balances`, `warehouses`, `stock_counts`) | Implementado; ajuste automático de inventário | Implementado/testado | Implementado | saldo consolidado por produto (não por depósito) |
| Financeiro | 5 (`finance_titles`, `settlements`, `cash_movements`, `transfers`, `budgets`) | Implementado; aging, DRE competência+caixa, orçamento | Implementado/testado | Implementado | rateio fiscal por item/centro |
| Serviços | 2 (`service_orders`, `service_time_entries`) | Implementado | Implementado | Implementado | — |
| Produção | 3 (`bom_items`, `production_orders`, `production_consumptions`) | Implementado; consumo/entrada reconciliados | Implementado/testado | Implementado | rateio de perdas/custos industriais fino |
| Fiscal gerencial | 2 (`fiscal_documents`, `fiscal_obligations`) | Implementado (não emite NF-e/declarações) | Implementado | Implementado | integração oficial SEFAZ (fora do escopo) |
| Projetos | 2 (`projects`, `tasks`) | Implementado | Implementado | Implementado | — |
| Equipe | 4 (`employees`, `timesheets`, `absences`, `reimbursements`) | Implementado | Implementado | Implementado | não substitui folha oficial |
| Marketing | 1 (`campaigns`) | Implementado | Implementado | Implementado | — |
| Documentos | 1 (`documents`) | Implementado | Implementado | Implementado | links locais/validade; sem upload em nuvem |
| Templates | 2 (`templates`, `template_instances`) | Implementado | Implementado/testado | Implementado | — |
| Kits e Operações | 13 | Implementado | Implementado/testado | Implementado | — |
| Configuração | 7 (`settings`, `companies`, `branches`, `cost_centers`, `finance_categories`, `finance_accounts`, `payment_methods`) | Implementado; filial vinculada à empresa com CNPJ validado | Implementado | Implementado | hierarquia multiempresa/filial em todos os relatórios |

## 2. Recursos transversais

| Recurso | Planilha (139 abas) | Desktop Tauri | Mobile Android/iOS | Evidência / lacuna |
|---|---|---|---|---|
| Dashboard executivo + produção/admin | Fórmulas/gráficos no workbook | Implementado/testado | Implementado | `tests/parity.rs`, smoke UI |
| 45 calculadoras | 45 | Implementado/testado | Implementado | `tests/calculators.rs` |
| Exportar workbook XLSX (58/58 entidades, 68 abas) | — | Implementado/testado | Implementado (nativo; seletor nativo) | `tests/workbook.rs`, `tests/parity.rs` |
| Exportar workbook ODS nativo | — | **Implementado/testado** | **Implementado/testado** (template ODS embutido + injeção XML; sem LibreOffice) | `export_ods_native`, `tests/workbook.rs::native_ods_and_pdf_export_are_self_contained_for_mobile`; reabertura no LibreOffice validada |
| Exportar PDF completo do workbook | — | **Implementado/testado** (PDF nativo 139 abas; sem LibreOffice) | **Implementado/testado** (mesmo gerador nativo) | `export_pdf_native`, `reports::render_text_pdf`; contém rótulos/dados por aba; fórmulas/gráficos ficam no XLSX/ODS |
| Importar workbook (XLSX/ODS) | — | Implementado | Implementado (seletor nativo + upload base64; ODS por `calamine`) | `tests/workbook.rs` |
| 5 relatórios (inclui DRE competência+caixa) JSON/CSV/PDF | parcial | Implementado/testado | Implementado | `tests/parity.rs`, `tests/crud_domain.rs::dre_reports_competence_and_cash_with_consistent_totals` |
| 57 modelos CSV | 14 modelos fixos | Implementado | Implementado | `/api/models/csv` |
| Backup/restauração SQLite | — | Implementado + criptografia opcional (Argon2id/XChaCha20-Poly1305) | Implementado (seletor nativo) + criptografia opcional | `tests/backup.rs` (roundtrip, senha errada, adulteração, ZIP bomba) |
| Ativação offline KVS2 → KVR → KVA + KRL / Minha Licença | `LICENCA` informativa | Implementado/testado (keyring embutido nova chave) | Implementado; identidade por instalação persistida (`0600`) | `tests/kva_activation.rs`, `tests/mobile_identity.rs` |
| Atualizador | — | Implementado (feed assinado, staging, backup, rollback, histórico) | **Loja oficial** (Google Play/App Store); apply pelo app recusado | `tests/updater.rs`, `tests/updater_flow.rs` |
| Segurança local | — | Token/cookie, Host/Origin, CSP, **rate limit 300/10s** | Loopback + cleartext restrito a 127.0.0.1/localhost | `server.rs` + `tests/http_api.rs` |
| CPF/CNPJ/CEP | fórmulas na planilha | Backend valida dígitos/CEP | Mesmo backend | `tests/crud_domain.rs::brazilian_documents_and_cep_are_validated_backend_side` |
| Filiais / metas | abas `00_FILIAIS` / `VEN_METAS` | Implementado/testado | Implementado | `tests/crud_domain.rs::branches_goals_and_goal_attainment_by_seller_and_month` |
| Criptografia em repouso do banco ativo | — | **Pendente** (SQLite texto claro + permissões/sandbox) | **Pendente** (sandbox do SO) | decisão em `SECURITY.md`; backups podem ser cifrados com senha |
| Atualização pela loja | — | — | **Bloqueado externo** (conta/keystore Play presente só para assinatura; Apple ausente) | ver `SIGNING.md` |

## 3. Matriz de plataformas e estado de entrega

Estados individuais: **Compilado**, **Empacotado**, **Assinado**, **Instalado**,
**Executado**, **Testado**, **Homologado**, **Bloqueado externo**.

| SO / arquitetura | Formato | Build | Assinatura | Instalado/executado | Homologado |
|---|---|---|---|---|---|
| Linux x86_64 | `.deb`/`.rpm`/`.AppImage` | Compilado/empacotado (CI) | Não assinado | `.deb` instalado, executado 25 s sob Xvfb, banco criado, removido em CI | Parcial (runtime headless; GUI completa/distros não) |
| Linux ARM64 | `.deb`/`.rpm`/`.AppImage` | Compilado/empacotado (CI ARM64); testes nativos Rust OK | Não assinado | Não executado em dispositivo/VM ARM64 | Não |
| Windows x86_64 | NSIS `.exe` + `.msi` | Compilado/empacotado; testes nativos Rust OK | **Não assinado** (sem Authenticode) | Não instalado/executado em GUI | Não |
| Windows 11 ARM64 | NSIS `.exe` | Compilado/empacotado (CI) | **Não assinado** | Não instalado/executado | Não |
| macOS Intel x86_64 | `.app`/`.dmg` | Compilado/empacotado | **Não assinado/notarizado** | Não instalado/executado | Não |
| macOS Apple Silicon | `.app`/`.dmg` | Compilado/empacotado (CI); testes nativos Rust OK | **Não assinado/notarizado** | Não instalado/executado | Não |
| Android ARM64/ARMv7/x86_64/x86 | APK universal/por ABI, AAB | Compilado/empacotado (CI) | **Release assinado** quando secrets `ANDROID_KEYSTORE_*` presentes (workflow verifica `apksigner`/`jarsigner`); debug com debug keystore | Emulador x86_64 API 35 (CI) | Parcial (emulador; sem dispositivo físico/Play) |
| iOS/iPadOS ARM64 | `.app` simulador/dispositivo | Compilado (CI macOS/Xcode) | **Sem codesign/provisioning** | Simulador (CI) | Não (sem dispositivo físico/TestFlight) |

## 4. Bloqueios externos

Authenticode Windows; Apple Developer/certificados/provisioning/notarização;
conta Google Play + service account; App Store Connect; segredo
`UPDATER_PRIVATE_KEY_PEM` no CI; dispositivos/ambientes nativos para homologação
completa. O keystore Android de release está presente nos secrets do repositório.
Detalhes em `SIGNING.md`, `HOMOLOGATION.md`, `RELEASES.md` e no relatório
`FINALIZACAO-0.4.0.md`.
