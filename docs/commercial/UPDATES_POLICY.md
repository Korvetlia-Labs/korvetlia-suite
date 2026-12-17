# Política de atualizações — rascunho para aprovação do proprietário

Documento de trabalho. **A política comercial de atualizações ainda não foi
decidida pelo proprietário.** O que está registrado aqui é apenas a
distinção técnica entre direito de uso e direito a atualizações, que precisa
constar dos termos comerciais finais.

## Distinção obrigatória

- **Licença de uso**: perpétua e vitalícia. O aplicativo ativado continua
  funcionando indefinidamente, offline, sem mensalidade, anuidade ou
  renovação, na versão adquirida.
- **Atualizações**: **não** são perpétuas por consequência da licença de uso.
  O direito a novas versões depende de política comercial própria, a ser
  definida pelo proprietário (ex.: atualizações incluídas por um período;
  atualizações apenas corretivas; ou política de atualização gratuita sem
  prazo). Nada disso está decidido.

## O que já está implementado tecnicamente

- A licença `.lic` tem `license_type` (`perpetual` ou `temporary`) e
  `maintenance_until` separado. `maintenance_until` **não bloqueia o uso**:
  apenas sinaliza manutenção vencida (`MANUTENCAO_VENCIDA` continua válida).
- Atualizar o aplicativo (instalar nova versão por cima) não apaga o banco
  de dados nem a licença/identidade: a ativação persiste no diretório de
  dados (`license.lic` + identidade no armazenamento seguro do sistema).
- Compatibilidade de licenças entre versões: o formato v2 é estável e
  `TRUSTED_KEYS` mantém as chaves antigas (`status: retired` continua
  verificando licenças já emitidas).

## Pontos que dependem do proprietário (antes da v1.0.0)

1. Definir se a compra inclui atualizações e por qual período.
2. Definir se atualizações corretivas de segurança são sempre gratuitas.
3. Definir preço/canal para atualizações fora da política.
4. Registrar a decisão em `docs/commercial/COMMERCIAL_DECISIONS.md`
   (o portão de produção exige o registro de aprovação).

Até que essa política exista formalmente, o produto **não deve prometer**
"atualizações vitalícias": a promessa aprovada é apenas de **uso vitalício**
da versão adquirida.
