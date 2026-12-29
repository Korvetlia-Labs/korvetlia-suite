# SEGURANÇA E PRIVACIDADE — KORVETLIA SUITE

**Estado do documento:** RASCUNHO / MINUTA PARA REVISÃO JURÍDICA  
**Versão:** 0.2 (Prompt Zero) · **Data:** 29/12/2026  
**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Filosofia: privacidade local (local-first)

- **Sem telemetria**, sem rastreamento de uso, sem publicidade, sem conta em nuvem, sem sincronização obrigatória.
- **Sem transmissão automática de dados empresariais**; nenhuma funcionalidade essencial depende de internet, API externa paga ou servidor.
- **Sem coleta de informações desnecessárias**: os dados ficam no arquivo local e, quando o licenciamento é usado, o UOL Agent calcula apenas um hash de dispositivo (fingerprint SHA-256 versionado, sem IP/MAC).
- O site institucional é estático e não usa cookies de rastreamento nem analytics de terceiros; o contato é por e-mail voluntário.

## 2. Superfície técnica do arquivo

- **Sem macros obrigatórias**: o workbook oficial é `.xlsx`/`.ods` sem VBA/scripts embutidos. A única automação opcional é o adaptador de licenciamento (macro VBA ou LibreOffice Basic) instalado pelo usuário, que chama o UOL Agent e grava o painel `LICENCA` — não contém chaves nem acessa a rede.
- **Sem links externos obrigatórios** e sem conexões de dados (Power Query/ODBC), sem suplementos, sem ActiveX. Os únicos hyperlinks são internos (navegação) ou caminhos locais informados pelo usuário (`DOC_DOCUMENTOS`, `FIS_OBRIGACOES`).
- **Sem funções voláteis desnecessárias**: `TODAY()` é centralizado em `DATA_REFERENCIA`; o restante são funções determinísticas.
- **Proteção de células**: as planilhas usam proteção contra edição acidental, **sem senha**, que bloqueia colunas de fórmula e desbloqueia entradas. Isso **não é criptografia** e não impede leitura, cópia ou remoção da proteção por quem tem acesso ao arquivo.
- **Criptografia**: o arquivo de planilha **não é criptografado** por padrão. Para proteção em repouso, use criptografia de disco/pasta do sistema operacional ou criptografe o arquivo com ferramenta confiável antes de armazenar/enviar.
- **Backup**: os backups gerados pela CLI são ZIP comuns (com manifesto e SHA-256 para integridade, **não** confidencialidade). Proteja a pasta de backups.

## 3. Validação e integridade dos dados

- Validação de CPF e CNPJ por dígitos verificadores (fórmula na planilha e validação na CLI), sem consulta externa.
- Validações de listas, tipos, obrigatórios, unicidade de IDs e chaves estrangeiras (destaques condicionais e checagens na importação).
- A CLI de importação valida antes de gravar, detecta duplicidades, gera relatório de erros, preserva os dados existentes e nunca exclui registros automaticamente.
- Backups são verificados por SHA-256 na restauração.
- Limitações: a integridade depende do uso correto e do arquivo não ser editado manualmente fora do produto; não há trilha de auditoria por usuário dentro da planilha (o arquivo é compartilhável). Para controles mais fortes, restrinja acesso por pasta/arquivo e use backups versionados.

## 4. Licenciamento UOL e segredos

- **Nenhuma chave privada** é embarcada no workbook, no instalador do cliente, no UOL Agent ou nos adaptadores.
- O UOL Agent contém apenas chaves públicas confiáveis (keyring) e valida assinaturas Ed25519 off-line. O License Manager (repositório privado separado) é o único componente que gera/usa chaves privadas, armazenadas cifradas em repouso.
- O fingerprint `uol-hw-v1` usa componentes de identificação do dispositivo transformados em SHA-256; não usa endereço IP ou MAC como âncora principal e não é transmitido automaticamente (o `.uolreq` é um arquivo que o próprio usuário envia).
- A ativação offline não exige conexão. **Limitações documentadas:** suspensão/revogação administrativa não se propaga automaticamente a um cliente sem conexão; o mecanismo é dissuasório e não é DRM robusto; aplicativos móveis/visualizadores sem macros/agente exibem apenas painel informativo.

## 5. Dados pessoais (LGPD — visão prática)

O produto foi projetado para armazenar dados localmente (minimização e finalidade). O controlador dos dados é quem opera a planilha. Recomendações:
- mantenha o arquivo e backups em local seguro e com acesso restrito;
- não envie dados reais em relatos de suporte sem necessidade (use dados fictícios);
- documentos e comprovantes externos devem ser protegidos separadamente;
- o e-mail de suporte é voluntário e usado apenas para responder à solicitação;
- consulte a política de privacidade institucional e o EULA para o tratamento contratual.

## 6. Resposta a incidentes

Em caso de perda, roubo ou vazamento do arquivo/backup:
1. Isole o dispositivo e revogue acessos à pasta/arquivo.
2. Restaure a última cópia íntegra e verifique os dados.
3. Se houver dados pessoais afetados, avalie deveres de comunicação conforme LGPD e políticas internas.
4. Comunique o suporte oficial (jonathandebritolabs@gmail.com) para orientação — sem enviar segredos desnecessários.

## 7. Declaração de limites

Nenhum software local está imune a acesso físico, malware, comprometimento do sistema operacional, cópia não autorizada ou engenharia reversa. A proteção de planilha, o licenciamento offline e os hashes de backup reduzem riscos específicos, mas não constituem garantia absoluta de segurança. Relate vulnerabilidades com responsabilidade ao contato oficial.

**Contato oficial:** jonathandebritolabs@gmail.com
