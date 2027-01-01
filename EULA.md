# CONTRATO DE LICENÇA DE USUÁRIO FINAL (EULA) — KORVETLIA SUITE

**Estado do documento:** MINUTA PARA REVISÃO JURÍDICA · PENDENTE DE DADOS CADASTRAIS  
**Versão:** 0.4 (Prompt Zero + pagamento único, licença vitalícia e atualizações vitalícias gratuitas) · **Data:** 29/12/2026

> **Aviso:** este texto é uma minuta proprietária para documentar as condições pretendidas; não constitui aconselhamento jurídico nem substitui contrato formal revisado por advogado. Em caso de conflito com o Contrato de Licenciamento/Proposta Comercial aceitos, prevalece o instrumento específico, ressalvadas normas imperativas.

**KORVETLIA SUITE** · Gestão Empresarial Integrada  
**Titularidade comercial:** Korvetlia · **Titular formal:** `[PREENCHER — NOME/RAZÃO SOCIAL E CNPJ/CPF]`  
**Contato oficial:** jonathandebritolabs@gmail.com  
**Licença:** PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.

## 1. Objeto e aceitação

1.1. Este EULA regula a licença de uso do software **KORVETLIA SUITE** (`product_id: korvetlia-suite`), incluindo: (a) arquivos de planilha `.xlsx` e `.ods` (abas, fórmulas, dashboards, calculadoras e relatórios); (b) CLI de intercâmbio e integrações de licenciamento cliente; (c) aplicativo **Korvetlia Suite Dashboard** (desktop e mobile, quando disponibilizado); (d) biblioteca de templates e kits operacionais; (e) documentação e atualizações fornecidas pela Korvetlia.

1.2. Ao instalar, abrir, copiar ou usar o Software, o usuário ("LICENCIADO") declara ter lido e aceito estas condições. Se não concordar, não use o Software e elimine as cópias não autorizadas.

1.3. Se o Software for adquirido por pessoa jurídica, o LICENCIADO é a pessoa jurídica e o usuário individual declara possuir poderes para aceitar em seu nome. Em relações de consumo, os direitos inderrogáveis do CDC (Lei nº 8.078/1990) e as normas aplicáveis prevalecem sobre cláusulas em contrário.

## 2. Concessão de licença

2.1. A Korvetlia concede ao LICENCIADO licença **não exclusiva, não transferível, não sublicenciável**, para uso interno do Software conforme a modalidade e os limites da Proposta Comercial/Contrato.

2.2. **Licença compartilhada entre interfaces e plataformas:** a licença é **do produto** Korvetlia Suite, com um único `product_id` (`korvetlia-suite`), mesma identidade de fabricante/emissor UOL, mesmo mecanismo UOL e mesmo histórico de ativação. Usar as interfaces do produto (planilhas, CLI, Dashboard desktop/mobile) e os dispositivos do titular **não** exige nova compra, novo serial nem licença separada por interface, sistema operacional, arquitetura ou dispositivo.

2.3. **Modelo oficial (regra fundamental):** uma compra = uma licença = uma licença do titular com autorizações KVA individuais por instalação = utilização nos dispositivos do titular autorizados por KVA individual, até o limite finito e configurável de instalações da licença, em Windows, Linux, macOS, Android e iOS/iPadOS. Não há licença, pagamento ou serial separado por sistema operacional, arquitetura ou dispositivo. A licença é individual do titular e não pode ser compartilhada, revendida ou sublicenciada a terceiros. A licença concedida é **vitalícia, sem prazo de expiração**, mediante **pagamento único** pelo licenciamento contratado, sem mensalidade, anuidade, renovação periódica obrigatória ou cobrança recorrente; não há modalidade temporária comercializada. Todas as versões e atualizações do mesmo produto são cobertas pela mesma licença.

2.4. A licença **não é vinculada obrigatoriamente a um único Dispositivo/Computer ID**: o mesmo serial é reutilizável nos dispositivos do titular autorizados por KVA individual (até o limite da licença) e após reinstalação/limpeza de dados, offline, sem novo pagamento. O Computer ID local (`uol-hw-v1`; em mobile, identificador aleatório do sandbox sem IMEI/MAC/Android ID/IDFA/IDFV) é apenas identificação de suporte/auditoria, não restringindo a ativação.

2.5. A ativação ocorre offline no Dashboard pelo fluxo KVS2 → KVR → KVA assinado com Ed25519 (payload canônico `uol-canon-v1`), com verificação local contra chave pública embutida. Cada licença possui limite finito e configurável de instalações autorizadas (padrão 1; 1 a 100), e cada instalação recebe autorização KVA individual vinculada ao dispositivo. O LICENCIADO é responsável por guardar o serial comercial e as autorizações em local seguro e por manter cópia da versão adquirida; a licença é individual do titular e não pode ser compartilhada, revendida ou sublicenciada. Formatos KVS1/`.uollic`/`uol-agent` permanecem apenas como legado administrativo e não ativam a versão 0.5.0.

