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

## Modelo comercial definitivo: licença única vitalícia

- **Pagamento único, uso vitalício**: a licença adquirida não expira, não
  tem mensalidade, anuidade ou renovação periódica.
- **Sem internet após a ativação**: a validação é local (Ed25519).
- A ativação grava um recibo local (`activation.json`, assinado pela
  instalação). O suporte pode pedi-lo para registrar a ativação no
  histórico do emissor.
- **Sem licença válida, as funcionalidades protegidas ficam bloqueadas**
  no núcleo do aplicativo. Permanecem livres apenas: tela de ativação,
  estado da licença, diagnóstico, recuperação e exportação de suporte.
- Baixar o programa **não** concede licença de uso.
- Manutenção (quando contratada) é separada e **não bloqueia o uso**:
  licença vitalícia com manutenção vencida continua funcionando.
- Troca de equipamento/reinstalação: nova solicitação + reemissão
  (transferência administrativa) — ver `docs/licensing/TRANSFER_AND_RECOVERY.md`.
- Sua chave privada nunca sai do dispositivo.

> A política de transferência entre computadores diferentes ainda depende
> de aprovação do proprietário; o mecanismo técnico de reemissão já existe.

Limitação honesta: em um aplicativo executado no computador do usuário,
com código-fonte visível, é impossível impedir totalmente a modificação do
próprio binário. O bloqueio cobre o uso normal, rotas internas e chamadas
diretas ao serviço/banco; proteção contra um usuário que altere o código é
responsabilidade dos termos comerciais.

## Chaves

Desenvolvedor (existente, preservada), produção (futura, fora do repo) e
instalação (por aparelho) são identidades separadas — ver
`docs/licensing/KEY_MANAGEMENT.md`. A chave de produção ainda **não** foi
gerada; licenças comerciais definitivas dependem dessa etapa do
proprietário.
