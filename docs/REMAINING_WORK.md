# Trabalho Restante — Korvetlia Suite (pós-auditoria 2026-12-15)

Priorizado (P0 integridade/segurança → P3 distribuição). Nada abaixo é
apresentado como concluído. IDs referem-se a `docs/ACCEPTANCE_MATRIX.md`.

## P0 — Conta GitHub suspensa + billing (ação do proprietário)
- [ ] Restabelecer a conta `XjonathandebritoX` junto ao Suporte do GitHub
      (suspensão em 2026-12-15; API/git 403 em ambos os remotes) e
      reautenticar o `gh`. Depois: conferir remotes, retomar CI (Android
      @8bba217 interrompido) e só então avaliar o billing da organização.
- [ ] Regularizar pagamento/limite de gastos ("recent account payments have
      failed or your spending limit needs to be increased") — sem isso,
      **nenhum** workflow novo inicia (jobs com 0 steps). Depois, redisparar
      `build-matrix` para concluir Android/iOS pendentes.

## P0 — Integridade e segurança
- [ ] (R58/R63) Gerar **chave de produção** Ed25519 **fora do repositório**
      (procedimento pronto; `TRUSTED_KEYS` aceita a entrada `purpose=production`
      sem tocar na chave de desenvolvedor preservada `dev-a2f6b1e31a441905`),
      embutir só a pública em release, testar `.lic` comercial ponta a ponta.
      Não gerar antes da aprovação do proprietário.
- [ ] (R02/R63) **Revisão jurídica** de EULA/licença/privacidade (LGPD) —
      bloqueado pelo proprietário/assessoria.
- [x] Corrigido: normalização de tipos na persistência (bool `"NAO"`) — R09.

## P1 — Funcionalidade essencial
- [ ] (R65) **Push autorizado → CI remoto verde** (lint/testes/build/SBOM).
- [ ] (R14) Deduplicação assistida de clientes (sugestão por documento/nome/telefone).
- [ ] (R31) Expor todas as 31 calculadoras na UI (hoje: 2) — manter fórmulas/premissas.
- [ ] (R39) Editor visual de kits (arrastar/reordenar) sobre os serviços já prontos.
- [ ] (R21) Empréstimos/dívidas/reservas: avaliar entidade própria ou guia de uso via títulos+categorias.

## P2 — Completude e experiência
- [ ] (R34/R35/R36) Templates: coleções completas §10.4/§10.5/§10.6 (faltam p.ex.
      dashboards por segmento, sistemas compostos de representação/produção/locações completos).
- [ ] Templates: favoritos/histórico/recomendações na central (R33).
- [ ] (R48) OFX/XML quando houver caso bancário concreto.
- [ ] (R54) Entrega real de webhooks somente com consumidor externo contratado.
- [ ] (R29) Auditoria de acessibilidade (teclado/foco/contraste) com usuários reais.
- [ ] (R64) Benchmark em volumes maiores (10k/50k registros, importação longa).
- [ ] (R44) Validar planilha em Excel/Sheets/ONLYOFFICE/WPS quando disponíveis.
- [ ] (R11) Exercitar migração v1→v2 de schema com banco populado.

## Validação em aparelho (licenciamento móvel)
- [ ] Exercitar Android Keystore real (abrir Licenciamento no emulador/aparelho e gerar `.req`).
- [ ] Exercitar iOS Keychain real (simulador/aparelho via SecItem).
- [x] Frase-passe do backup: cadastrada pelo proprietário e arquivo local removido via script de migração (v2 GCM criado e verificado). Legado CBC mantido até aposentadoria explícita.

## P3 — Distribuição e publicação
- [ ] (R67–R70) Builds Windows/macOS/Android/iOS: runners, certificados,
      notarização, testes em dispositivo; matriz de compatibilidade real.
- [ ] (R59) Central de atualizações (manifestos assinados, checksums, rollback).
- [ ] Empacotamento Linux (AppImage/DEB/RPM) + SBOM assinável no release.
- [ ] SDK/OpenAPI gerado somente com consumidor externo real (R53 já documenta).

## Bloqueios externos (não contornáveis por código)
Runners/credenciais/certificados/dispositivos (R44, R58, R59, R67–R70);
revisão jurídica (R02, R63); ambientes de editores proprietários (R44);
execução remota do CI depende de push autorizado (R65).