2.6. Em dispositivos móveis, o identificador local do app é um valor aleatório persistido no sandbox do aplicativo, sem IMEI, IMSI, número de série ou identificador privado; ele não vincula obrigatoriamente o serial a um aparelho.

## 3. Restrições e direitos do usuário

3.1. Na máxima extensão permitida em lei, o LICENCIADO não pode: (a) copiar, distribuir, vender, alugar, sublicenciar, disponibilizar como serviço ou ceder o Software a terceiros, salvo backup interno; (b) remover avisos proprietários, de terceiros ou a identidade visual; (c) contornar limitações técnicas de licenciamento; (d) realizar engenharia reversa, descompilar ou criar obras derivadas ou produto concorrente; (e) usar o Software para atividade ilícita; (f) usar componentes administrativos (License Manager, bancos, chaves privadas) que não lhe tenham sido licenciados.

3.2. **Direitos preservados:** são permitidos a cópia de salvaguarda (backup) para reposição de cópia original inutilizada ou defeituosa e os demais atos do art. 6º da Lei nº 9.609/1998 (citação parcial didática, semelhança fortuita, integração para uso exclusivo de quem a promoveu). A vedação de engenharia reversa não afasta esses limites legais.

3.3. É permitido adaptar dados, fórmulas, campos, templates, kits e parâmetros para uso interno do LICENCIADO, desde que não se redistribua o produto como concorrente nem se removam avisos de propriedade. Envio de dados ao suporte deve preferir dados fictícios/minimizados.

## 4. Serviços, atualizações e suporte

4.1. **Licença vitalícia x serviços:** a licença vitalícia assegura o direito de utilização da versão licenciada e das interfaces incluídas na contratação, sem prazo de expiração. Ela **não cria obrigação automática de fornecer suporte técnico personalizado, manutenção, consultoria, treinamento ou desenvolvimento sob encomenda para sempre**. Esses serviços são documentados separadamente em `04_DOCUMENTACAO/juridico/LICENCA-VITALICIA-E-SERVICOS.md` e `ATUALIZACOES-E-SUPORTE.md` e dependem de contratação/condições expressas, observado o art. 8º da Lei nº 9.609/1998 quanto aos serviços técnicos complementares na validade técnica da versão.

4.2. **Atualizações vitalícias e gratuitas:** durante toda a vigência da licença, o LICENCIADO tem **direito vitalício e gratuito a todas as atualizações e novas releases oficiais do mesmo Korvetlia Suite** que forem **efetivamente desenvolvidas e oficialmente disponibilizadas** pela Korvetlia, **sem qualquer pagamento adicional**, incluindo correções e atualizações de segurança, melhorias e novas funcionalidades, novas releases e versões principais, evoluções das planilhas ODS e XLSX, evoluções do Dashboard desktop e dos aplicativos mobile e atualizações dos demais componentes oficiais integrantes do produto. A mudança de numeração, arquitetura, interface ou tecnologia **não é considerada automaticamente um produto novo**; produtos independentes que não sejam evoluções do Korvetlia Suite não estão automaticamente incluídos. A disponibilização de atualizações não está sujeita a periodicidade ou quantidade mínima, e a Korvetlia **não assume obrigação de desenvolver novas funcionalidades, produzir atualizações em intervalos determinados ou lançar novas versões continuamente**. Na ausência de novas atualizações, o LICENCIADO poderá continuar utilizando a última versão disponibilizada e licenciada, sem expiração da licença pelo simples decurso do tempo. Atualizações são entregues em novas versões (versões congeladas não são alteradas retroativamente), com assinatura Ed25519/hash SHA-256 e instalação não silenciosa; o LICENCIADO decide instalar após backup prévio. Rollback/downgrade somente conforme manifesto e compatibilidade; dados novos não são apagados silenciosamente. Não há modalidade de atualização paga nem cobrança recorrente para o mesmo produto.

4.3. Estimativas fiscais/tributárias, trabalhistas e calculadoras são ferramentas gerenciais configuráveis; **não constituem consultoria contábil, tributária, jurídica ou trabalhista**. O LICENCIADO deve validar obrigações com profissional habilitado.

4.4. O Software NÃO emite documentos fiscais, NÃO transmite declarações e NÃO substitui folha de pagamento ou escrituração oficial.

