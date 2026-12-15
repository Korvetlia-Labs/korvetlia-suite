# Operações do Emissor Administrativo

Ferramenta privada do emissor: `scripts/issuer.py` (não vai aos instaladores).

## Comandos

```bash
# Conferir uma solicitacao recebida do cliente
python scripts/issuer.py inspect-request cliente.req

# Emitir (chave EXPLICITA, fora do repositorio)
python scripts/issuer.py issue --from-req cliente.req \
  --licensee-ref "Cliente Exemplo LTDA" --edition pro \
  --features crm,erp,templates --maintenance-until 2027-12-31 \
  --key-file /segredo/producao.pem --key-id prod-<fingerprint16> \
  --out cliente.lic

# Inspecionar/verificar uma licenca
python scripts/issuer.py inspect-license cliente.lic

# Transferir para nova instalacao (nova .req do cliente)
python scripts/issuer.py transfer --license cliente.lic --to-req novo.req \
  --reason "troca de equipamento" --key-file /segredo/producao.pem \
  --key-id prod-<fingerprint16> --out cliente-novo.lic

# Historico
python scripts/issuer.py list
```

## Garantias operacionais

- A chave emissora é sempre explícita (`--key-file` ou
  `KORVETLIA_ISSUER_KEY_PEM`); o emissor **avisa em voz alta** se a chave
  for a de desenvolvimento (fingerprint confere) — não usar para clientes.
- `--test-key`: chave efêmera em memória para demonstração/testes; ledger
  marca `mode=test` e a licença **não** verifica no registro padrão
  (`key_id desconhecido: test-ephemeral`) — comportamento intencional.
- Ledger JSONL (`~/.korvetlia-issuer/ledger.jsonl`, configurável) registra
  eventos `issued`/`transferred` com ids, key_id, edição e motivo —
  **sem segredos**.
- Edições/features são configuráveis no código (`EDITION_FEATURES`);
  nenhum preço/plano está fixado no sistema.

## Fluxo legado

`scripts/issue_license.py` (v1) continua disponível para compatibilidade
com licenças antigas; novas emissões comerciais devem usar o `issuer.py`.
