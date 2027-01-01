<p align="center">
  <img src="01_PRODUCAO/KORVETLIA_SUITE/assets/branding/logo-com-tipografia.png" alt="Korvetlia Suite — logotipo oficial" width="420">
</p>

# KORVETLIA SUITE

**Gestão Empresarial Integrada** — CRM · ERP · BI · Financeiro · Comercial · Estoque · Compras · Serviços · Produção · Marketing · Pessoas · Documentos · Fiscal Gerencial · 45 Calculadoras · Dashboard local offline-first · Planilha completa XLSX/ODS/PDF.

- **Titularidade comercial:** Korvetlia / Korvetlia Labs
- **Contato oficial:** jonathandebritolabs@gmail.com
- **Licença:** PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.
- **Release oficial atual:** **`v0.6.0`** — <https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.6.0>
- **Licenciamento:** offline-first **KVS2 → KVR → KVA** (Ed25519), com limite finito e configurável de instalações por licença; autorização individual por instalação vinculada a chave/hardware, revogação offline por lista assinada (KRL) e auditoria local. Nenhum servidor, conta online ou telemetria é obrigatório.
- **Plataformas da release:** Linux x86_64/ARM64 (`.deb`, `.rpm`, `.AppImage`), Windows x64/ARM64 (NSIS; x64 também MSI), macOS Intel/Apple Silicon (`.dmg`), Android (APK universal e por ABI + AAB assinados) e iOS/iPadOS ARM64 (**IPA não assinado**, não instalável diretamente sem conta Apple Developer/provisioning; app validado em simulador).

> Este é um produto comercial real, não uma demonstração. Os dados ficam na máquina do usuário (SQLite local); não há telemetria, publicidade, conta em nuvem obrigatória nem envio automático de dados.

## Apresentação

O Korvetlia Suite reúne a planilha empresarial completa (XLSX/ODS/PDF) e o Dashboard desktop/mobile offline-first com **58 entidades em 15 módulos**, 45 calculadoras, 16 templates, 11 kits operacionais, 5 relatórios (incluindo DRE) em JSON/CSV/PDF nativo, backup/restauração verificada, importação/exportação CSV/JSON e planilha completa de 139 abas gerada nativamente em XLSX, ODS e PDF — sem LibreOffice — em desktop e mobile.

## Funcionalidades principais

- **CRM, vendas, compras, estoque, financeiro, serviços, produção, marketing, pessoas, documentos e fiscal gerencial** com CRUD schema-driven, cálculos e indicadores reconciliados.
- **Dashboards e BI:** KPIs, séries, funil, alertas e gráficos locais.
- **45 calculadoras** com memória de cálculo, interpretação e exemplos.
- **Templates e kits operacionais**, execuções com formulários/checklists/briefings e relatórios.
- **Planilha completa (139 abas):** exportação nativa XLSX/ODS/PDF (com dados ou vazia) e importação controlada com pré-visualização, confirmação, backup automático e transação.
- **Intercâmbio:** CSV (UTF-8 BOM), JSON, PDF e modelos por entidade; importação validada com simulação antes de aplicar.
- **Backup/restauração:** ZIP/SQLite com manifesto, SHA-256 e restauração preservando o banco anterior.
- **Atualizador:** manifesto assinado, verificação SHA-256, staging, confirmação, rollback e histórico (modo assistido/manual).
- **Segurança local:** API em `127.0.0.1` com token de sessão, validação Host/Origin, rate limiting, CSP e auditoria.

## Licenciamento offline seguro (v0.6.0)

1. **KVS2** é o serial comercial assinado pelo License Manager: identifica licença, titular, produto, modalidade e **limite finito de instalações** (padrão 1, configurável de 1 a 100). Ele **não ativa sozinho**; seriais KVS1 antigos e chaves legadas são rejeitados.
2. O Dashboard gera uma **solicitação KVR** exclusiva da instalação (chave Ed25519 local + fingerprint `uol-hw-v1`), sem incluir o serial comercial.
3. O administrador importa o KVR no **License Manager**, verifica licença/cota e emite uma **autorização KVA** individual assinada com Ed25519 em transação atômica.
4. O Dashboard valida a KVA localmente (assinatura, hash, produto, licença, instalação, hardware com tolerância controlada a um componente, expiração, integridade e revogação local) usando apenas chaves públicas embutidas (keyring 0.6.0). O assistente guiado mostra cada etapa, pré-visualiza a KVA sem gravar e a Ajuda integrada explica os erros e o glossário do fluxo.
5. **Cota, transferência e revogação:** uma KVA vale para uma instalação; reutilizá-la em outro dispositivo/reinstalação falha. Para transferir, revogue a KVA antiga e emita outra; exporte a lista assinada **KRL** e importe no Dashboard para revogação offline (não é instantânea). A chave privada administrativa nunca sai do License Manager.

