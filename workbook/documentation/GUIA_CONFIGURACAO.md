# Guia de Configuração — Planilha Universal

## Empresa

Tabela `EMPRESA_CONFIG` (linha única): nome, documento, moeda ISO 4217,
idioma BCP-47 (pt-BR/en-US/es-419), fuso, modo avançado.

## Cadastros-base (ordem sugerida)

1. `CONTAS_FINANCEIRAS`, `CENTROS_CUSTO`, `CATEGORIAS_FINANCEIRAS`
2. `EQUIPE` (+ `REGRAS_COMISSAO`), `FORNECEDORES`, `LOCAIS_ESTOQUE`
3. `PRODUTOS`/`SERVICOS`/`PACOTES` (+ itens), `CLIENTES`/`CONTATOS`
4. `CONFIG_CATEGORIAS`/`CONFIG_LISTAS` conforme necessidade

## IDs pré-alocados (sem macros)

`ID_RESERVAS` guarda o próximo número por prefixo; ao criar linhas
manualmente, incremente e mantenha `codigo` único (`CLI-000123` etc.).
ID de linha nunca é endereço de célula/fórmula.

## Proteção

As abas de visão contêm fórmulas (cinza-azuladas): proteja contra edição
acidental se desejar (Revisar → Proteger planilha), mantendo as tabelas
técnicas editáveis. Esta planilha não impõe senha por padrão.
