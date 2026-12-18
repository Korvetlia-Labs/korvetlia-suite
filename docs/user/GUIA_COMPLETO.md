# Guia completo do usuário

Este guia cobre instalação, ativação, uso diário, planilha, backup, importação
e solução de problemas. Para detalhes técnicos, veja
`docs/architecture/ARCHITECTURE.md`.

## 1. Requisitos

- Python 3.11+ (desktop a partir do código) ou um dos pacotes distribuídos.
- Espaço modesto em disco; o banco SQLite fica no diretório de dados do
  usuário (`~/.local/share/korvetlia-suite/` no Linux).
- Não é necessário internet para usar o aplicativo depois de ativado.
- LibreOffice é opcional (só para gerar/editar o ODS; o arquivo distribuído
  abre em qualquer editor de planilhas).

## 2. Instalação

### A partir do código (desenvolvedor)

```bash
cd korvetlia-suite
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m app.main --check   # diagnóstico sem abrir janela
python -m app.main           # abre o aplicativo
```

### Pacotes

- **Linux**: `.deb` (`sudo dpkg -i arquivo.deb`), `.rpm`
  (`sudo rpm -i arquivo.rpm`) ou AppImage (`chmod +x` e executar).
- **Windows**: instalador `.exe` ou ZIP portátil (`KorvetliaSuite.exe`).
- **macOS**: `.dmg` → arraste o app. Sem assinatura/notarização, use
  "abrir com" (clique direito → Abrir) na primeira execução.
- **Android**: APK (sideload) ou AAB (loja).
- **iOS**: IPA assinado exigido para instalação; o IPA não assinado é apenas
  para inspeção/desenvolvimento.

## 3. Ativação da licença

O Korvetlia Suite é proprietário e exige licença para usar as
funcionalidades protegidas.

1. Abra o aplicativo. Sem licença, aparece a tela **Ativação de licença**.
2. Clique em **Exportar solicitação (.req)** e envie o arquivo ao emissor
   (canais oficiais da Korvetlia Labs).
3. Após a compra/confirmação, você recebe a sua chave de licença (`.lic`).
4. Cole o conteúdo no campo ou informe o caminho do arquivo e clique em
   **Ativar**.
5. O aplicativo valida a assinatura localmente e libera o uso.

Sem internet? A ativação é feita com arquivos: você recebe a `.lic` por outro
meio e a ativa offline.

O que continua disponível sem licença: tela de ativação, estado da licença,
diagnóstico, recuperação (`.req`) e exportação de suporte. Seus dados existentes
não são apagados.

### Estados possíveis

`VALIDA` · `MANUTENCAO_VENCIDA` (uso continua) · `EXPIRADA` (só licenças
temporárias) · `INVALIDA` · `REVOGADA` · `PRODUTO_INCOMPATIVEL` ·
`INSTALACAO_INCOMPATIVEL` · `LICENCA_AUSENTE`.

### Reinstalação, formatação ou troca de computador

A licença é vinculada à instalação (chave pública guardada no armazenamento
seguro do sistema), não ao hardware. Reinstalar mantendo a identidade do
sistema operacional preserva a licença. Em outro equipamento, exporte uma nova
`.req` e solicite a reemissão/transferência ao emissor (sem custo adicional).

## 4. Uso do aplicativo

### Navegação

- **Sidebar** (desktop) ou barra superior rolável (janelas estreitas): 40
  módulos.
- **Dashboard**: indicadores do negócio (faturamento, títulos, estoque,
  tarefas, inadimplência e gráfico de receita mensal).
- **Busca global** na barra superior: procura por nome/código em várias
  entidades.

### Telas de entidade (34 módulos)

Cada tela tem:

- **Formulário** gerado do schema (campos exigidos e opcionais).
- **Botão Adicionar/Salvar alterações**.
- **Filtro** por título/código.
- **Lista** de registros ativos; clique em um registro para editar.
- **Arquivar** (2 cliques: o botão vira "Confirmar?") — exclusão lógica com
  histórico preservado.
- **Mostrar arquivados** → permite **Reabrir** registros.

Regras de validação vêm do domínio: campos obrigatórios, tipos (data,
dinheiro, percentual, e-mail...), enums, chaves estrangeiras e duplicidades.
Erros aparecem com código e descrição.