Consulte [Licenciamento no Dashboard](docs/desktop-mobile/LICENSING.md) e a documentação do License Manager para o fluxo administrativo completo. Limites reais: sem internet não há revogação instantânea; administrador local pode manipular arquivos/binário local — a criptografia impede forjar autorizações e reutilizar KVA entre instalações, não é proteção inviolável.

## Instalação e uso

Baixe os pacotes na [release oficial v0.6.0](https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.6.0) e confira `SHA256SUMS.txt` e as assinaturas Ed25519 `<arquivo>.sig`:

```bash
sha256sum -c SHA256SUMS.txt
```

- **Linux:** `.deb`, `.rpm` ou `.AppImage` (x86_64 e ARM64).
- **Windows:** instalador NSIS `.exe` (x64/ARM64) ou `.msi` (x64). Sem Authenticode, o SmartScreen pode alertar; confira os hashes.
- **macOS:** `.dmg` Intel e Apple Silicon (assinatura ad-hoc; sem notarização, use clique direito → Abrir ou remova a quarentena).
- **Android:** APK universal ou por ABI assinados; AAB para Google Play (não instalável diretamente).
- **iOS/iPadOS:** `korvetlia-suite-0.6.0-ios-arm64-unsigned.ipa` é **não assinado** e **não instala diretamente**; requer assinatura Apple Developer/provisioning. App Store/TestFlight dependem de conta Apple e App Store Connect.

### Compilar localmente (Dashboard)

```bash
cd apps/korvetlia-suite-dashboard/frontend && pnpm install --frozen-lockfile && pnpm build
cd ../src-tauri && cargo test --locked && cargo build --locked --release
./target/release/korvetlia-suite-dashboard --no-open --port 7878   # http://127.0.0.1:7878
```

Shell Tauri 2 desktop/mobile: `apps/korvetlia-suite-dashboard/desktop/src-tauri` (capabilities em `capabilities/default.json`; requer dependências de sistema WebKit/GTK para compilar localmente; o CI compila todos os alvos).

## Documentação

- [Dashboard — arquitetura, licença, testes, atualizador, mobile e segurança](docs/desktop-mobile/LICENSING.md)
- [Notas da release 0.6.0](docs/desktop-mobile/RELEASE-NOTES-0.6.0.md) · [Changelog](docs/desktop-mobile/CHANGELOG.md) · [Homologação e evidências](docs/desktop-mobile/HOMOLOGATION.md) · [Compatibilidade](docs/desktop-mobile/COMPATIBILITY.md)
- [Arquitetura](04_DOCUMENTACAO/arquitetura/ARQUITETURA.md) · [Licenciamento](04_DOCUMENTACAO/licenciamento/LICENCIAMENTO.md) · [Segurança](04_DOCUMENTACAO/seguranca/SEGURANCA-E-PRIVACIDADE.md) · [Manual](04_DOCUMENTACAO/usuario/MANUAL-COMPLETO.md)
- [Site institucional](https://korvetlia-labs.github.io/korvetlia-suite-website/) e repositórios irmãos `korvetlia-suite-license-manager` (administrativo) e `korvetlia-suite-website`.

## Estrutura

```text
korvetlia-suite/
├── apps/korvetlia-suite-dashboard/   # runtime Rust + UI React/Vite + shell Tauri 2 desktop/mobile
├── shared/dashboard/                 # metadados e keyring público KVA (somente chave pública)
├── docs/desktop-mobile/              # licenciamento, arquitetura, testes, homologação, release notes
├── 01_PRODUCAO/, 02_BUILD/, 03_TESTES/, 04_DOCUMENTACAO/, 05_VERSOES_COMERCIAIS/
├── .github/workflows/                # CI e pipeline de release fail-closed
└── README.md · CHANGELOG.md · LICENSE-PROPRIETARIA.md · EULA.md
```

**KORVETLIA SUITE — Gestão Empresarial Integrada.**  
Contato oficial: **jonathandebritolabs@gmail.com**  
**PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.**
