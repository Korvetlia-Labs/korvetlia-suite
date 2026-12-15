# Preservação da Chave de Desenvolvedor — Korvetlia Suite

Documento de preservação (Fase A). **Nenhum valor privado é registrado aqui.**

## Existência confirmada

| Item | Valor público |
|---|---|
| Chave privada de desenvolvimento | `~/.config/korvetlia/keys/dev_private.pem` (fora do workspace E do Git; dir 700, arquivo 600) — migrada em 2026-12-15 |
| Chave pública embutida | `DEV_PUBLIC_KEY_B64` em `app/infrastructure/licensing.py` |
| Fingerprint SHA-256 da pública (bytes crus) | `a2f6b1e31a4419057675cab774d5112f3b4f0291f1635ab29d784a90d03ad39a` |
| key_id (derivado do fingerprint) | `dev-a2f6b1e31a441905` |
| Correspondência privada↔pública | **Verificada por execução** (pública derivada da privada == embutida) |
| Arquivos `.lic` emitidos localizados | Nenhum no projeto/`~/Documentos/Korvetlia Suite` (verificado por nome) |

## Uso atual

- Assina licenças de **desenvolvimento** via `scripts/issue_license.py`
  (lê a chave de arquivo explicitamente informado ou variável de ambiente).
- O aplicativo verifica com a pública embutida (`verify_license`).
- Testes automatizados usam chaves **descartáveis** (nunca esta chave).

## Proteção

- `.gitignore` cobre `licensing/keys/` e `*.pem`/`*.lic` (verificado com
  `git check-ignore`).
- Nunca enviada ao GitHub Actions, nunca embutida em binários, nunca impressa.
- Permissões do arquivo: `600` (somente o proprietário).

## Compatibilidade

- Formato atual `korvetlia-license/1` continua verificável (ver
  `LICENSE_IMPLEMENTATION_AUDIT.md`); a evolução comercial (v2) preserva
  a verificação de licenças v1 e desta chave.
- A chave de produção futura terá key_id próprio e **não** substituirá esta.

## Migração para fora do workspace (2026-12-15)

Sequência executada e verificada: cópia para
`~/.config/korvetlia/keys/` (700/600) → checksums idênticos → pública
derivada da cópia confere fingerprint/`key_id` → assinatura+verificação
com a cópia = `VALIDA` → suíte (80 testes) verde → **somente então** a
cópia dentro do workspace foi removida. Emissor/testes resolvem a chave
por `KORVETLIA_DEV_KEY_PATH` ou pelo caminho externo padrão.

**Backup criptografado:** `~/.config/korvetlia/keys/dev_private.pem.enc`
(AES-256-CBC, PBKDF2 200k iterações; round-trip verificado) **e** o v2
autenticado `dev_private.pem.enc.v2` (AES-256-GCM, PBKDF2-HMAC-SHA256
600k, salt+nonce aleatórios). **Migração concluída pelo proprietário**
(script `scripts/recovery/migrate_dev_key_backup.py` em terminal local):
o v2 existe (175 bytes, magic `KORBKP02`), a verificação com frase errada
rejeita (`InvalidTag`) e o `BACKUP_PASSPHRASE.txt` **não está mais no
disco** (removido pelo próprio script somente após fingerprint+v2
conferirem). O legado `.enc` permanece preservado até o proprietário
decidir aposentá-lo. Permissão **não** é criptografia em repouso.

## Recuperação

Se o arquivo for perdido: a pública embutida **não** permite recriar a
privada. Recuperação somente a partir do backup criptografado acima ou de
cópia off-line do proprietário. Sem backup, licenças dev futuras exigiriam
nova chave dev — decisão exclusiva do proprietário.