### Calculadoras

O seletor lista as **31 calculadoras** do domínio (preço, margem, markup,
ponto de equilíbrio, juros, parcelamento, comissão, LTV, CAC, ROI, ROAS,
estoque, fluxo de caixa, produtividade etc.). Preencha os campos mostrados
(nomes reais dos parâmetros) e clique em **Calcular**. Listas usam vírgula
(`10,20,30`); impostos usam `ICMS=18,ISS=5`.

### Relatórios

DRE gerencial, inadimplência e orçamento vs realizado do mês corrente.

### Importar/Exportar

- Exportar JSON de todas as entidades ou CSV de clientes.
- Importar XLSX com prévia validada; duplicados não são sobrescritos.
- Faça backup ZIP antes de importar. Arquivos externos são tratados como não
  confiáveis (sem macros).

### Configurações

- Gera backup ZIP do banco no seu diretório pessoal.
- Exibe caminho do banco, versão de schema, integridade e violações de FK.

## 5. Planilha universal

`workbook/ods/korvetlia-suite.ods` (LibreOffice Calc) ou
`workbook/xlsx/korvetlia-suite.xlsx` (Excel/Sheets/ONLYOFFICE/WPS):

- 106 abas: visões, dashboards, cadastros e 78 tabelas técnicas.
- Comece por **INICIO** → **ASSISTENTE_CONFIG**.
- Linhas marcadas **DEMO** são fictícias e podem ser apagadas.
- Células amarelo-claro são editáveis; cinza-azuladas são fórmulas.
- Valores `*_cents` são centavos inteiros, idênticos ao banco SQLite.
- Não há macros: nada executa scripts embutidos.

## 6. Backup, restauração e dados

- O banco é um arquivo SQLite; o aplicativo gera backups ZIP com checksums e
  manifesto.
- Guarde backups fora do computador (pendrive/nuvem).
- **Nunca** sincronize o arquivo `.db` aberto via nuvem de arquivos; use o ZIP.
- Restauração valida os checksums antes de escrever.
- Os dados pertencem a você: exportação independe de licença ativa.

## 7. Privacidade

- Nada de telemetria, analytics ou rastreamento.
- Dados ficam no dispositivo (SQLite).
- Licença: apenas o identificador público da instalação vai na `.req`.
- A chave privada da instalação nunca sai do armazenamento seguro do sistema.
- Detalhes em `PRIVACY_POLICY.md` e na página pública do site.

## 8. Atualização e desinstalação

- **Atualizar**: instale a nova versão por cima. O banco e a licença ficam no
  diretório de dados e não são apagados.
- **Desinstalar**: remova o aplicativo e, se quiser, o diretório de dados
  (`~/.local/share/korvetlia-suite/`). Backups gerados por você não são
  apagados automaticamente.
- Antes de desinstalar, gere um backup.

## 9. Solução de problemas

| Sintoma | Causa provável | Solução |
|---|---|---|
| `--check` falha no banco | arquivo corrompido/bloqueado | feche outros processos; restaure um backup |
| Tela de ativação não reconhece a `.lic` | licença de outra instalação/produto ou adulterada | gere nova `.req` e peça reemissão |
| `INSTALACAO_INCOMPATIVEL` | licença emitida para outro computador | solicite transferência ao emissor |
| Sem armazenamento seguro | keyring/secret-tool/Keychain ausentes | instale o serviço do sistema; nunca grave a chave em texto puro |
| App não abre no Linux | falta de display/OpenGL | use um desktop real ou `xvfb-run` para testes |
| Janela pequena/estranha | redimensionamento | arraste a borda; o layout se adapta abaixo de 720 px |
| Erro ao importar planilha | arquivo inválido | confira a prévia; corrija a planilha; faça backup antes |

Mensagens de erro usam códigos permanentes (`VAL-…`, `DB-…`, `LIC-…`) descritos
em `docs/troubleshooting/erros.md`.

## 10. Onde buscar ajuda

- Documentação técnica: `docs/` no repositório.
- Site oficial: https://korvetlia-labs.github.io/korvetlia-suite-website/
- Suporte/licenças: canais oficiais da Korvetlia Labs.
