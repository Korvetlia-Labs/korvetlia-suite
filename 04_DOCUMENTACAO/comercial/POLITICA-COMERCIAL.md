# POLÍTICA COMERCIAL — KORVETLIA SUITE

**Estado do documento:** MINUTA PARA REVISÃO JURÍDICA · PENDENTE DE DADOS CADASTRAIS  
**Versão:** 0.2 (Prompt Zero) · **Data:** 29/12/2026  
**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

> Documento comercial informativo. Preços, prazos e condições específicas somente valem quando formalizados em proposta/contrato aceito. Não há preços públicos, planos ou tabela definidos nesta versão.
>
> **Licenciamento e condições comerciais definidos mediante negociação. Solicite uma proposta comercial.**

## 1. Modelo de comercialização

- Software **proprietário** (não é software livre/open source). A aquisição concede licença de uso conforme o EULA e o Contrato-base, não transferência de titularidade do código, marca ou documentação.
- Modelo inicial de licença: **uma licença = um produto = um Dispositivo = uma ativação**; perpétua por padrão, com modalidade temporária opcional definida na emissão.
- **Licença compartilhada entre interfaces:** a licença é do produto `korvetlia-suite` e abrange as interfaces (planilhas XLSX/ODS, CLI, Dashboard desktop/mobile) no Dispositivo licenciado, com mesma identidade de fabricante UOL, mesmo mecanismo UOL e mesmo histórico; não há nova compra nem nova licença por interface.
- Quantidade de Dispositivos/usuários, licenças adicionais, multiusuário, dispositivos extras, suporte, atualizações e condições especiais são definidos caso a caso em proposta.
- Distribuição em formatos `.xlsx` e `.ods` acompanhados de documentação, CLI de intercâmbio e integrações de licenciamento aplicáveis; o Dashboard é distribuído conforme builds/releases oficiais disponíveis à época da contratação.
- O **Korvetlia Suite License Manager**, bancos administrativos e chaves privadas **não** são vendidos/distribuídos ao cliente final.

## 2. Escopo entregue ao cliente

- Arquivos oficiais Excel e LibreOffice da versão comercial contratada (ex.: `v1.0.0`).
- Documentação (README, manual, guia rápido, dicionário, fórmulas, compatibilidade, licenciamento, segurança, termos, EULA).
- Pacote de integração de licenciamento aplicável ao ambiente suportado (adaptadores, UOL Agent quando previsto em contrato) e informações de ativação.
- Suporte conforme política de suporte vigente e proposta.
- Itens opcionais contratados (ex.: treinamento, customização, migração assistida).

## 3. O que não está incluído (salvo contratação específica)

- Desenvolvimento de módulos/planilhas personalizados, integrações com sistemas de terceiros, migração/limpeza de dados, treinamento presencial, suporte a ambientes não homologados.
- Licença de Microsoft Excel, LibreOffice, sistema operacional, SDKs ou qualquer software de terceiros (o cliente deve obter/possuir licenças próprias; LibreOffice é gratuito e não é redistribuído pelo produto).
- Serviços contábeis, jurídicos ou tributários; o produto é ferramenta de gestão e suas estimativas fiscais/trabalhistas exigem validação profissional.
- Acesso ao License Manager, bancos administrativos ou chaves privadas.

## 4. Licenciamento e ativação

- A ativação é offline via UOL Agent; o cliente envia a solicitação `.uolreq` e recebe a licença `.uollic` após análise/aprovação.
- Substituição de Dispositivo não é automática: depende de análise e aprovação do suporte, com registro; condições de custo, se houver, constam da proposta.
- Suspensão/revogação podem ocorrer por inadimplência, violação do EULA/Contrato ou uso indevido, conforme contrato.
- Limitações de ambientes não suportados (mobile sem pacote oficial, OnlyOffice, WPS, planilhas sem macros/agente) estão descritas em `../licenciamento/LICENCIAMENTO.md` e `../licenciamento/LIMITES-DO-LICENCIAMENTO.md`.
- Em mobile, a identificação do Dispositivo é app-scoped, sem IMEI/identificador privado, preservada a política de um Dispositivo por licença/ativação.

## 5. Preços e pagamento

- **Não há preço público, plano, tabela ou condição comercial fixa.** Preços e condições são definidos em proposta comercial individualizada.
- **Licenciamento e condições comerciais definidos mediante negociação. Solicite uma proposta comercial.**
- Condições de pagamento, reajuste, impostos, multa/juros e nota fiscal seguem a proposta/contrato e a legislação aplicável.
- Não há cobrança recorrente obrigatória de assinatura para a licença perpétua, salvo serviços opcionais contratados (ex.: suporte estendido, atualizações, customizações).

## 6. Atualizações e versões

- Cada versão comercial é congelada em `05_VERSOES_COMERCIAIS/vX.Y.Z/` e não é alterada retroativamente.
- Correções/novas funcionalidades geram novas versões; a política de acesso a atualizações (incluídas ou não) deve constar na proposta.
- O cliente é responsável por manter backups antes de atualizar; versões anteriores permanecem disponíveis conforme contrato.
- Atualizações usam canais oficiais (GitHub Releases para desktop/Android; canal Apple a definir para iOS/iPadOS), com manifesto assinado e verificação de integridade; não há instalação silenciosa.

## 7. Garantia e limitação de responsabilidade (resumo — ver EULA)

- O produto é fornecido conforme o EULA/Contrato; não há garantia de adequação a finalidade específica além do descrito na documentação, ressalvados os direitos inderrogáveis do consumidor.
- O produto é ferramenta gerencial; decisões de negócio, obrigações fiscais/trabalhistas e dados inseridos são de responsabilidade do usuário.
- Limitações de compatibilidade e testes estão declaradas de forma transparente em `../compatibilidade/COMPATIBILIDADE.md`.

## 8. Propriedade intelectual e dados

- Código, marca, identidade visual, documentação, templates, kits e arquitetura do Korvetlia Suite são de titularidade declarada da Korvetlia.
- É proibida a revenda, sublicenciamento, redistribuição ou remoção de avisos proprietários sem autorização escrita.
- Terceiros: openpyxl/et_xmlfile (MIT) no gerador; demais licenças listadas em `../engenharia/SBOM-E-DEPENDENCIAS.md`.
- O cliente é controlador dos dados que insere no produto local; dados de contato/licenciamento seguem a Política de Privacidade (`../privacidade/POLITICA-DE-PRIVACIDADE.md`).

## 9. Documentos comerciais e jurídicos aplicáveis

- `CONDICOES-GERAIS.md`, `MODELO-PROPOSTA-COMERCIAL.md`, `MODELO-ORCAMENTO.md`, `MODELO-PEDIDO-CONTRATACAO.md`, `TERMO-DE-ACEITE.md`, `TERMO-DE-LICENCIAMENTO.md`, `PROCEDIMENTO-DE-NEGOCIACAO.md`, `POLITICA-DE-SUPORTE-E-ATUALIZACOES.md`, `SUPORTE.md`, `TERMOS-DE-USO.md`.
- Jurídico: `../juridico/`; Propriedade intelectual: `../propriedade_intelectual/`; Privacidade: `../privacidade/`; Índice central: `../INDICE-DE-DOCUMENTOS.md`.

## 10. Contato comercial

**jonathandebritolabs@gmail.com** — assuntos comerciais, propostas, licenciamento e suporte.

*Documento informativo, sujeito a revisão jurídica profissional e à formalização em contrato/proposta. Nenhum dado cadastral, preço ou condição comercial foi inventado.*
