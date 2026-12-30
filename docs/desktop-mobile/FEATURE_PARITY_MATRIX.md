# Matriz de paridade funcional — Desktop × Mobile × Planilha

Atualizado em 30/12/2026 para o Dashboard 0.3.0. Legenda de estado:
**Implementado** (código + teste/evidência), **Parcial**, **Pendente**,
**Bloqueado externo** (depende de credencial/conta/ambiente), **Não aplicável**.

## 1. Cobertura das 56 entidades / 15 módulos

Todas as 56 entidades têm tabela SQLite, CRUD, validações de tipo/obrigatório/FK,
auditoria e interface genérica schema-driven; todas entidades físicas (55) têm
modelo CSV e as 56 são exportadas para 68 abas mapeadas do workbook de 139 abas.

| Módulo | Entidades (56) | CRUD/regras | Desktop | Mobile | Lacuna principal |
|---|---|---|---|---|---|
| CRM | 4 (`pipeline_stages`, `leads`, `clients`, `activities`) | Implementado | Implementado/testado (Rust + HTTP/UI smoke) | Implementado (mesmo núcleo/UI responsiva) | validação completa CPF/CNPJ |
| Vendas | 4 (`products`, `services`, `orders`, `order_items`) | Implementado (totais, reconciliação de parcelas/estoque) | Implementado/testado | Implementado | orçamento como status de pedido; metas anuais |
| Compras | 3 (`suppliers`, `purchases`, `quotes`) | Implementado (títulos/estoque reconciliados) | Implementado/testado | Implementado | rateios fiscais finos |
| Estoque | 4 (`stock_movements`, `stock_balances`, `warehouses`, `stock_counts`) | Implementado (saldo derivado, ajuste automático de inventário) | Implementado/testado | Implementado | saldo consolidado por produto (não por depósito) |
| Financeiro | 5 (`finance_titles`, `settlements`, `cash_movements`, `transfers`, `budgets`) | Implementado (aging, DRE, orçamento, caixa/transferências) | Implementado/testado | Implementado | DRE por competência linha a linha |
| Serviços | 2 (`service_orders`, `service_time_entries`) | Implementado | Implementado | Implementado | — |
| Produção | 3 (`bom_items`, `production_orders`, `production_consumptions`) | Implementado (consumo/entrada automáticos reconciliados) | Implementado/testado | Implementado | rateio de perdas/custos industriais fino |
| Fiscal gerencial | 2 (`fiscal_documents`, `fiscal_obligations`) | Implementado (não emite NF-e/declarações) | Implementado | Implementado | integração oficial SEFAZ (fora do escopo) |
| Projetos | 2 (`projects`, `tasks`) | Implementado | Implementado | Implementado | — |
| Equipe | 4 (`employees`, `timesheets`, `absences`, `reimbursements`) | Implementado | Implementado | Implementado | não substitui folha oficial |
| Marketing | 1 (`campaigns`) | Implementado | Implementado | Implementado | — |
| Documentos | 1 (`documents`) | Implementado | Implementado | Implementado | links locais/validade; sem upload em nuvem |
| Templates | 2 (`templates`, `template_instances`) | Implementado (instalar/personalizar/rebase) | Implementado/testado | Implementado | — |
| Kits e Operações | 13 (`forms`, `form_responses`, `checklists`, `checklist_items`, `procedures`, `briefings`, `messages`, `journeys`, `action_plans`, `manuals`, `kits`, `kit_components`, `kit_executions`) | Implementado (execução, checklist, evidências, relatório) | Implementado/testado | Implementado | — |
| Configuração | 6 (`settings`, `companies`, `cost_centers`, `finance_categories`, `finance_accounts`, `payment_methods`) | Implementado | Implementado | Implementado | filial não modelada |

## 2. Recursos transversais

