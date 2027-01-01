# CÓPIAS, INSTALAÇÃO E BACKUP — KORVETLIA SUITE

**Estado do documento:** MINUTA PARA REVISÃO JURÍDICA · **Versão:** 0.1 (Prompt Zero) · **Data:** 29/12/2026  
**Produto:** KORVETLIA SUITE · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Instalação autorizada

1.1. A instalação é permitida nos Dispositivos licenciados, conforme a Proposta Comercial e a política de ativação (`ATIVACAO-E-DISPOSITIVOS.md`).

1.2. O LICENCIADO pode instalar as Interfaces do mesmo produto (planilhas, CLI, Dashboard) nos dispositivos do titular autorizados por KVA individual, até o limite finito e configurável de instalações da licença e sem nova licença por Interface, sistema operacional, arquitetura ou dispositivo, usando uma nova KVA individual para a instalação e mantendo o `product_id` (`korvetlia-suite`) e o histórico de ativação.

1.3. Em ambientes corporativos, a instalação pode ser feita por ferramentas de gestão de software do LICENCIADO, observado o limite de Dispositivos/usuários licenciados.

## 2. Cópias de salvaguarda (backup)

2.1. O LICENCIADO pode produzir cópias de salvaguarda do Software instalado e dos dados, para reposição de cópia original inutilizada ou defeituosa, nos termos do art. 6º, I, da Lei nº 9.609/1998.

2.2. Cópias de salvaguarda devem ser identificadas, armazenadas com acesso restrito e não podem ser distribuídas nem usadas para outro fim.

2.3. Os backups de dados (ZIP com manifesto e SHA-256 gerados pela CLI/Dashboard, ou backups SQLite do Dashboard) competem ao LICENCIADO, que deve guardá-los em local seguro (idealmente cifrado).

2.4. Versões de sistema operacional, Excel, LibreOffice ou outros aplicativos **não** são fornecidas pela Korvetlia; o LICENCIADO deve possuir licenças próprias de terceiros quando exigido.

## 3. Limites

- É vedado instalar ou manter cópias ativas em Dispositivos não licenciados.
- É vedado compartilhar cópias com terceiros, salvo armazenamento interno seguro e cópias de salvaguarda para recuperação.
- Após rescisão, o LICENCIADO deve cessar o uso de cópias ativas, podendo manter cópias de salvaguarda pelo tempo necessário a obrigações legais/auditoria, e realizar a exportação dos seus dados.

## 4. Restauração e recuperação

4.1. A restauração dos dados é de responsabilidade do LICENCIADO, com apoio da documentação e, se contratado, do suporte.

4.2. Antes de atualizar ou restaurar, recomendam-se backup e teste em ambiente separado.

4.3. A Korvetlia não acessa remotamente os dados do LICENCIADO; não há restauração automática em nuvem.

## 5. Proteção do arquivo

5.1. O arquivo de planilha não é criptografado por padrão e a proteção de planilha não é criptografia. Recomenda-se criptografia de disco/pasta ou arquivo, controle de acesso e senhas fortes.

5.2. O Dashboard armazena o banco SQLite em pasta de dados do usuário, fora da instalação, com backups assistidos (ver documentação do Dashboard quando entregue).

*Minuta para revisão jurídica. Ver também `ATUALIZACOES-E-SUPORTE.md` e `ENCERRAMENTO-E-RECUPERACAO.md`.*
