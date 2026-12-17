# Estado da recuperação do aplicativo

Atualizado: 2026-12-17. Documento de continuidade: leia antes de retomar.

## Causas-raiz encontradas na UI

1. **Fundo preto**: nenhum widget definia a cor de fundo do tema; a janela
   Kivy ficava preta mesmo no tema claro.
2. **Sidebar truncada**: a `BoxLayout` da sidebar dentro da `ScrollView`
   tinha `size_hint_y=None` sem altura calculada, ficando com ~100px
   (apenas 2 botões visíveis de 40).
3. **Conteúdo estourando a tela**: o `body` não era rolável; formulários de
   entidade (dezenas de campos) empurravam listas e botões para fora.
4. **Widgets sem tema**: `Label` do Kivy é branco por padrão (invisível no
   fundo claro) e botões/entradas não seguiam a paleta.

## Correções aplicadas

- `build()` agora pinta o fundo com `theme["background"]`, configura ícone
  da janela, sidebar com altura mínima correta e `body` dentro de
  `ScrollView`.
- `_apply_width` alterna corretamente entre sidebar vertical (desktop) e
  horizontal (estreito).
- Helpers `_btn/_lbl/_input` aplicam as cores do tema (claro/escuro) a todos
  os widgets; `theme.py` ganhou cores de botão/entrada.
- Textos longos quebram linha (`_wrap_label`) e listas não usam mais scroll
  aninhado.
- Identidade visual oficial aplicada: ícone da janela, símbolo na sidebar,
  wordmark no dashboard e na tela de configurações/sobre.
- `tests/unit/test_ui_smoke.py` agora é **estrito** (não pula em qualquer
  erro) e percorre os 40 módulos; antes pulava falhas silenciosamente.

## Validação já executada

- `python -m app.main --check` → OK (schema 1.0.0, integridade ok, 78 entidades).
- Inicialização gráfica real (`python -m app.main`) em display X11 → janela
  abre, tema claro, sidebar completa.
- Varredura headless dos 40 módulos → 0 exceções.
- `pytest` → 92 passed; ruff limpo.

## Pendências conhecidas (continuar daqui)

- [ ] Testes empíricos de fluxos completos: criar → editar → arquivar →
  fechar → reabrir para cada tela de entidade.
- [ ] Validar importação/exportação ODS/XLSX com LibreOffice e templates.
- [ ] Revisar calculadoras (só 7 das 31 expostas na UI).
- [ ] Tela de licenciamento: validar com arquivos .req/.lic reais.
- [ ] Empacotamento: rebuild dos binários com os assets de identidade
  (workflows já atualizados; bloqueados por billing do Actions).
- [ ] Windows ARM64: empacotamento final pendente de billing.
- [ ] Assinatura/notarização e chave Ed25519 de produção: dependem do
  proprietário.

## Licenciamento vitalício obrigatório (2026-12-17)

- `LicenseGate` + `GatedDatabase`: sem licença válida, o banco e os módulos
  ficam bloqueados; ativação, estado, diagnóstico, backup e exportação de
  suporte permanecem livres. `--check` continua diagnóstico.
- Modelo comercial: pagamento único, uso vitalício, sem mensalidade ou
  expiração; manutenção não bloqueia o uso.
- Tela de ativação com logo, estado, `.req`, colagem da chave `.lic`,
  importação por arquivo e diagnóstico de suporte.
- 12 testes integrados do portão + cenário de ativação no smoke de UI.
- Documentos atualizados: `docs/licensing/LIFETIME_LICENSE_MODEL.md`,
  `docs/user/licenciamento.md`, `EULA.md`, `LICENSE-COMMERCIAL.md`.
- Pendente: chave de produção (proprietário), política de transferência e
  revisão jurídica.

## Validações empíricas adicionais (2026-12-17)

- **Instalação limpa**: venv novo (`/tmp/opencode/venv-limpo`) + `pip install -r
  requirements.txt` + `python -m app.main --check` → OK (exit 0) e
  `python -m app.main` atinge o main loop do Kivy no X11. Kivy 2.3.2,
  openpyxl 3.1.5, cryptography 51.0.1.
- **CRUD dos 34 módulos de entidade** (teste integrado em banco temporário):
  criar com dependências FK obrigatórias, consultar, atualizar, arquivar,
  confirmar sumiço da lista ativa, reaparecer com `include_archived` e
  reabrir (`Database.unarchive`, botão "Reabrir" na UI). 34/34 passando.
- **Calculadoras**: as 31 funções do domínio estão expostas na UI por
  formulário gerado da assinatura real; 32 testes cobrem todas com valores
  conhecidos e afirmam a contagem total.
- **ODS/XLSX**: recalculados no LibreOffice headless. 106 abas, 2.653 células,
  725 fórmulas, **zero** células de erro. ODS recalculado × XLSX recalculado:
  **zero divergências** de valor.
- Suíte total: **170 passed**, ruff limpo.

## Limitações registradas

- Interação real de clique/teclado na UI não foi automatizada (sem xdotool);
  a abertura gráfica e a varredura headless dos 40 módulos foram executadas.
- Windows ARM64, assinaturas e builds novos dependem de billing/certificados.
