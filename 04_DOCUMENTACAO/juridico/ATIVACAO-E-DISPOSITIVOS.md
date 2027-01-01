# ATIVAÇÃO E POLÍTICA DE DISPOSITIVOS — KORVETLIA SUITE

**Estado:** MINUTA PARA REVISÃO JURÍDICA · **Versão:** 0.5.0 (2027-01-01)  
**Produto:** KORVETLIA SUITE · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Modelo

1.1. **Uma licença do titular** cobre o produto `korvetlia-suite` nas interfaces oficiais (planilhas XLSX/ODS, Dashboard desktop/mobile e aplicativos mobile). A licença tem **limite finito e configurável de instalações autorizadas simultaneamente** (padrão 1; 1 a 100), definido na contratação e registrado no License Manager.

1.2. Cada instalação autorizada recebe uma **autorização individual KVA assinada com Ed25519** (fluxo KVS2 → KVR → KVA), vinculada à instalação e ao hardware. Não há cobrança por sistema operacional, arquitetura ou plataforma.

1.3. A licença é individual do titular. Compartilhamento, revenda, sublicenciamento ou uso por terceiros não são permitidos. Compartilhar o serial KVS2 não concede autorização: a emissão de KVA respeita o limite contratado.

1.4. Licença **vitalícia, sem prazo de expiração**, mediante **pagamento único**, com atualizações gratuitas do mesmo produto efetivamente disponibilizadas. Modalidade temporária permanece apenas para compatibilidade técnica/testes.

## 2. Identificação e privacidade

2.1. Desktop: Computer ID/fingerprint `uol-hw-v1` (SHA-256 versionado, sem IP/MAC) e chave Ed25519 da instalação. Mobile: identificador aleatório persistido no sandbox do app, sem IMEI/MAC/Android ID/IDFA/IDFV. A KVA usa hashes dos componentes de hardware (sem dados brutos) e a chave pública da instalação.

2.2. A ativação local guarda a KVA, hashes e vínculo local; **não guarda o serial comercial KVS2** nem chave privada administrativa. Dados tratados conforme `../privacidade/AVISO-DE-PRIVACIDADE-LICENCIAMENTO.md`.

## 3. Fluxo offline

1. O administrador emite o serial comercial **KVS2** no License Manager.
2. O Dashboard valida o KVS2 e gera uma **solicitação KVR** exclusiva da instalação.
3. O administrador importa o KVR, verifica licença ativa e cota, e emite a **KVA** individual assinada com Ed25519.
4. O Dashboard valida a KVA offline (assinatura, hash, produto, licença, instalação, hardware com tolerância controlada, expiração, integridade e revogação) e grava a ativação.

## 4. Vários dispositivos, reinstalação e transferência

4.1. Novas instalações exigem nova KVR e nova KVA enquanto houver cota disponível. Reutilizar uma KVA em outra instalação/reinstalação não ativa a licença.

4.2. Transferência, perda ou troca de equipamento: o administrador revoga a KVA antiga (liberando a cota), emite nova KVA para o novo KVR e pode exportar a lista **KRL** para revogação offline no dispositivo antigo. A revogação offline não é instantânea.

4.3. Reemissões administrativas de licença permanecem disponíveis para correção/legado.

## 5. Estados

`PENDING`, `ACTIVE`, `SUSPENDED`, `REVOKED`, `REPLACED`, `CANCELLED` (e `EXPIRED` para compatibilidade). Apenas autorização `ACTIVE` válida autoriza uso. Suspender/revogar/cancelar a licença revoga autorizações ativas e as inclui na KRL.

## 6. Limitações offline (informadas ao licenciado)

- Revogação/suspensão não se propaga automaticamente sem internet; passa a valer após importar KRL assinada mais recente.
- A criptografia impede forjar autorizações KVS2/KVA/KRL e alterar cota; não é proteção inviolável contra administrador local nem contra clonagem integral do disco (incluindo identidade local).
- Em planilhas abertas fora do Dashboard, o painel `LICENCA` é informativo; a verificação criptográfica ocorre no Dashboard.

## 7. Suporte

Contato oficial: jonathandebritolabs@gmail.com. Nunca envie chaves privadas, `.uolbackup` ou bancos administrativos.
