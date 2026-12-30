# ATIVAÇÃO E POLÍTICA DE DISPOSITIVOS — KORVETLIA SUITE

**Estado do documento:** MINUTA PARA REVISÃO JURÍDICA · PENDENTE DE DADOS CADASTRAIS (limites comerciais) · **Versão:** 0.1 (Prompt Zero) · **Data:** 29/12/2026  
**Produto:** KORVETLIA SUITE · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Modelo

1.1. **Regra fundamental (30/12/2026): uma compra = uma licença = um único serial do titular = utilização em todos os dispositivos do titular, sem limite quantitativo, em Windows, Linux, macOS, Android e iOS/iPadOS.** Não há licenças, pagamentos ou seriais separados por sistema operacional, arquitetura ou dispositivo. A licença é individual do titular e não pode ser compartilhada, revendida ou sublicenciada a terceiros.

1.2. A licença é do produto **KORVETLIA SUITE** (`product_id: korvetlia-suite`), compartilhada entre suas Interfaces (planilhas XLSX/ODS, CLI, aplicativo Dashboard desktop/mobile e aplicativos mobile Android/iOS) e entre todos os dispositivos do titular, sem limite quantitativo. Usar outra interface, sistema operacional, arquitetura ou dispositivo do titular **não** gera nova compra, novo pagamento nem novo serial; todas as versões e atualizações do mesmo produto são cobertas pela mesma licença.

1.3. A licença é individual do titular. Compartilhamento, revenda, sublicenciamento ou uso por terceiros/outra pessoa jurídica não são permitidos; o titular pode usar o mesmo serial em todos os seus dispositivos, sem limite quantitativo.

1.4. Licença **vitalícia, sem prazo de expiração**, concedida mediante **pagamento único** pelo licenciamento contratado, sem mensalidade, anuidade, renovação obrigatória ou cobrança recorrente. Não há modalidade temporária comercializada. O campo técnico `expires_at` permanece suportado pelo protocolo UOL por compatibilidade/legado e testes, mas não é utilizado para limitar prazo em novas licenças comerciais.

## 2. Identificação do Dispositivo e privacidade

2.1. Desktop: o Computer ID local é um hash SHA-256 versionado (`uol-hw-v1`), sem IP ou MAC como âncora principal. Ele é usado apenas para identificação local/suporte e **não vincula obrigatoriamente o serial a um dispositivo**.

2.2. Mobile (Android/iOS): o identificador local é **app-scoped** (valor aleatório gerado e persistido no sandbox do aplicativo), **sem** IMEI, IMSI, número de série, Android ID, IDFA/IDFV ou outro identificador privado do aparelho. Ele também é apenas informativo/suporte.

2.3. Novas licenças usam `device_fingerprint = "*"` e `fingerprint_algorithm = "uol-any-device-v1"` (escopo do titular em todos os dispositivos). Licenças legadas `uol-hw-v1` continuam válidas sem bloquear a ativação em outros dispositivos do titular. O fingerprint e dados associados são tratados conforme `../privacidade/AVISO-DE-PRIVACIDADE-LICENCIAMENTO.md`.

## 3. Fluxo de ativação offline

1. O titular recebe o serial textual KVS1 único emitido pelo License Manager privado (fluxo atual: Dashboard → `ATIVAR LICENÇA`; formatos `.uolreq`/`.uollic`/`uol-agent` permanecem apenas como legado administrativo).
2. A emissão registra titular, produto `korvetlia-suite`, modalidade vitalícia, componentes e auditoria, com assinatura Ed25519 e escopo `*`/`uol-any-device-v1`.
3. Em cada dispositivo do titular, o Dashboard valida offline assinatura Ed25519, `key_id`, hash canônico, produto, titular, modalidade vitalícia, ausência de expiração, status e escopo; o Computer ID local não bloqueia a ativação.
4. A ativação é registrada localmente no dispositivo (`activation.json`/estado local) e o mesmo serial pode ser reativado nos demais dispositivos do titular, sem limite quantitativo e sem novo pagamento.
5. Registro local do estado (`.uolstate`/`activation.json`).

## 4. Uso em vários dispositivos, reinstalação e troca de equipamento

4.1. O mesmo serial único do titular pode ser ativado em todos os dispositivos do titular, em qualquer plataforma suportada (Windows, Linux, macOS, Android e iOS/iPadOS), sem limite quantitativo, inclusive após reinstalação ou limpeza de dados. Não é necessária nova compra, novo serial ou autorização por dispositivo.

4.2. Reemissões/substituições administrativas no License Manager permanecem disponíveis apenas para correção/legado e não são exigidas para trocar de dispositivo. A licença é individual do titular e não pode ser compartilhada, revendida ou sublicenciada a terceiros.

## 5. Estados da licença

`PENDING`, `ACTIVE`, `SUSPENDED`, `REVOKED`, `REPLACED`, `CANCELLED` (e `EXPIRED` apenas para compatibilidade/legado). Apenas `ACTIVE` autoriza uso. Nas licenças comerciais vitalícias não há data de expiração.

## 6. Limitações offline (informadas ao LICENCIADO)

- Suspensão/revogação não se propaga automaticamente a instalação sem conexão; vale quando nova licença/lista assinada é importada ou o arquivo é reemitido.
- Não há check-in/renovação online: as licenças comerciais são vitalícias e não expiram. O estado técnico `EXPIRED` e o campo `expires_at` permanecem apenas para compatibilidade/legado e testes de protocolo.
- O mecanismo é dissuasório e não é DRM robusto; a proteção de planilha não é criptografia.
- Em ambientes sem UOL Agent (visualizadores, mobile em modo compatibilidade), o painel LICENÇA é informativo e não há verificação criptográfica.
- A importação de chave pública de produção no Agent segue procedimento da Korvetlia; chaves privadas nunca saem do License Manager.

## 7. Suporte à ativação

Dúvidas e problemas: jonathandebritolabs@gmail.com, anexando (sem dados sensíveis) o resultado de `uol-agent status --product korvetlia-suite --json`. Nunca envie chaves privadas, `.uolbackup` ou bancos administrativos.

*Minuta para revisão jurídica. Regra vigente: uma compra = uma licença = um único serial do titular para todos os dispositivos do titular, sem limite quantitativo, com licença individual e não sublicenciável.*
