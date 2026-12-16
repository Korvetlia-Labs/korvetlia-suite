# Trabalho Restante — Korvetlia Suite (pós-auditoria 2026-12-15)

Priorizado (P0 integridade/segurança → P3 distribuição). Nada abaixo é
apresentado como concluído. IDs referem-se a `docs/ACCEPTANCE_MATRIX.md`.

## P0 — Conta GitHub suspensa + billing (resolvido 2026-12-16)
- [x] Conta `Korvetlia-Labs` restabelecida pelo Suporte do GitHub;
      `gh auth status` válido; remote final `Korvetlia-Labs/korvetlia-suite`.
- [x] Billing desbloqueado; CI remoto retomado e verde (run IDs em
      `TEST_EVIDENCE.md`): CI 49859898822, Linux 49846231809, Windows x64
      (job do run 49846231998), macOS 49846231933, Android 49859899020,
      iOS 49846231955.
- [ ] **Billing do Actions recorrente**: em 2026-12-16 os jobs do repo
      privado voltaram a ser recusados ("recent account payments have
      failed or your spending limit needs to be increased"). Ação do
      proprietário; nada é gasto ou contornado pelo projeto.
- [ ] Windows ARM64: cadeia nativa comprovada (Kivy wheel win_arm64 +
      GStreamer 1.28 ARM64 + SDL2 vcpkg; testes executados), mas o
      empacotamento final (PyInstaller/smoke/ZIP/Inno) ficou pendente pelo
      billing. Ver `docs/developer/WINDOWS_ARM64.md` para critérios de
      liberação. Não declarado suportado.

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
- [x] (R65) **CI remoto verde** (lint/testes/build/SBOM/checksums) — run
      49859898822 @b4ce6c9 success; SHAs fixados; SBOM no job Linux.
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
