# AVISO DE PRIVACIDADE — LICENCIAMENTO UOL E ATIVAÇÃO

**Estado do documento:** MINUTA PARA REVISÃO JURÍDICA · **Versão:** 0.1 (Prompt Zero) · **Data:** 29/12/2026  
**Produto:** KORVETLIA SUITE (`product_id: korvetlia-suite`) · **Contato:** jonathandebritolabs@gmail.com

## 1. O que é coletado no processo de licença

| Dado | Origem | Obrigatório? |
|---|---|---|
| Nome do titular e e-mail | Informados pelo usuário/agente (`request`) | Sim (para emissão/contato) |
| Produto e versão | UOL Agent | Sim |
| Fingerprint do dispositivo (hash SHA-256 versionado) | UOL Agent/sistema | Sim (vinculação da licença) |
| Plataforma/SO e identificador app-scoped (mobile) | UOL Agent/app | Sim para validação técnica |
| Nonce e identificadores de solicitação/licença/ativação | UOL Agent/License Manager | Sim |
| Datas e eventos de status (ativação, substituição, revogação) | License Manager | Sim |
| Dados de contrato/faturamento | Proposta/pedido | Conforme contratação |

**Não coletamos** para licenciamento: IMEI/IMSI/número de série no mobile, IP/MAC como âncora de fingerprint, localização, contatos, conteúdo de arquivos, telemetria de uso.

## 2. Finalidades e bases legais

- Emitir, ativar, validar e administrar a licença e o histórico de ativações; prevenir fraude e uso indevido — **execução de contrato** (art. 7º, V, LGPD) e **legítimo interesse** em segurança (art. 7º, IX).
- Suporte e reativação do mesmo serial em dispositivos do titular — execução de contrato/procedimentos preliminares.
- Obrigações legais/fiscais — cumprimento de obrigação legal (art. 7º, II).

## 3. Compartilhamento e armazenamento

- A licença `.uollic` é enviada ao titular e importada pelo UOL Agent no dispositivo; o estado `.uolstate` fica local.
- O License Manager armazena os dados em banco SQLite em ambiente administrativo da Korvetlia (repositório privado); chaves privadas ficam cifradas em repouso.
- Backups administrativos (`.uolbackup`) são criptografados (Argon2id + ChaCha20-Poly1305).
- Não há compartilhamento com terceiros para publicidade; provedores de e-mail/hospedagem e autoridades podem ser envolvidos conforme `POLITICA-DE-PRIVACIDADE.md`.

## 4. Retenção e direitos

Retenção conforme `POLITICA-DE-RETENCAO.md` (prazos pendentes de definição). O titular pode exercer os direitos da LGPD pelo canal **jonathandebritolabs@gmail.com** (assunto “Privacidade — titular de dados”). A eliminação de dados contratuais/legais pode ser limitada por obrigação legal ou exercício regular de direitos.

## 5. Segurança

Medidas: Ed25519 para licenças, SHA-256 para integridade/fingerprint, criptografia de chaves privadas, acesso restrito, backups protegidos, sem telemetria. Em caso de incidente com risco relevante, aplica-se o `PROCEDIMENTO-DE-INCIDENTES.md`.

## 6. Limites do mecanismo offline

O UOL é mecanismo de licenciamento offline com finalidade contratual/segurança; não é sistema de vigilância nem rastreamento. A ausência de conexão impede atualização automática de status (suspensão/revogação não se propaga sozinha).

**Encarregado (DPO):** `[PREENCHER — NOME/CONTATO]` (provisoriamente, jonathandebritolabs@gmail.com).

*Minuta para revisão jurídica profissional.*
