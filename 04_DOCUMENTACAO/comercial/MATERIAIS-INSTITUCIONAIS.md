# MATERIAIS INSTITUCIONAIS — TEXTOS-BASE APROVÁVEIS

**Estado do documento:** RASCUNHO INSTITUCIONAL (revisão editorial e jurídica pendente) · **Versão:** 0.1 (Prompt Zero) · **Data:** 29/12/2026  
**Marca:** Korvetlia · **Produto:** KORVETLIA SUITE · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.  
**Contato:** jonathandebritolabs@gmail.com

> Todos os textos abaixo usam apenas fatos verificáveis do projeto. Não incluir CNPJ, endereço, preços, planos, prazos de teste, clientes, depoimentos, certificações ou registro de marca/software.

## 1. Descrição curta (boilerplate — ~30 palavras)

**KORVETLIA SUITE** é um software proprietário de gestão empresarial integrada, offline first, com planilhas XLSX/ODS (CRM, ERP, financeiro, estoque, dashboards e calculadoras) e aplicativo Dashboard em evolução. Licenciamento por proposta comercial.

## 2. Descrição média (~80 palavras)

O **KORVETLIA SUITE** reúne, em um único produto proprietário e offline first, um workbook para Excel e LibreOffice com mais de 120 abas — incluindo CRM, comercial, estoque, financeiro, dashboards, relatórios e 45 calculadoras — uma CLI de intercâmbio de dados e o aplicativo **Korvetlia Suite Dashboard** (desktop e mobile, em desenvolvimento). O licenciamento é offline (UOL), vinculado ao produto e ao dispositivo, e compartilhado entre as interfaces. Licenciamento e condições comerciais definidos mediante negociação. Solicite uma proposta comercial.

## 3. Descrição longa (para apresentações)

O Korvetlia Suite foi concebido para pequenas e médias operações que precisam de controle gerencial sem depender de internet ou de servidores de terceiros. A versão comercial v1.0.0 entrega:

- **Workbook oficial** em `.xlsx` e `.ods` (121 abas, ~300 mil fórmulas, 25 gráficos), com módulos de cadastros, CRM, comercial, compras, estoque, financeiro, serviços, projetos, equipe, documentos, dashboards, relatórios e 45 calculadoras.
- **CLI de intercâmbio** com 14 modelos CSV, importação validada, exportação CSV/JSON/XLSX/ODS/PDF e backup em ZIP com SHA-256.
- **Licenciamento offline UOL** com solicitação `.uolreq`, licença `.uollic` assinada (Ed25519) e ativação local pelo UOL Agent; o License Manager é administrativo, privado e não é distribuído ao cliente.
- **Documentação** de instalação, operação, fórmulas, compatibilidade, licenciamento e segurança.
- **Aplicativo Dashboard** (desktop/mobile) em desenvolvimento no repositório do produto, com banco SQLite local, biblioteca de templates e kits operacionais; a disponibilidade de binários depende de builds e releases oficiais por plataforma.

**Limites declarados:** é ferramenta gerencial; não emite documentos fiscais, não transmite declarações e não substitui contabilidade, folha de pagamento ou assessoria jurídica/trabalhista. Compatibilidade testada com LibreOffice e recálculo XLSX; Excel Desktop não foi executado nos testes deste ambiente.

## 4. Assinatura de e-mail

```
Korvetlia — KORVETLIA SUITE
Gestão empresarial integrada, offline first.
jonathandebritolabs@gmail.com
Licenciamento e condições comerciais definidos mediante negociação. Solicite uma proposta comercial.
PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.
```

## 5. One-pager (tópicos para PDF/folha)

- **O que é:** software proprietário de gestão empresarial integrada (planilhas + Dashboard).
- **Módulos:** cadastros, CRM, comercial, compras, estoque, financeiro, serviços, projetos, equipe, documentos, dashboards, relatórios, calculadoras, templates e kits.
- **Diferenciais verificáveis:** local-first, sem telemetria, 121 abas no workbook, 45 calculadoras, licença offline, uma licença compartilhada entre interfaces.
- **Requisitos:** Excel/LibreOffice compatíveis para o workbook; desktop conforme builds oficiais; mobile conforme disponibilidade por plataforma.
- **Licenciamento:** definido por proposta individual; uma licença = um produto = um dispositivo = uma ativação; substituição de dispositivo mediante análise.
- **Contato:** jonathandebritolabs@gmail.com.
- **Limitações:** produto gerencial, não fiscal/contábil; sem garantia de resultado; suporte a ambientes não testados não incluído.

## 6. FAQ institucional (respostas curtas)

1. **O que é o Korvetlia Suite?** Software proprietário de gestão empresarial integrada com planilhas e Dashboard local.
2. **É open source?** Não. É proprietário; repositórios públicos não alteram a licença.
3. **Funciona offline?** Sim, o workbook e o Dashboard operam localmente; a ativação é offline. Atualizações usam a rede quando o usuário opta por verificar.
4. **Quanto custa?** Licenciamento e condições comerciais definidos mediante negociação. Solicite uma proposta comercial.
5. **Preciso de licença separada para planilha e aplicativo?** Não; a licença é do produto e abrange as interfaces no dispositivo licenciado.
6. **Onde ficam meus dados?** No seu computador/arquivo local; não há telemetria.
7. **O que não está incluído?** License Manager, softwares de terceiros, consultoria contábil/trabalhista e ambientes não homologados.
8. **Como contratar?** Envie e-mail para jonathandebritolabs@gmail.com solicitando proposta.

## 7. Modelo de e-mail de resposta inicial a propostas

> Assunto: Proposta — KORVETLIA SUITE
>
> Olá, [NOME]. Obrigado pelo interesse. O Korvetlia Suite é licenciado por proposta individualizada, conforme o contexto da sua operação. **Licenciamento e condições comerciais definidos mediante negociação. Solicite uma proposta comercial.** Para preparar a proposta, poderia informar: (1) empresa/atividade; (2) módulos de interesse; (3) quantidade estimada de computadores/usuários; (4) se usa Excel ou LibreOffice; (5) necessidade de suporte/treinamento. Atenciosamente, Korvetlia — jonathandebritolabs@gmail.com.

## 8. Modelo de nota de versão (release)

```
KORVETLIA SUITE — Versão X.Y.Z (componente: <desktop|android|ios|workbook-xlsx|workbook-ods|uol-agent|uol-protocol|license-manager>)
Data: DD/MM/AAAA
- Nova funcionalidade: ...
- Correção: ...
- Compatibilidade: ...
- Migração/backup: ...
- Limitações conhecidas: ...
```
Nunca publicar notas com dados pessoais, segredos, vulnerabilidades exploráveis antes da correção ou promessas não verificadas.

*Rascunho institucional; validar fatos com a documentação técnica antes de publicar.*
