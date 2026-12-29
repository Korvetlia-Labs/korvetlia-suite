# PROCEDIMENTO DE RESPOSTA A INCIDENTES DE SEGURANÇA DA INFORMAÇÃO

**Estado do documento:** MINUTA PARA REVISÃO JURÍDICA · **Versão:** 0.1 (Prompt Zero) · **Data:** 29/12/2026  
**Produto:** KORVETLIA SUITE · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

> Para incidentes com dados pessoais, combinar este procedimento com `../privacidade/PROCEDIMENTO-DE-INCIDENTES.md` (notificações à ANPD/titulares).

## 1. Classificação

| Tipo | Exemplos | Ação imediata |
|---|---|---|
| Crítico | Vazamento de chave privada UOL/atualizador; acesso ao License Manager; repositório público com segredo/dados pessoais; release adulterada | Conter em horas; revogar chaves/artefatos; avaliar notificações; comunicar GitHub/plataformas |
| Alto | Comprometimento de e-mail/CI; malware em estação administrativa; backup `.uolbackup` exposto | Conter; analisar escopo; forçar rotação de credenciais |
| Médio | Dependência vulnerável explorável; falha de validação corrigível sem indício de exploração; exposição limitada | Corrigir em prazo definido; avaliar necessidade de nova versão |
| Baixo | Erro de configuração sem exposição; dúvida de segurança | Corrigir e registrar |

## 2. Fases

1. **Preparação:** manter contatos (`[PREENCHER — RESPONSÁVEL DE SEGURANÇA]`, e-mail oficial), inventário de ativos e backups; treinar.
2. **Identificação:** relatos via jonathandebritolabs@gmail.com (assunto “SEGURANÇA”); registrar data/hora, origem, sistemas afetados, evidências. Não apagar evidências; isolar cópias.
3. **Contenção:** revogar tokens/sessões; trocar senhas; rotacionar chaves; desativar integrações/CI; restringir acessos; bloquear artefato/release se necessário; preservar logs.
4. **Erradicação e recuperação:** aplicar correção; remover acesso indevido; restaurar de backup íntegro; validar integridade; monitorar.
5. **Comunicação:** partes internas, LICENCIADOS afetados, GitHub/plataformas, autoridades/ANPD e titulares quando aplicável (ver procedimento de privacidade). Avisos devem ser factuais, sem especulação.
6. **Registro e pós-incidente:** ficha do incidente, causa raiz, lições aprendidas, ações corretivas com prazos e responsáveis; revisão de políticas.

## 3. Procedimentos específicos

### 3.1. Segredo/credencial exposta
- Revogar/rotacionar imediatamente (GitHub token, senha de e-mail, chave privada, keystore, certificado).
- Avaliar uso indevido em logs/plataformas; se chave UOL comprometida, revogá-la e reemitir licenças afetadas conforme política de chaves.
- Se em repositório público: remover o conteúdo; reescrita de histórico só com autorização expressa e backup prévio; considerar que forks/caches podem reter cópia.
- Emitir nova versão/artefato se chave de release foi exposta.

### 3.2. Release adulterada/manifesto inválido
- Retirar a release/artefato; preservar evidências; publicar aviso; analisar assinatura/hash; emitir correção com nova assinatura; nunca orientar instalação sem verificação.

### 3.3. Incidente no dispositivo do cliente
- O cliente isola o dispositivo, preserva arquivos/backups, restaura cópia íntegra; a Korvetlia orienta e avalia se há dados seus envolvidos (em regra, os dados de negócio são locais e não estão sob controle da Korvetlia).

### 3.4. Vulnerabilidade reportada
- Confirmar recebimento; avaliar reprodução; agradecer e combinar divulgação responsável; não há recompensa financeira prometida; corrigir e registrar.

## 4. Prazos internos (metas, não legais)

- Triagem inicial crítica: até 4 horas; alta: até 1 dia útil; média/baixa: até 3 dias úteis.
- Comunicação à ANPD/titulares: conforme prazos legais aplicáveis (ver procedimento de privacidade; confirmar norma vigente da ANPD).

## 5. Ficha de incidente (modelo)

ID: `[ ]` · Data/hora: `[ ]` · Relator: `[ ]` · Tipo/severidade: `[ ]` · Sistemas/dados afetados: `[ ]` · Evidências: `[ ]` · Contenção: `[ ]` · Notificações (ANPD/titulares/LICENCIADOS): `[ ]` · Correção: `[ ]` · Encerramento: `[ ]` · Lições aprendidas: `[ ]`.

*Minuta para revisão jurídica/técnica.*
