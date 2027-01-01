# Korvetlia Suite 0.6.0 — keyring sincronizado, ativação guiada e reset operacional

Publicado em 2027-01-01. Esta release corrige definitivamente a divergência de chaves que causava `UNKNOWN_KEY`, atualiza o keyring público incorporado, adiciona um fluxo de ativação guiado e amplia a ajuda integrada. Todos os dados locais existentes são preservados.

## Destaques

### 1. Keyring público alinhado ao License Manager 1.2.0

- Keyring embutido (`shared/dashboard/kva-keyring.json`) idêntico ao exportado pelo License Manager 1.2.0 operacional reinicializado:
  - `key_995abcc12b90699f` — **ACTIVE** (nova chave do ambiente operacional limpo; assina KVS2/KVA/KRL; privada cifrada no LM).
  - `key_e4b04fd4247805e9` — **REVOKED** (chave revogada; artefatos assinados por ela são rejeitados).
  - `key_3214d5173b4664b9` — **RETIRED** (chave ativa anterior do banco antigo; sem a senha administrativa antiga sua chave privada ficou inacessível, então foi preservada apenas como âncora pública histórica, sem assinar nada novo).
  - `key_0d4fd685edbeda4f` — **RETIRED** (âncora pública histórica importada sem chave privada; somente verificação histórica, nunca assina).
- **Reinicialização operacional autorizada:** como a senha do administrador antigo não estava disponível, o banco operacional antigo foi arquivado (backup preservado), um novo administrador com credencial aleatória 0600 fora do Git foi criado, uma nova chave ACTIVE foi gerada e as chaves antigas foram importadas como âncoras públicas (`RETIRED`/`REVOKED`). Nenhum dado antigo foi apagado sem backup.
- `UNKNOWN_KEY` agora explica em linguagem simples que o aplicativo não reconhece a chave, lista as chaves confiáveis com status e orienta atualizar o aplicativo ou o suporte. `REVOKED_KEY` também traz orientação clara.
- Testes reais de assinatura/validação cobrem chave ACTIVE aceita, RETIRED aceita, REVOKED rejeitada, chave desconhecida, assinatura inválida, JSON inválido, algoritmo incompatível, chave pública inválida/tamanho errado, `key_id` inconsistente, ausência de material privado e coerência do keyring embutido.

### 2. Ativação guiada em 7 etapas (Dashboard)

- **Boas-vindas → Obter licença → Identificação e solicitação KVR → Importar KVA → Conferir e ativar → Concluído**, com indicador de progresso, navegação Voltar/Avançar e opção “Já tenho a autorização KVA”.
- A etapa de conferência usa `POST /api/license/preview-kva`: valida criptograficamente e mostra produto, titular, licença, modalidade, validade, limite de instalações e recursos **sem gravar a ativação**.
- Mensagens de erro em português simples com causa provável, orientação de resolução e código técnico; exemplos: `UNKNOWN_KEY`, `REVOKED_KEY`, `WRONG_INSTALLATION`, `NO_INSTALLATION`, `LEGACY_FORMAT`, `BAD_SIGNATURE`, `EXPIRED`, `KRL_ROLLBACK`.
- **Minha Licença** reorganizada para o usuário final (status, titular, validade, pagamento, atualizações, limite de instalações, como usar) com detalhes técnicos (IDs, fingerprint, KRL, key_id) em seção expansível para suporte.
- **Ajuda integrada** ampliada com pesquisa, solução de problemas de ativação e glossário (KVS2, KVR, KVA, KRL, cota, licença vitalícia).

### 3. Preparado para o License Manager 1.2.0

- Compatível com o reset operacional controlado e com âncoras públicas históricas (`RETIRED` sem chave privada) do LM 1.2.0.
- `KORVETLIA_KVA_KEYRING` continua disponível apenas para testes/diagnóstico; o aplicativo distribuído funciona offline com o keyring embutido.

## Plataformas e verificação

- Linux x86_64/ARM64, Windows x64/ARM64, macOS Intel/Apple Silicon, Android (APK universal/por ABI + AAB assinados) e iOS ARM64 (**IPA não assinado**, não instalável diretamente sem conta Apple Developer/provisioning).
- Integridade: `SHA256SUMS.txt`, assinatura Ed25519 própria por arquivo (`.sig`), `update-manifest.json` assinado (`key_ef907f5edf4ed630`), SBOM CycloneDX e `THIRD_PARTY_NOTICES.md`.
- Testes locais: Dashboard **85 testes Rust** (inclui `kva_activation` com 8 testes e `kva.rs` com 6), clippy/fmt sem warnings, `pnpm build` OK, smoke **69/69 API + 25/25 telas reais**; License Manager **148 testes**; E2E real com keyring embutido e banco operacional reinicializado **20/20 OK** (KVS2→KVR→KVA, preview sem gravar, persistência após reinício, cota, reuso, KRL/revogação e bloqueio de exportação).
- Homologação física/GUI em Windows/macOS e dispositivos reais Android/iOS permanece pendente; assinaturas comerciais e lojas continuam externas.

## Atualização a partir de 0.5.0

1. Instale a 0.6.0. O keyring já inclui a chave ativa atual e rejeita a chave revogada.
2. No License Manager 1.2.0, emita o **Serial KVS2** e siga o fluxo **KVR → KVA**.
3. No Dashboard, use o assistente guiado: gere a solicitação KVR, envie ao administrador, importe a KVA, confira os dados e ative.
4. Licenças/artefatos antigos assinados por `key_e4b04fd4247805e9` (REVOKED) ou `key_3214d5173b4664b9` (RETIRED) não autorizam novas ativações; emita novo KVS2/KVA com a chave ACTIVE `key_995abcc12b90699f`.
