# Operações do Emissor Administrativo

Ferramenta privada do emissor: `scripts/issuer.py` (não vai aos instaladores).

## Comandos

```bash
# Gerar chave de producao FORA do repositorio (imprime so a publica)
python scripts/issuer.py keygen --out ~/.config/korvetlia/keys/prod_private.pem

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

# Registrar o recibo de ativacao gerado pelo cliente (activation.json)
python scripts/issuer.py import-activation --receipt activation.json

# Consultar ativacoes por licenca/dispositivo (e revogacoes)
python scripts/issuer.py activations

# Registrar revogacao (vale quando a licenca for reemitida/atualizada)
python scripts/issuer.py revoke --license-id KOR-XXXX --reason "chargeback"

# Backup e restauracao do ledger (com checksum)
python scripts/issuer.py backup-ledger --out /seguro/ledger-backup.jsonl
python scripts/issuer.py restore-ledger --backup /seguro/ledger-backup.jsonl \
  --ledger ~/.korvetlia-issuer/ledger.jsonl
```

## Registro de ativacoes e "um computador ativo"

Ao ativar, o aplicativo grava `activation.json` no diretorio de dados,
assinado com a chave privada da instalacao (a mesma do `.req`). O emissor
confere a assinatura antes de registrar no ledger:

```bash
python scripts/issuer.py import-activation --receipt activation.json
python scripts/issuer.py activations
```

`activations` mostra cada licenca, os dispositivos que a ativaram e se
houve revogacao. Se a mesma licenca aparecer em mais de um dispositivo, o
proprietario deve solicitar a desativacao/transferencia do anterior (ver
limitacoes offline abaixo).

**Limites reais (offline):** uma instalacao desconectada nao pode ser
desligada remotamente. A transferencia emite uma nova `.lic` vinculada ao
novo dispositivo e registra o evento; a antiga continua funcionando se
copiada integralmente (licenca + identidade). Isso e uma limitacao do
modelo offline, mitigada por termos comerciais e auditoria do ledger.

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
