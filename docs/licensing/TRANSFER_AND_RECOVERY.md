# Transferência, Reemissão e Recuperação

## Princípios

- Sem fingerprint de hardware (MAC/CPU/disco): o vínculo é a **chave
  pública da instalação**. Transferir = a nova instalação gera sua
  identidade, exporta `.req`, e o emissor reemite para ela.
- Proteção contra clonagem em ambiente offline é inerentemente limitada:
  quem copia a licença **e** a identidade da instalação consegue rodar
  a cópia. Não declaramos proteção absoluta.

## Transferência (troca de equipamento)

```bash
# cliente (novo aparelho): tela Licenciamento → Exportar solicitação (.req)
# emissor:
python scripts/issuer.py transfer --license cliente.lic --to-req novo.req \
  --reason "troca de equipamento" --key-file <emissora> --key-id <id> \
  --out cliente-novo.lic
# cliente: importar a nova .lic (a antiga deixa de corresponder à instalação)
```

A nova licença carrega `transfer_from=<license_id anterior>`; o ledger
registra o evento com o motivo informado.

## Reemissão (mesma instalação, novo arquivo)

Mesma instalação, arquivo perdido/corrompido: reemitir com
`issuer.py issue --from-req <mesma .req original>` (a `.req` guarda a
pública; o cliente a regenera idêntica se mantiver a identidade).

## Recuperação da identidade

Se o armazenamento seguro for perdido (reinstalação), uma **nova**
identidade é gerada → tratar como transferência para nova instalação.
Se o usuário tiver backup do segredo (exportação manual pelo SO), pode
restaurá-lo no mesmo account e a identidade se recupera (mesmo
`device_id`) — procedimento operacional do suporte, nunca automático.

## Desativação da instalação anterior

Administrativa: a licença antiga simplesmente não verifica mais na
**nova** instalação (chave pública diferente). Não há revogação online
em modo offline; `revoked=true` só é conhecido por licenças reemitidas.
