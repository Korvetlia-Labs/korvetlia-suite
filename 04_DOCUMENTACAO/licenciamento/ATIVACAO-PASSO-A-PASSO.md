# ATIVAÇÃO POR SERIAL — KORVETLIA SUITE

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

> **Fluxo oficial do cliente (Prompt Mestre):** a ativação acontece **exclusivamente no Dashboard**, digitando um **serial textual** recebido do suporte. O cliente **não importa** `.uolreq`/`.uollic`, não seleciona arquivo de licença, não manipula chaves públicas, não executa comandos e não acessa o License Manager administrativo. Os formatos internos `.uolreq`/`.uollic` e o `uol-agent` permanecem apenas para administração, backup e compatibilidade técnica/legado.

## 1. Primeira execução do Dashboard

1. Abra o Korvetlia Suite Dashboard.
2. A tela **Ativar Korvetlia Suite** apresenta a identidade, instruções, contato oficial e o **Computer ID** local (fingerprint `uol-hw-v1`, SHA-256 versionado, sem IP/MAC).
3. O Computer ID é **opcional**, apenas para suporte/diagnóstico: a licença é única do titular e **não é vinculada obrigatoriamente** a esse código.
4. Com o serial único recebido na contratação, vá diretamente à etapa de ativação; o mesmo serial vale para todos os dispositivos do titular (Windows, Linux, macOS, Android e iOS/iPadOS), sem limite quantitativo.

## 2. Emissão administrativa (lado Korvetlia)

No License Manager privado (`korvetlia-suite-license-manager`, não distribuído ao cliente), o administrador registra titular/cliente, licença comercial, produto `korvetlia-suite`, modalidade vitalícia, componentes e condições contratadas. O License Manager emite **um único serial do titular** `KVS1.<payload>.<assinatura>` com Ed25519, escopo `device_fingerprint="*"` e `fingerprint_algorithm="uol-any-device-v1"`, e registra evento próprio de auditoria (`license.serial_issued`), sem gravar o serial completo. O campo de fingerprint da solicitação, quando existir, é apenas histórico/auditoria.

## 3. Ativação no Dashboard

1. O titular recebe o serial único.
2. Cola o serial no campo indicado e seleciona **ATIVAR LICENÇA**.
3. O Dashboard valida localmente, offline: formato KVS1, payload canônico (`uol-canon-v1`), assinatura Ed25519 com o keyring público, `key_id` conhecido/não revogado, `product_id = korvetlia-suite`, titular, escopo (`*`/`uol-any-device-v1` ou legado `uol-hw-v1` sem bloquear outro dispositivo), `license_type = PERPETUAL`, `status = ACTIVE`, `expires_at` nulo e componentes autorizados. O Computer ID local não impede a ativação em nenhum dispositivo do titular.
4. Se aprovado, grava a ativação em `<data-dir>/license/activation.json` (diretório `0700`, arquivo `0600` no Unix), libera o Dashboard e exibe **Minha Licença**.
5. Não é necessária internet permanente; a verificação é refeita localmente a cada consulta.

## 4. Minha Licença

A tela `/licenca` mostra: Produto, Status, Titular, Número de licença, Modalidade **Vitalícia**, Expiração **Sem expiração**, Pagamento **Único**, Atualizações **vitalícias e gratuitas do mesmo produto**, Componentes autorizados, Escopo **todos os dispositivos do titular (sem limite quantitativo)**, identificação local informativa, Data de ativação, Versão instalada, Versão disponível, `key_id` e ID de ativação. Não há aviso de renovação.

## 5. Planilha completa

A planilha ODS/XLSX é **incluída gratuitamente na mesma licença**, é exportada pelo Dashboard (`EXPORTAR PLANILHA COMPLETA KORVETLIA SUITE`) e **não exige segunda ativação nem serial próprio**. Ela funciona offline e de forma independente do Dashboard. O painel `LICENCA` da planilha é apenas informativo.

## 6. Vários dispositivos, reinstalação e limites offline

- **Uma compra = uma licença = um único serial do titular**, utilizável em todos os dispositivos do titular, sem limite quantitativo, em Windows, Linux, macOS, Android e iOS/iPadOS. Não há licença, pagamento ou serial separado por sistema operacional, arquitetura ou dispositivo.
- Reinstalação, limpeza de dados, troca de computador ou novo dispositivo do titular exigem apenas reativar o mesmo serial no Dashboard, offline e sem novo pagamento.
- A licença é individual do titular e não pode ser compartilhada, revendida ou sublicenciada a terceiros.
- **Limitação offline:** suspensão/revogação administrativa posterior não chega automaticamente a um computador sem internet; passa a valer em nova ativação/atualização autorizada.

## 7. Compatibilidade legada (informativo interno)

Instalações antigas que usam `uol-agent` com `.uollic` continuam reconhecidas pelo Dashboard quando o agente reporta `ACTIVE`; a tela Minha Licença indica o modo legado. Esse não é o fluxo orientado ao cliente. Documentação técnica do License Manager e do protocolo UOL Interno: `UOL-PROTOCOLO.md` e repositório privado.