4.5. **Preço e pagamento:** não há preço público fixo nem tabela obrigatória; o preço total exato e as condições de pagamento são definidos individualmente na Proposta Comercial e registrados no contrato, antes da aceitação. O pagamento é **único**, sem renovação obrigatória, e não há mensalidade, anuidade ou cobrança recorrente. A ausência de tabela pública não significa ausência de preço na contratação. **Preço e condições comerciais definidos mediante negociação. Solicite uma proposta personalizada.**

## 5. Dados e privacidade

5.1. O Software é local-first/offline: os dados inseridos ficam armazenados no arquivo/dispositivo do LICENCIADO; a Korvetlia não os acessa por padrão e não há telemetria.

5.2. O LICENCIADO é o controlador dos dados que insere (inclusive dados pessoais de clientes, colaboradores e terceiros) e responde por sua licitude, segurança, backups e atendimento a titulares. Em suporte, envie apenas dados fictícios/minimizados quando possível; se houver acesso a dados do LICENCIADO, aplica-se o DPA aplicável.

5.3. O UOL Agent calcula fingerprint hash SHA-256 sem IP/MAC; o arquivo `.uolreq` é gerado/enviado apenas por ação do LICENCIADO. Dados de contato e licenciamento são tratados conforme a Política de Privacidade (`04_DOCUMENTACAO/privacidade/POLITICA-DE-PRIVACIDADE.md`).

5.4. O LICENCIADO deve proteger o dispositivo, arquivos, banco e backups (controle de acesso, senhas fortes, criptografia de disco/pasta quando possível).

## 6. Propriedade intelectual

6.1. O Software e todos os direitos intelectuais permanecem da Korvetlia e/ou de seus licenciantes. Nenhum direito de propriedade é transferido.

6.2. Marcas, logotipos e identidade visual Korvetlia são ativos protegidos; o LICENCIADO não pode usá-los de forma que sugira endosso, parceria ou origem sem autorização escrita. Não há afirmação de registro de marca ou de software nesta minuta.

6.3. Componentes de terceiros permanecem sob suas próprias licenças, listadas em `04_DOCUMENTACAO/engenharia/SBOM-E-DEPENDENCIAS.md` e, no License Manager, em seu `THIRD_PARTY_NOTICES.md`.

## 7. Garantias e limitações

7.1. Na máxima extensão permitida pela lei, o Software é fornecido "no estado em que se encontra", sem garantia de adequação a finalidade específica, ausência de erros ou compatibilidade com todos os aplicativos/ambientes. Compatibilidade testada e limitações estão declaradas na documentação; ambientes não testados não são garantidos.

7.2. Na máxima extensão permitida pela lei, a Korvetlia não responde por lucros cessantes, perda de dados sem backup, danos indiretos, decisões de negócio ou obrigações fiscais/trabalhistas do LICENCIADO, salvo dolo ou culpa grave e ressalvados os direitos inderrogáveis do consumidor.

7.3. A proteção de planilha e o licenciamento offline são mecanismos técnicos de limitação/dissuasão, não criptografia absoluta nem DRM robusto; o LICENCIADO reconhece os limites descritos em `SEGURANCA-E-PRIVACIDADE.md` e `LIMITES-DO-LICENCIAMENTO.md`.

## 8. Suspensão, revogação e rescisão

8.1. A Korvetlia pode suspender/revogar a licença em caso de inadimplência, violação deste EULA/Contrato, uso indevido ou fraude, conforme contrato e após notificação quando cabível, sem prejuízo de perdas e danos.

8.2. Por limitação offline, suspensão/revogação não se propaga automaticamente a instalações sem conexão; passa a valer quando nova licença/lista assinada é importada ou o arquivo é reemitido.

8.3. Após rescisão, o LICENCIADO deve cessar o uso e remover cópias não autorizadas, podendo manter backup para fins de auditoria/obrigação legal e exportar seus dados nos formatos suportados (ver `04_DOCUMENTACAO/juridico/ENCERRAMENTO-E-RECUPERACAO.md`).

## 9. Vigência e alterações

9.1. Este EULA vigora enquanto durar a licença. Alterações serão aplicadas a novas versões/contratos; versões já licenciadas permanecem regidas pelos termos vigentes na aquisição, salvo obrigação legal.

9.2. A invalidade de uma cláusula não afeta as demais.

## 10. Lei aplicável e foro

10.1. Aplica-se a legislação brasileira. Fica eleito o foro do domicílio do LICENCIADO consumidor quando aplicável, ou o foro previsto no contrato comercial (`[PREENCHER — FORO CONTRATUAL]`), na forma da lei.

## 11. Contato

**jonathandebritolabs@gmail.com**

*Minuta proprietária — submeta à revisão jurídica profissional antes de uso em escala.*
