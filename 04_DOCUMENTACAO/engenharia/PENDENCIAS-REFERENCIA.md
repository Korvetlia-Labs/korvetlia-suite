# PENDÊNCIAS DE REFERÊNCIA — KORVETLIA SUITE / UOL

**Data:** 29/12/2026  
**Versão:** 1.0.0

## 1. Especificação UOL externa ausente

O prompt mestre determina a leitura da referência obrigatória:

`00_REFERENCIAS/LICENCIAMENTO/UOL-ESPECIFICACAO-REFERENCIA.txt`

**Estado:** o arquivo **não foi fornecido** no ambiente de desenvolvimento (nem em `$HOME/Documentos/Korvetlia Suite`, nem nos três repositórios, nem em anexos do prompt). Foram encontrados apenas os arquivos de identidade visual e o documento `.odt` contendo o próprio prompt.

**Providência adotada:**
1. A ausência foi registrada (este documento) e nenhum arquivo fictício com o nome da referência foi criado.
2. Os requisitos explícitos do prompt sobre o UOL foram consolidados em `00_REFERENCIAS/LICENCIAMENTO/UOL-CONTRATO-TECNICO.md` (e `docs/UOL-PROTOCOLO.md` no License Manager), servindo como contrato técnico vinculante para esta versão: Ed25519, SHA-256, canonicalização, `key_id`, formatos `.uolreq/.uollic/.uolstate/.uolbackup/.uolreport`, estados, fingerprint `uol-hw-v1`, CLI do Agent, SQLite administrativo, backup criptografado, política histórica um produto/um dispositivo/uma ativação, posteriormente substituída pela regra vigente de licença única do titular para todos os dispositivos/plataformas respeitado o limite finito e configurável de instalações autorizadas por licença (KVA individual por instalação) (`uol-any-device-v1`; legado `uol-hw-v1` aceito sem bloqueio).
3. A implementação (Rust) e os testes automatizados (124 testes) seguem esse contrato consolidado. **Não há alegação de conformidade com um documento externo que não foi disponibilizado.**
4. Quando a especificação oficial for fornecida, o contrato consolidado deve ser confrontado item a item e eventuais divergências corrigidas em nova versão (ex.: v1.0.1/v1.1.0), sem alterar a v1.0.0 congelada.

## 2. Outras referências e limitações do ambiente

| Item | Estado | Impacto |
|---|---|---|
| Microsoft Excel Desktop | Ausente no ambiente Linux | Teste prático não executado; compatibilidade projetada/documentada |
| OnlyOffice / WPS / Excel Mobile / Google Sheets | Ausentes | Não testados; matriz de compatibilidade declara limitações |
| Node.js / WebKitGTK dev headers | Ausentes | Tauri não compilado; License Manager entregue como binário Rust + UI web local (fronteira Tauri-ready documentada) |
| LibreOffice Basic / Excel VBA runtime | Não executados | Adaptadores revisados por inspeção; Agent/CLI testado no repo do License Manager |
| Chave pública de produção UOL | Não gerada nesta sessão | Pacote cliente usa `--keyring` (dev/testes); procedimento de geração segura documentado no License Manager; nenhuma chave privada foi embarcada |
| Revisão jurídica profissional | Não realizada | Documentos legais (EULA, termos, privacidade, licença proprietária, política comercial) são minutas identificadas como sujeitas a revisão |
| Domínio oficial do site | Não fornecido | Website não cria `sitemap.xml`/canonical com domínio inventado; pendência registrada no repo do website |

## 3. Itens deliberadamente não fabricados

- Não foram inventados CNPJ, razão social, endereço comercial, preços, números de clientes, depoimentos, certificações, prazos de SLA garantidos ou domínio.
- O contato usado é exclusivamente o oficial fornecido: **jonathandebritolabs@gmail.com**.