| Recurso | Planilha (139 abas) | Desktop Tauri | Mobile Android/iOS | Evidência / lacuna |
|---|---|---|---|---|
| Dashboard executivo + produção/admin | Fórmulas/gráficos no workbook | Implementado/testado | Implementado | `tests/parity.rs`, smoke UI |
| 45 calculadoras | 45 | Implementado/testado (valores de referência) | Implementado | `tests/calculators.rs` |
| Exportar workbook XLSX (56/56 entidades, 68 abas) | — | Implementado/testado | Implementado (nativo; Downloads/seletor nativo) | `tests/workbook.rs`, `tests/parity.rs`; mobile validado em emulador (ver `HOMOLOGATION.md`) |
| Exportar workbook ODS | — | Implementado (LibreOffice local) | **Parcial/Não aplicável no aparelho**: requer LibreOffice desktop; UI desabilita e orienta XLSX | `ods_export_is_native_odf_when_libreoffice_available` |
| Exportar workbook PDF completo | — | Implementado (LibreOffice, 139 abas, ~17 MB/72 s) | **Não aplicável no aparelho** (sem LibreOffice); usar XLSX ou relatórios PDF | validação local HTTP 200 `%PDF-1.7` |
| Importar workbook (XLSX/ODS) | — | Implementado (preview/apply/backup/transação) | Implementado (seletor nativo + upload base64; ODS lido por `calamine` sem LibreOffice) | `tests/workbook.rs`; mobile picker nativo |
| 5 relatórios (inclui DRE) JSON/CSV/PDF | parcial (abas REL_*) | Implementado/testado | Implementado (PDF/CSV nativos) | `tests/parity.rs` |
| 55 modelos CSV | 14 modelos fixos | Implementado | Implementado | `/api/models/csv` |
| Backup/restauração SQLite | — | Implementado/testado | Implementado (salvar/abrir no seletor nativo) | `tests/backup.rs` |
| Ativação por serial KVS1 / Minha Licença | `LICENCA` informativa | Implementado/testado (UOL produção) | Implementado; identidade por instalação persistida (`0600`) | `tests/serial_activation.rs`, `tests/mobile_identity.rs` |
| Atualizador | — | Implementado (feed assinado, staging, backup, rollback, histórico) | **Loja oficial** (Google Play/App Store); apply pelo app recusado | `tests/updater.rs`, `tests/updater_flow.rs` |
| Segurança local (token/cookie, Host/Origin, CSP) | — | Implementado/testado | Implementado (loopback + cleartext restrito a 127.0.0.1/localhost) | `server::security_tests`, smoke 401 |
| Seletor nativo de arquivos / salvar | — | Implementado via plugins Tauri | Implementado via plugins Tauri (SAF/content URI/file URI) | dependências `tauri-plugin-dialog/fs`; teste manual no emulador |
| Compartilhamento direto (share sheet) | — | Não aplicável | **Parcial**: salvar no destino do sistema; sem folha de compartilhamento dedicada | lacuna documentada |
| Criptografia em repouso | — | **Pendente** (SQLite texto claro + permissões/sandbox) | **Pendente** (sandbox do SO; sem SQLCipher) | decisão em `SECURITY.md` |
| Atualização pela loja | — | — | **Bloqueado externo** (conta/keystore Play; Apple Developer/App Store Connect) | ver `SIGNING.md` |

## 3. Matriz de plataformas e estado de entrega

Estados individuais: **Compilado**, **Empacotado**, **Assinado**, **Instalado**,
**Executado**, **Testado**, **Homologado**, **Bloqueado externo**.

| SO / arquitetura | Formato | Build | Assinatura | Instalado/executado | Homologado |
|---|---|---|---|---|---|
| Linux x86_64 | `.deb`/`.rpm`/`.AppImage` | Compilado/empacotado (CI) | Não assinado | `.deb` instalado, executado 25 s sob Xvfb, banco criado, removido em CI | Parcial (runtime headless; GUI completa/distros não) |
| Linux ARM64 | `.deb`/`.rpm`/`.AppImage` | Compilado/empacotado (CI ARM64); testes nativos Rust OK | Não assinado | Não executado em dispositivo/VM ARM64 | Não |
| Windows x86_64 | NSIS `.exe` + `.msi` | Compilado/empacotado; testes nativos Rust OK | Não assinado (sem Authenticode) | Não instalado/executado em GUI | Não |
| Windows 11 ARM64 | NSIS `.exe` | Compilado/empacotado (CI) | Não assinado | Não instalado/executado | Não |
| macOS Intel x86_64 | `.app`/`.dmg` | Compilado/empacotado | Não assinado/notarizado | Não instalado/executado | Não |
| macOS Apple Silicon | `.app`/`.dmg` | Compilado/empacotado; testes nativos Rust (CI) | Não assinado/notarizado | Não instalado/executado | Não |
| Android ARM64 | APK debug (debug keystore) / APK+AAB release unsigned | Compilado/empacotado (CI) | Release **não assinado**; debug só validação | Emulador: ver `HOMOLOGATION.md` | Não (sem dispositivo físico/Play) |
| Android ARMv7 | APK debug + release unsigned | Compilado/empacotado (CI) | Release não assinado | Não executado em dispositivo ARMv7 | Não |
| Android x86_64 | APK debug (emulador) + release unsigned | Compilado/empacotado; executado em emulador API 35 | Debug de validação | Emulador Android (CI) | Parcial (emulador) |
| Android x86 | APK debug + release unsigned | Compilado/empacotado (CI) | Release não assinado | Não executado | Não |
| iOS/iPadOS ARM64 | `.app` simulador/dispositivo sem assinatura | Compilado (CI macOS/Xcode) | Sem codesign/provisioning | Simulador (CI, se disponível) | Não (sem dispositivo físico/TestFlight) |

## 4. Bloqueios externos

Certificados Authenticode/Apple, conta Google Play + keystore de release, conta
Apple Developer/provisioning/notarização, autorização expressa de publicação e
dispositivos/ambientes nativos para homologação completa. Detalhes em
`SIGNING.md` e `HOMOLOGATION.md`.
