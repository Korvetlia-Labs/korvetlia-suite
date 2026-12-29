# POLÍTICA DE SEGURANÇA DA INFORMAÇÃO — KORVETLIA SUITE

**Estado do documento:** MINUTA PARA REVISÃO JURÍDICA · **Versão:** 0.1 (Prompt Zero) · **Data:** 29/12/2026  
**Produto:** KORVETLIA SUITE · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Objetivo e abrangência

Proteger a confidencialidade, integridade e disponibilidade dos sistemas, dados, chaves e repositórios da Korvetlia e do Korvetlia Suite, abrangendo: repositórios GitHub (produto/site públicos; License Manager privado), ambientes de desenvolvimento/administração, site, licenciamento UOL, releases e canais de suporte.

## 2. Princípios

1. **Local-first e minimização:** o produto não coleta telemetria; dados de negócio ficam no dispositivo do cliente; o licenciamento trata apenas o necessário.
2. **Menor privilégio:** acessos administrativos restritos e revisados; contas individuais; 2FA quando disponível.
3. **Nada sensível em repositório:** sem chaves privadas, senhas, tokens, keystores, `.env`, bancos de clientes ou backups de produção no Git (incluindo histórico e tags).
4. **Defesa em profundidade:** validação em backend, SQL parametrizado, limites de entrada, CSP, assinatura de releases e verificação de integridade.
5. **Sem alegação de segurança absoluta:** documentar riscos e limitações com transparência.

## 3. Controles técnicos — produto e Dashboard

| Área | Controles |
|---|---|
| Dependências | Revisão de licenças (preferência MIT/Apache/BSD); SBOM em `../engenharia/SBOM-E-DEPENDENCIAS.md`; Cargo.lock/npm lockfiles versionados; sem CDN/scripts remotos em runtime |
| Backend Rust | SQL parametrizado; validação de tipos/FKs; limites de corpo; bind exclusivo em `127.0.0.1`; CSP para arquivos estáticos; sem execução de shell arbitrário; erros sem vazamento de segredos |
| Arquivos importados | Tratar como não confiáveis; validar formato/tamanho; proteger contra ZIP bomb, path traversal e fórmula injection (CSV/XLSX); nunca executar macros/scripts de arquivos importados |
| Banco SQLite | WAL, foreign_keys=ON, busy_timeout, migrações versionadas/aditivas, transações, verificação de integridade, backup consistente; banco fora da pasta de instalação |
| Planilhas | Sem macros obrigatórias, sem conexões externas/Power Query/ActiveX; proteção de planilha sem senha (não criptográfica); validar avisos de fórmula/ligação ao abrir arquivos gerados por terceiros |
| Atualizador | Manifesto JSON assinado Ed25519 com chave separada (UOL/Tauri), SHA-256 por artefato; modos assistido/manual/desativado; sem instalação silenciosa; backup prévio; rollback só autorizado por manifesto |
| Rede | Nenhuma chamada de rede em runtime exceto verificação/obtenção de atualização quando habilitada; sem telemetria; testes sem rede |
| Licenciamento | UOL Core/Agent/Protocol/Security/Hardware; chave privada só no License Manager, cifrada em repouso; cliente valida com chave pública |

## 4. Controles organizacionais

- **Revisão antes de publicar:** auditoria de segredos e dados pessoais no histórico/branches/tags/releases/backups antes de tornar repositório público ou publicar release.
- **Gestão de chaves:** `POLITICA-DE-CHAVES-E-CERTIFICADOS.md`.
- **Fornecedores:** GitHub (código/releases), provedor de e-mail e hospedagem do site; avaliar termos, localização e acessos.
- **Backups:** espelhos privados dos repositórios em `.korvetlia-backups/repos/` (fora de qualquer repositório público); backups administrativos `.uolbackup` criptografados; testar restauração periodicamente.
- **Incidentes:** `PROCEDIMENTO-DE-RESPOSTA-A-INCIDENTES.md` e `../privacidade/PROCEDIMENTO-DE-INCIDENTES.md`.
- **Vulnerabilidades:** canal jonathandebritolabs@gmail.com (assunto “SEGURANÇA”); não há programa de bug bounty nem promessa de recompensa.
- **Conscientização:** orientar usuários a não enviar segredos/dados reais em suporte; usar dados fictícios.

## 5. Segurança no cliente (LICENCIADO)

O LICENCIADO é responsável por: segurança do dispositivo (atualizações, antivírus, bloqueio de tela, criptografia de disco), controle de acesso ao arquivo/banco, senhas fortes, backups protegidos e redes confiáveis. A proteção de planilha e o licenciamento offline são dissuasórios, não criptografia/DRM robusto.

## 6. Verificação e evidências

- Testes automatizados do produto (100/100 em 29/12/2026 — `03_TESTES/RELATORIO-TESTES.json`) incluem casos de segurança/validação/backup.
- License Manager: `cargo test --workspace` (124 testes), clippy/fmt e smoke (30 verificações) — repositório privado.
- Site: validador `scripts/check_site.py` (17.210 verificações) sem scripts externos, sem cookies, sem `innerHTML`/`fetch`.
- Auditoria de segredos dos três repositórios registrada em `INVENTARIO-DE-SEGREDOS-E-REPOSITORIOS.md`.

## 7. Limitações conhecidas

- Não há certificação ISO/SOC, pentest independente ou auditoria de segurança contratada.
- Sem builds/execução nativos em Windows/macOS/Android/iOS neste ambiente; controles específicos de plataforma (Keystore, Keychain, PackageInstaller, assinatura de código) devem ser testados nos builds oficiais.
- O mecanismo de licenciamento offline não impede cópia/edição por quem tem acesso ao arquivo; não é DRM robusto.

## 8. Revisão

Revisar anualmente, após incidentes e a cada nova versão/plataforma/dependência relevante.

*Minuta para revisão jurídica e técnica.*
