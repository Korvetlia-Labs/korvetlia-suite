# GitHub Actions — Bloqueio de Faturamento e Controle de Custos

## Sintoma (observado em 2026-12-15)

Runs recentes falham com **0 steps** e a anotação oficial:

> "The job was not started because recent account payments have failed or
> your spending limit needs to be increased. Please check the 'Billing &
> plans' section in your settings."

Jobs ficam `queued` ou são cancelados sem provisionar runner. Não é erro
de workflow nem de código — é a conta que administra o repositório.

## Atualização 2026-12-16

- Conta restabelecida pelo Suporte do GitHub e CI executado novamente com
  sucesso nos builds individuais (ver `TEST_EVIDENCE.md`).
- No fim do mesmo dia o bloqueio **voltou** no repositório privado:
  "The job was not started because recent account payments have failed
  or your spending limit needs to be increased".
- Distinção observada: o repositório **público** do site continua
  executando workflows (minutos de repositórios públicos são gratuitos);
  o repositório **privado** da suite consome minutos pagos e está
  bloqueado.
- Remotes atuais (organização `Korvetlia-Labs`): suite privado em
  `Korvetlia-Labs/korvetlia-suite`; site público em
  `Korvetlia-Labs/korvetlia-suite-website` (publicado; ver
  `https://korvetlia-labs.github.io/korvetlia-suite-website/`).
- O site foi autorizado pelo proprietário nesta etapa; releases e
  distribuição de builds continuam dependentes do Gate.

## Ação do proprietário (manual, fora do alcance do agente)

1. Acessar **Settings → Billing and plans** (Github.com) da conta/org.
2. Regularizar o meio de pagamento e/ou aumentar o limite de gastos
   do Actions conforme necessário.
3. Avisar a conclusão para redispararmos `build-matrix`.

O agente **não** altera billing, plano, cartão ou limites, e não presume
a regularização. Enquanto bloqueado: validações locais continuam
(YAML, testes, builds Linux locais quando aplicáveis) e dizemos
explicitamente que o CI remoto não executou.

## Diagnóstico registrado

- Últimos runs verdes antes do bloqueio: CI, Linux x86_64+AArch64,
  Windows x64, macOS arm64+x86_64+Universal2 (ver `TEST_EVIDENCE.md`).
- Após o bloqueio: runs em qualquer workflow falham na anotação acima,
  incluindo o `ci.yml` trivial — padrão inequívoco de billing, não de YAML.

## Controles de custo já aplicados

- `concurrency: cancel-in-progress` por workflow/ref (runs obsoletos cancelados).
- Triggers por `paths` nos builds pesados; testes rápidos (`ci.yml`) separados.
- Cache: pip (setup-python), toolchain kivy-ios, NDK/receitas do buildozer.
- Retenção: artefatos 30 dias (desktop/planilha) e 14 dias (Android/iOS, pesados).
- Matriz manual (`build-matrix`) sob demanda; jobs por plataforma independentes
  (falha em uma não cancela as demais, `fail-fast: false`).

## Ao regularizar

```bash
gh workflow run build-matrix.yml
gh run list --workflow "Build Linux (AppImage/DEB/RPM)"   # acompanhar cada perna
```

Preservar os resultados verdes já existentes; reexecutar só o que falhar
por motivo técnico (Android/iOS pendentes de conclusão).
