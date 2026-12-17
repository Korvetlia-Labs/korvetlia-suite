# Checklist de revisão jurídica — EULA/LGPD (Korvetlia Suite)

Documento de apoio à revisão humana. **Não é parecer jurídico.** A
conformidade plena depende de validação por assessoria jurídica.

## Pontos a revisar no EULA.md

1. **Cláusula 2.1** (licença não exclusiva e intransferível): validar
   escopo, território e duração em face do Direito brasileiro.
2. **Cláusula 3.1** (proibição de redistribuição): confirmar enquadramento
   como licença de uso, não venda; verificar compatibilidade com o CDC.
3. **Cláusula 3.3** (engenharia reversa): confirmar que a limitação é
   compatível com o Art. 6º, §1º, III da Lei 9.609/98.
4. **Cláusula 5.2** ("como está"): verificar limitação de responsabilidade
   à luz do CDC (Art. 8º e 51, IV).
5. **Cláusula 6** (licenciamento): garantir que a descrição técnica não
   constitua promessa contratual de funcionalidade não implementada.
6. **Ausência de foro e lei aplicável**: definir foro e lei aplicável.
7. **Ausência de prazo de vigência e rescisão**: definir condições de
   rescisão e seus efeitos sobre os dados do licenciado.
8. **Ausência de cláusula de atualizações**: definir se atualizações são
   obrigatórias, opcionais ou pagas.

## Pontos a revisar no PRIVACY_POLICY.md

1. **Identificação do controlador**: o licenciado é controlador dos dados;
   o Korvetlia Labs pode ser operador em casos de suporte técnico. Definir
   responsabilidades.
2. **Base legal (Art. 7º LGPD)**: a política não cita base legal para
   tratamento. Definir (execução de contrato, legítimo interesse, etc.).
3. **Direitos do titular (Art. 18 LGPD)**: a política menciona exportação,
   mas não confirmação, correção, anonimização e portabilidade formais.
4. **Encarregado (DPO)**: definir canal de contato para o titular.
5. **Transferência internacional**: o produto é local-first, mas o site é
   hospedado no GitHub Pages (EUA). Verificar se isso configura
   transferência internacional de dados.
6. **Prazo de retenção**: a política não define prazo de retenção dos dados.
7. **Incidentes de segurança**: definir procedimento de notificação
   (Art. 48 LGPD).

## Pontos a revisar no LICENSE-COMMERCIAL.md

1. Confirmar se a licença comercial é por dispositivo, por usuário ou por
   empresa.
2. Definir política de reemissão, transferência e reembolso.
3. Definir se a manutenção (updates) é separada da licença de uso.

## Pontos a revisar no THIRD_PARTY_NOTICES.md

1. Confirmar que todas as dependências (Kivy MIT, openpyxl MIT,
   cryptography Apache-2.0/BSD) estão listadas com versões corretas.
2. Verificar se os binários do GStreamer (LGPL) exigem disponibilização
   do código-fonte quando distribuídos.

## Itens técnicos já implementados (suporte à conformidade)

- SQL parametrizado (sem injection)
- Minimização de dados (sem senhas, credenciais bancárias, cartões)
- Consentimento de contato como campo próprio
- Exportação completa sem dependência de licença
- Backup ZIP com checksums
- Sem telemetria/analytics/rastreamento
- Armazenamento local (SQLite, sem nuvem obrigatória)
- Armazenamento seguro de chaves (DPAPI/Credential Locker/Keychain/Secret Service)
- Proteção contra formula injection (CSV/planilhas)

## Ação necessária do proprietário

Encaminhar os documentos `EULA.md`, `PRIVACY_POLICY.md`,
`LICENSE-COMMERCIAL.md` e este checklist para assessoria jurídica.
Não publicar distribuição comercial até a revisão ser concluída.
