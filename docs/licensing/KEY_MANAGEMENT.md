# Gestão de Chaves e Rotação

## Identidades separadas (nunca confundir)

| Identidade | Papel | Onde vive a privada | Onde vive a pública |
|---|---|---|---|
| **Desenvolvedor** (existente) | Dev/autorização interna do proprietário | `~/.config/korvetlia/keys/dev_private.pem` (700/600, fora do workspace e do Git; backup `.enc` AES-256) | Embutida no app + registro `dev-a2f6b1e31a441905` |
| **Emissora de produção** | Assinar licenças comerciais | **Fora do repo/GitHub** (cofre do emissor) — **ainda não gerada** | Registro `TRUSTED_KEYS` ao entrar em operação |
| **Instalação do cliente** | Vincular licença ao dispositivo | Armazenamento seguro do aparelho | Dentro do payload da licença (e do `.req`) |
| **Teste** | Testes automatizados | Memória (efêmera) | Registro em runtime nos testes |

## Registro de chaves confiáveis (`TRUSTED_KEYS`)

Cada entrada: `key_id`, `purpose` (developer/production/test),
`environment`, `status` (`active`|`retired`), `public_key_b64`,
`not_before`, `not_after`. Somente **públicas** entram no código/app.

## Rotação (sem invalidar o passado)

1. Gerar novo par emissor em ambiente protegido (fora do GitHub Actions).
2. Registrar a nova pública como `active` em release futura do app.
3. Marcar a anterior como `retired` — ela **continua verificando**
   licenças antigas (a verificação resolve por `key_id`).
4. Remover uma pública do registro somente com plano de migração e
   autorização do proprietário (reemissão em massa antes disso).
5. A chave de **desenvolvedor permanece** no registro ao lado da de
   produção; sua remoção não está prevista.

## Criação da chave de produção (ação do proprietário)

Não gerada nesta etapa. O emissor já tem o comando `keygen`, que recusa
gravar dentro do repositório, grava a privada com permissão 600 e imprime
apenas a chave pública e a entrada pronta para `TRUSTED_KEYS`:

```bash
.venv/bin/python scripts/issuer.py keygen \
  --out "$HOME/.config/korvetlia/keys/prod_private.pem"
```

Depois:

1. Guardar a privada em cofre e fazer backup off-line (nunca versionar
   nem enviar por chat/CI).
2. Copiar a entrada JSON impressa (`purpose: production`) para
   `TRUSTED_KEYS` em `app/infrastructure/licensing.py`, sem remover a
   entrada de desenvolvimento.
3. Testar emissão/verificação com par de teste separado
   (`tests/licensing/` cobre o fluxo; a chave real nunca é usada em teste).
4. Rodar `scripts/release/production_gate.py` e confirmar
   `licensing_production_key = APROVADO`.

Detalhes em `ISSUER_OPERATIONS.md` e `docs/developer/PRODUCTION_GATE.md`.
