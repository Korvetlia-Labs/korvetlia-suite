# CHAVES UOL — PROCEDIMENTO (SEM CHAVES PRIVADAS NESTE REPOSITÓRIO)

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## Regras

1. **Nenhuma chave privada de produção pode ser armazenada, versionada ou distribuída** neste repositório, no pacote comercial, no workbook ou no UOL Agent.
2. O repositório do produto contém apenas documentação e, opcionalmente, **chaves públicas** (keyring) para desenvolvimento/teste — nunca chaves privadas.
3. A chave privada é gerada e custodiada no ambiente administrativo protegido do **KORVETLIA SUITE LICENSE MANAGER** (repositório separado e privado), cifrada em repouso (Argon2id + ChaCha20-Poly1305). Consulte `docs/CHAVES-E-ROTACAO.md` e `keys/README.md` do License Manager.
4. Testes automatizados usam **chaves de desenvolvimento efêmeras**, geradas em diretório temporário (`scripts/gen-dev-keys.sh`), nunca chaves de produção.
5. A chave pública confiável é distribuída ao cliente por keyring (`uol-keyring.json`) ou embutida no build do Agent via variável `UOL_TRUSTED_KEYS` (arquivo gitignored). O pacote v1.0.0 **não contém chave pública de produção**; a geração segura posterior é procedimento administrativo documentado.

## Rotação

- Gere nova chave no License Manager, marque a anterior como `RETIRED` (continua validando licenças antigas) ou `REVOKED` (rejeita), distribua o novo keyring público e reemita licenças quando necessário.
- Nunca remova uma chave pública `RETIRED` enquanto existirem licenças vitalícias/legadas sem expiração válidas assinadas por ela.
- Registre eventos e mantenha backup administrativo criptografado (`.uolbackup`).

## Verificação de integridade do repositório

Antes de publicar/entregar, execute uma busca por padrões de chave privada (`BEGIN PRIVATE KEY`, `BEGIN OPENSSH PRIVATE KEY`, `gho_`, `github_pat_`) e confirme que não há `.env`, bancos administrativos, `.uolbackup`, `.uolstate` ou chaves privadas versionados. O `.gitignore` do produto e do License Manager cobre esses artefatos.
