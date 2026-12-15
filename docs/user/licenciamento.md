# Licenciamento comercial (offline-first)

Implementação: `app/infrastructure/licensing.py` +
`app/infrastructure/secure_storage.py`. Especificação completa em
`docs/licensing/` (formato, ativação, emissor, chaves, transferência).

## Como ativar

1. No aplicativo, abra a tela **Licenciamento**: a instalação gera sua
   identidade criptográfica (chave privada no armazenamento seguro do
   sistema — Keychain/Keyring/Secret Service).
2. **Exportar solicitação (.req)**: envia o arquivo ao emissor (suporte).
   Somente a chave **pública** vai no arquivo.
3. Receba o arquivo `.lic` e use **Importar licença** na mesma tela.
   A assinatura Ed25519, o produto e a instalação são verificados
   localmente, sem internet.

## Estados possíveis

`VALIDA` · `MANUTENCAO_VENCIDA` (uso continua válido; só atualizações/
suporte param) · `EXPIRADA` (somente licenças temporárias) · `INVALIDA` ·
`REVOGADA` · `PRODUTO_INCOMPATIVEL` · `INSTALACAO_INCOMPATIVEL` ·
`SEM LICENCA`.

## Garantias

- **Sem licença ou com falha, nada é bloqueado**: banco, backup,
  exportação e restauração continuam livres.
- Licença perpétua não expira o uso; manutenção é separada do uso.
- Troca de equipamento: nova solicitação + reemissão (transferência
  administrativa) — ver `docs/licensing/TRANSFER_AND_RECOVERY.md`.
- Sua chave privada nunca sai do dispositivo.

## Chaves

Desenvolvedor (existente, preservada), produção (futura, fora do repo) e
instalação (por aparelho) são identidades separadas — ver
`docs/licensing/KEY_MANAGEMENT.md`. A chave de produção ainda **não** foi
gerada; licenças comerciais definitivas dependem dessa etapa do
proprietário.
