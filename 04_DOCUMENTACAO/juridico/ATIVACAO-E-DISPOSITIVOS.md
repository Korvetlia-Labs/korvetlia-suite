# ATIVAÇÃO E POLÍTICA DE DISPOSITIVOS — KORVETLIA SUITE

**Estado do documento:** MINUTA PARA REVISÃO JURÍDICA · PENDENTE DE DADOS CADASTRAIS (limites comerciais) · **Versão:** 0.1 (Prompt Zero) · **Data:** 29/12/2026  
**Produto:** KORVETLIA SUITE · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Modelo

1.1. **Uma licença = um produto = um Dispositivo = uma ativação**, salvo modalidade diversa expressa na Proposta Comercial.

1.2. A licença é do produto **KORVETLIA SUITE** (`product_id: korvetlia-suite`), compartilhada entre suas Interfaces (planilhas XLSX/ODS, CLI, aplicativo Dashboard desktop/mobile) no Dispositivo licenciado. Trocar de Interface no mesmo Dispositivo **não** gera nova compra nem nova licença; os aplicativos compartilham o mesmo UOL (Core/Agent/Protocol/Security/Hardware), a mesma identidade de fabricante, o mesmo histórico e a mesma política de Dispositivos.

1.3. Dispositivos adicionais, multiusuário ou uso em outra pessoa jurídica exigem licença/condição própria na Proposta Comercial.

1.4. Licença **vitalícia, sem prazo de expiração**, concedida mediante **pagamento único** pelo licenciamento contratado, sem mensalidade, anuidade, renovação obrigatória ou cobrança recorrente. Não há modalidade temporária comercializada. O campo técnico `expires_at` permanece suportado pelo protocolo UOL por compatibilidade/legado e testes, mas não é utilizado para limitar prazo em novas licenças comerciais.

## 2. Identificação do Dispositivo e privacidade

2.1. Desktop: o UOL Agent calcula fingerprint hash SHA-256 versionado (`uol-hw-v1`) sem usar IP ou MAC como âncora principal.

2.2. Mobile (Android/iOS): será usado identificador **app-scoped** (gerado e armazenado pelo aplicativo), **sem** IMEI, IMSI, número de série ou outro identificador privado do aparelho. A política de Dispositivos é preservada: uma licença por Dispositivo/ativação, com o mesmo `product_id` e protocolo versionado retrocompatível.

2.3. O fingerprint e dados associados são tratados conforme `../privacidade/AVISO-DE-PRIVACIDADE-LICENCIAMENTO.md`.

## 3. Fluxo de ativação offline

1. Geração de solicitação `.uolreq` pelo UOL Agent.
2. Envio ao suporte/importação no License Manager.
3. Análise e emissão da licença `.uollic` assinada (Ed25519), vinculada ao produto, ao Dispositivo e ao titular.
4. Ativação local pelo UOL Agent, com verificação de assinatura, hash, produto, fingerprint e validade.
5. Registro do estado local (`.uolstate`).

## 4. Substituição de Dispositivo

4.1. Não há transferência automática. O pedido deve ser feito ao suporte com identificação da licença e justificativa; a Korvetlia analisa, registra o histórico e, se aprovado, emite nova licença/ativação, marcando a anterior como substituída/revogada.

4.2. A política comercial de cobrança ou gratuidade para substituição (por exemplo, em caso de defeito/perda) é `[PREENCHER — DEFINIR EM PROPOSTA/CONTRATO]`. Não há promessa de substituição ilimitada/gratuita.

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

*Minuta para revisão jurídica. Limites de dispositivos/usuários por modalidade comercial permanecem pendentes de definição.*
