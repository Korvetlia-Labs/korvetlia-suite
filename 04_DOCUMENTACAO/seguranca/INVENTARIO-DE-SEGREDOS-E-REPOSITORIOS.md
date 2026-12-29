# INVENTÁRIO DE SEGREDOS E AUDITORIA DE REPOSITÓRIOS

**Estado do documento:** RASCUNHO (evidência da auditoria do Prompt Zero) · **Data:** 29/12/2026  
**Escopo:** `korvetlia-suite`, `korvetlia-suite-license-manager`, `korvetlia-suite-website` e espelhos privados.

## 1. Visibilidade oficial (correção vinculante)

| Repositório | Visibilidade | Verificação |
|---|---|---|
| `Korvetlia-Labs/korvetlia-suite` | **Público** | `gh api repos/Korvetlia-Labs/korvetlia-suite --jq .visibility` → `public` |
| `Korvetlia-Labs/korvetlia-suite-website` | **Público** | `gh api ... --jq .visibility` → `public` |
| `Korvetlia-Labs/korvetlia-suite-license-manager` | **Privado** | `gh api ... --jq .visibility` → `private` |

- O produto e o site são públicos **para transparência/distribuição controlada**, sem alterar a licença proprietária (`PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.`).
- O License Manager permanece privado; nenhum código administrativo deve ser copiado para repositórios públicos.
- Titularidade/permissões/colaboradores não foram alterados além da visibilidade.

## 2. Auditoria de segredos (histórico completo, branches e tags)

| Verificação | Produto | License Manager | Website |
|---|---|---|---|
| Arquivos de chave/keystore/certificado/`.env`/banco/backup no histórico | Nenhum | Nenhum | Nenhum |
| Padrões de chave privada/tokens (`BEGIN PRIVATE KEY`, `ghp_`, `github_pat_`, `AKIA...`) | Nenhuma ocorrência real; apenas documentação `keys/README.md` com texto explicativo | Apenas strings de asserção em teste estático (`tests/ui_static.rs`), não chaves | Nenhuma |
| Histórico antigo `docs/developer/CI_SECRETS.md` (produto) | Apenas nomes de secrets e procedimento; nenhum valor real | — | — |
| Binário `uol-agent` no pacote v1.0.0 | Sem chave privada; valida com keyring público; sem chave pública de produção embutida | — | — |
| `git fsck` nos espelhos de backup | Sem erros reportados | — | — |
| `.gitignore` | Ignora bancos/backups/segredos (verificar por repo) | idem | sem artefatos sensíveis |

## 3. Evidências dos comandos (resumo)

- Varredura de caminhos sensíveis no histórico: `git log --all --name-only` + filtro por `.jks`, `.keystore`, `.p12`, `.pfx`, `.pem`, `.key`, `.env`, `secret`, `credential`, `id_rsa`, `id_ed25519`, `.db`, `.sqlite`, `.uolbackup`, `.uollic`, `.uolstate`.
- Varredura de conteúdo em todos os commits (`git rev-list --all` + `git grep -I -l -E ...`).
- Visibilidade verificada via GitHub CLI (`gh api repos/... --jq .visibility`).
- Nenhum token/segredo foi impresso nos logs.

## 4. Riscos residuais e regras

1. O repositório antigo do produto (aplicativo Python/Kivy) permanece no histórico/tags preservados; contém apenas `CI_SECRETS.md` com **nomes** de secrets. Não há indício de segredo real.
2. Pessoas com acesso ao GitHub/e-mail/cofre podem alterar a visibilidade ou vazar dados: recomenda-se 2FA, revisão periódica de colaboradores e branch protection quando disponível (sem alterar permissões sem autorização).
3. Não commitar dados de clientes, bancos, backups, `.uolreq`/`.uollic` reais de terceiros ou chaves em repositórios públicos.
4. Antes de releases públicas: revisar artefatos (sem bancos/segredos), anexos de notas e logs de CI.
5. Em caso de segredo exposto: seguir `POLITICA-DE-CHAVES-E-CERTIFICADOS.md` e `PROCEDIMENTO-DE-RESPOSTA-A-INCIDENTES.md`.

## 5. Pendências

- [ ] Ativar/confirmar 2FA e proteção de branch na conta/organização (requer autorização).
- [ ] Revisar secrets do GitHub Actions (o billing bloqueou execuções do workflow do site; não há deploy).
- [ ] Reauditar após o Prompt 2 (novos diretórios do Dashboard e workflows).
- [ ] Confirmar que nenhum binário/artefato de release contém segredos ou dados de teste.

*Registro de auditoria interna — não contém valores de segredos.*
