# POLÍTICA DE CHAVES, CERTIFICADOS E SEGREDOS — KORVETLIA SUITE

**Estado do documento:** MINUTA PARA REVISÃO JURÍDICA · **Versão:** 0.1 (Prompt Zero) · **Data:** 29/12/2026  
**Produto:** KORVETLIA SUITE · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Princípios

1. **Separação de finalidades:** chaves de licenciamento UOL (Ed25519), chaves de atualizador (Ed25519 próprio, distinta das chaves UOL e das chaves de assinatura de código Tauri) e certificados de assinatura de código/lojas (Apple/Google/Windows) são distintos, com donos e procedimentos próprios.
2. **Chave privada nunca sai do ambiente seguro:** não é versionada, não vai para o website, pacote cliente, binário cliente, documentação pública, e-mail ou captura de tela.
3. **Cliente só verifica:** UOL Agent, workbook/adaptadores e Dashboard contêm apenas chaves públicas/keyrings confiáveis.
4. **Menor privilégio e rastreabilidade:** geração/uso registrados; rotação e revogação documentadas.

## 2. Inventário de chaves e segredos

| Material | Onde fica | Quem acessa | Observações |
|---|---|---|---|
| Chave privada de licenciamento UOL (Ed25519) | Ambiente administrativo do License Manager (repositório privado), cifrada em repouso (ChaCha20-Poly1305 + Argon2id) | Administrador autorizado | Nunca no produto/Agent/adaptadores; produção ainda não gerada/embutida nesta versão |
| Chave pública UOL / keyring | `01_PRODUCAO/UOL_LICENSING/keys/` (documentação), keyring/`UOL_TRUSTED_KEYS` no build do Agent | Público (verificação) | `key_id = "key_" + 16 primeiros hex de SHA-256(pubkey)`; chaves `RETIRED` aceitas para licenças antigas; `REVOKED` rejeitadas |
| Chave privada do atualizador | Cofre/ambiente seguro de release (fora do Git) | Responsável de release | Ed25519 separada das chaves UOL e Tauri; pública embutida no app |
| Chaves públicas do atualizador | Manifestos assinados + app | Público | Por canal/plataforma; rotação documentada |
| Certificado/assinatura Windows (Authenticode) | Cofre/secret do CI (quando contratado) | CI/release | `WINDOWS_PFX_BASE64` etc. nunca em logs |
| Certificado Apple (Developer ID/App Store/iOS) | Cofre/App Store Connect/CI protegido | Responsável Apple | Requer conta Apple Developer; pendente |
| Keystore Android | Cofre/secret do CI | Responsável Android | Upload key para Play; APK/AAB via PackageInstaller não exige, mas releases oficiais devem ser assinadas |
| Tokens GitHub/CI | Secrets do GitHub, escopo mínimo | Mantenedor | Não expor em logs/PRs |
| Senhas de e-mail/contas | Gerenciador de senhas + 2FA | Titular | Não reutilizar; revisar acessos |
| Chaves de backup `.uolbackup` | Cofre/ambiente administrativo | Administrador | Senha forte; sem ela o backup é irrecuperável por design |

> Nenhuma chave de produção é embarcada nesta versão; testes usam chaves efêmeras de desenvolvimento/teste, fora de produção.

## 3. Procedimento de geração e guarda (UOL)

1. Gerar par Ed25519 em ambiente administrativo confiável (idealmente offline), registrando `key_id`, finalidade e data.
2. Exportar apenas a chave pública para o keyring/build do Agent (procedimento descrito em `01_PRODUCAO/UOL_LICENSING/keys/README.md` e nos docs do License Manager).
3. Proteger a chave privada com senha forte (Argon2id + ChaCha20-Poly1305) e backup do cofre em mídia segura; nunca em repositório Git, nuvem pública ou e-mail.
4. Definir política de rotação: nova chave periodicamente ou se houver suspeita de comprometimento; manter chaves antigas como `RETIRED` enquanto houver licenças válidas; marcar `REVOKED` quando comprometida.

## 4. Procedimento de atualizador (Ed25519)

1. Gerar par Ed25519 dedicado ao manifesto de atualizações, separado do UOL e do Tauri.
2. Guardar a privada em cofre; disponibilizar a pública no app/build e documentação de verificação.
3. Assinar o manifesto JSON canônico (Ed25519) e publicar, junto aos artefatos, SHA-256 por plataforma/componente.
4. O app valida assinatura + hash antes de instalar; modo `desativado` não faz rede; downgrade/rollback apenas se autorizado pelo manifesto e compatível.
5. Em comprometimento: revogar a chave, publicar novo app com nova pública e novo manifesto; nunca reutilizar segredo vazado.

## 5. Ciência e resposta a vazamento de segredo

1. Revogar/rotacionar imediatamente o segredo afetado.
2. Avaliar se houve uso indevido (logs, plataformas) e conter.
3. Se o segredo estava em repositório público: remover e, se necessário, reescrever histórico **somente com autorização expressa do titular** e após backup espelho; lembrar que remoção do commit não garante eliminação de caches/forks.
4. Registrar incidente em `../privacidade/PROCEDIMENTO-DE-INCIDENTES.md` (se dados pessoais) e neste procedimento.
5. Não publicar detalhes exploráveis antes da correção.

## 6. Auditoria periódica

- Executar varredura de padrões (`PRIVATE KEY`, tokens GitHub, keystores, `.env`, senhas) no histórico/branches/tags antes de qualquer push público ou release.
- Revisar acessos a GitHub, e-mail, cofre e CI trimestralmente `[PREENCHER — RESPONSÁVEL/PERIODICIDADE]`.
- Última auditoria (Prompt Zero): sem segredos reais nos três repositórios; ver `INVENTARIO-DE-SEGREDOS-E-REPOSITORIOS.md`.

## 7. Treinamento

Toda pessoa com acesso deve saber: não commitar segredos; usar gerenciador de senhas/2FA; reportar suspeitas; não enviar chaves em suporte; usar chaves de teste em desenvolvimento.

*Minuta para revisão jurídica/técnica.*
