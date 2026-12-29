# ATIVAÇÃO POR SERIAL — KORVETLIA SUITE

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

> **Fluxo oficial do cliente (Prompt Mestre):** a ativação acontece **exclusivamente no Dashboard**, digitando um **serial textual** recebido do suporte. O cliente **não importa** `.uolreq`/`.uollic`, não seleciona arquivo de licença, não manipula chaves públicas, não executa comandos e não acessa o License Manager administrativo. Os formatos internos `.uolreq`/`.uollic` e o `uol-agent` permanecem apenas para administração, backup e compatibilidade técnica/legado.

## 1. Primeira execução do Dashboard

1. Abra o Korvetlia Suite Dashboard.
2. A tela **Ativar Korvetlia Suite** apresenta a identidade, instruções, contato oficial e o **Computer ID** (fingerprint `uol-hw-v1`, SHA-256 versionado, sem IP/MAC).
3. Clique em **COPIAR CÓDIGO DO DISPOSITIVO**. Esse código **não é uma licença**: identifica o computador para o suporte preparar uma ativação vinculada a ele.
4. Envie o código ao contato oficial (`jonathandebritolabs@gmail.com`) com os dados da contratação.

## 2. Emissão administrativa (lado Korvetlia)

No License Manager privado (`korvetlia-suite-license-manager`, não distribuído ao cliente), o administrador registra cliente, licença comercial, produto `korvetlia-suite`, Computer ID, dispositivo, modalidade vitalícia, componentes e condições contratadas. O License Manager emite o serial textual `KVS1.<payload>.<assinatura>` com Ed25519 e registra evento próprio de auditoria (`license.serial_issued`), sem gravar o serial completo.

## 3. Ativação no Dashboard

1. O cliente recebe o serial exclusivo.
2. Cola o serial no campo indicado e seleciona **ATIVAR LICENÇA**.
3. O Dashboard valida localmente, offline: formato KVS1, payload canônico (`uol-canon-v1`), assinatura Ed25519 com o keyring público, `key_id` conhecido/não revogado, `product_id = korvetlia-suite`, `device_fingerprint` igual ao Computer ID local, `license_type = PERPETUAL`, `status = ACTIVE`, `expires_at` nulo e componentes autorizados.
4. Se aprovado, grava a ativação em `<data-dir>/license/activation.json` (diretório `0700`, arquivo `0600` no Unix), libera o Dashboard e exibe **Minha Licença**.
5. Não é necessária internet permanente; a verificação é refeita localmente a cada consulta.

## 4. Minha Licença

A tela `/licenca` mostra: Produto, Status, Titular, Número de licença, Modalidade **Vitalícia**, Expiração **Sem expiração**, Pagamento **Único**, Atualizações **vitalícias e gratuitas do mesmo produto**, Componentes autorizados, Computador autorizado, Data de ativação, Versão instalada, Versão disponível (honesta: verificação de rede pendente nesta build), `key_id` e ID de ativação. Não há aviso de renovação.

## 5. Planilha completa

A planilha ODS/XLSX é **incluída gratuitamente na mesma licença**, é exportada pelo Dashboard (`EXPORTAR PLANILHA COMPLETA KORVETLIA SUITE`) e **não exige segunda ativação nem serial próprio**. Ela funciona offline e de forma independente do Dashboard. O painel `LICENCA` da planilha é apenas informativo.

## 6. Recuperação e troca de computador

- Cada dispositivo tem seu Computer ID estável; troca de computador/reinstalação exige recuperação ou substituição autorizada pelo suporte no License Manager (não é automática e não gera nova compra).
- **Limitação offline:** suspensão/revogação administrativa posterior não chega automaticamente a um computador sem internet; passa a valer em nova ativação/atualização autorizada.

## 7. Compatibilidade legada (informativo interno)

Instalações antigas que usam `uol-agent` com `.uollic` continuam reconhecidas pelo Dashboard quando o agente reporta `ACTIVE`; a tela Minha Licença indica o modo legado. Esse não é o fluxo orientado ao cliente. Documentação técnica do License Manager e do protocolo UOL Interno: `UOL-PROTOCOLO.md` e repositório privado.
