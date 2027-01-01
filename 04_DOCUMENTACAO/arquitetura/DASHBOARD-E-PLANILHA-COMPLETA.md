# Dashboard 0.3.0 e planilha completa — arquitetura, ativação por serial e interoperabilidade

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

> Documento de referência da implementação do Prompt Mestre (Dashboard + planilha completa + ativação por serial). A versão comercial `v1.0.0` permanece congelada em `05_VERSOES_COMERCIAIS/v1.0.0/`.

## 1. Componentes

| Componente | Local | Função |
|---|---|---|
| Dashboard (runtime local) | `apps/korvetlia-suite-dashboard/src-tauri` | Servidor HTTP `127.0.0.1` em Rust + SQLite + UI React/Vite embutida; sem shell Tauri compilado nesta build |
| Frontend | `apps/korvetlia-suite-dashboard/frontend` | React 18 + TypeScript strict + Vite; páginas Dashboard, Dados, Calculadoras, Templates, Kits, Execuções, Minha Licença/Ativação, Exportar/Importar planilha, Backup, Atualizações, Documentos, Ajuda, Configurações, Auditoria |
| Template de exportação | `shared/dashboard/templates/KORVETLIA-SUITE-COMPLETO.xlsx` | 139 abas (121 oficiais + 18 biblioteca/operações/parâmetros/saldos), 25 gráficos, fórmulas/validações/estilos; painel LICENCA atualizado |
| Mapeamento | `shared/dashboard/workbook_mapping.json` | 56 entidades → 68 abas, colunas em letras, linha inicial 5, capacidades/filtros |
| Keyring público de produção | `shared/dashboard/kva-keyring.json` | Keyring público 0.6.0: `key_995abcc12b90699f` ACTIVE, `key_e4b04fd4247805e9` REVOKED, `key_3214d5173b4664b9` RETIRED histórica e `key_0d4fd685edbeda4f` RETIRED histórica; privada somente no banco operacional do LM (`~/.local/share/korvetlia/license-manager/`, cifrada) |
| License Manager | repositório privado `korvetlia-suite-license-manager` | Emissão de KVS2/KVR/KVA/KRL, Ed25519, clientes, licenças, cota de instalações, auditoria, backup `.uolbackup` |
| Planilha oficial v1.0.0 | `05_VERSOES_COMERCIAIS/v1.0.0/` | Congelada e intocada; 121 abas; base do template derivado |

## 2. Ativação por serial textual (regra vinculante)

1. O Dashboard inicia no gate **Ativar Korvetlia Suite** quando `GET /api/license/status` não retorna `valid=true`.
2. O Computer ID é calculado por `fingerprint.rs` (`uol-hw-v1`, SHA-256, sem IP/MAC) e exibido copiável.
3. O License Manager emite o serial comercial KVS2 assinado pela chave ativa, importa a solicitação KVR assinada pela instalação, valida licença/cota e emite a autorização KVA individual assinada com Ed25519 (limite finito e configurável de instalações; padrão 1, 1 a 100), registrando auditoria; o Dashboard valida a KVA offline com o keyring público embutido. O Computer ID é identificação local e a chave privada nunca sai do License Manager.
4. `POST /api/license/activate-serial` valida formato, canonicidade, Ed25519, `key_id`, produto, dispositivo, `PERPETUAL`, `ACTIVE`, `expires_at` nulo e componentes; grava `license/activation.json` (`0600` no Unix) e retorna o status.
5. `GET /api/license/status` revalida o serial offline a cada consulta e alimenta **Minha Licença**: Produto, Status, Titular, Número, Modalidade Vitalícia, Expiração sem expiração, Pagamento único, Atualizações vitalícias gratuitas, Componentes, Computador autorizado, Data de ativação, versões, `key_id` e ID de ativação.
6. Fallback legado: se não há ativação local, consulta `uol-agent` (env/PATH) e aceita `ACTIVE` como compatibilidade; sem agente, fica não ativado (gate). Não há importação de `.uolreq`/`.uollic` no fluxo do cliente.

## 3. Exportação da planilha completa

- Rota: `POST /api/export/workbook` com `{format: "xlsx"|"ods", data_mode: "with_data"|"empty"}`; exige licença ativa (403 `LICENSE_REQUIRED` caso contrário).
- **XLSX:** abre o template OOXML como ZIP, localiza as abas pelo `workbook.xml`/rels e injeta células apenas nas referências mapeadas, preservando o restante do XML (fórmulas, gráficos, estilos). Datas são gravadas como serial Excel mantendo o estilo `DD/MM/AAAA`; textos são escapados em `inlineStr`.
- **ODS:** converte o XLSX preenchido com `soffice --headless --convert-to ods` (LibreOffice local). Sem LibreOffice, retorna 503 com orientação; não há renomeação de extensão.
- **Modos:** com dados (registros reais das 38 entidades mapeadas) ou vazia (mesma estrutura sem negócio). A planilha exportada funciona offline, sem Dashboard e sem segunda ativação/serial/expiração.
- **Qualidade:** teste Rust verifica 139 abas, gráficos, fórmulas, ausência de dados no modo vazio, datas reais e reabertura do ODS pelo LibreOffice convertendo de volta para XLSX.

## 4. Importação controlada

- Rotas: `POST /api/workbook/import/preview` e `/apply` (gate de licença; corpo até 32 MiB; `file_base64`).
- Leitura com `calamine` 0.41 (`dates`), nas abas/colunas de `workbook_mapping.json`.
- Pré-visualização executada em transação com rollback: relata criações, atualizações, sem alteração, erros por linha/ID, duplicidades na planilha e avisos.
- Aplicação exige `confirm: true`, `preview.ok`, cria backup automático (`pre-import-planilha`) e grava em transação única; nunca exclui registros; atualiza somente campos alterados; retorna relatório por entidade e `backup_id`.

## 5. Limitações conhecidas (não alegar paridade total)

- 56 de 56 entidades mapeadas (68 abas); `settings`/`stock_balances` usam abas dedicadas e `settlements` vai para recebimentos/pagamentos.
- Paridade funcional parcial em detalhes de fórmulas da planilha (reversão/edição de itens já sincronizados, ajuste automático de inventário, baixa de produção, rateios fiscais finos, DRE completo). Módulos de produção, fiscal, pessoas, cotações, depósitos, inventário, caixa/transferências/orçamento e dashboards de produção/administração foram adicionados com CRUD e derivações; ver `docs/desktop-mobile/PARITY_GAPS.md`.
- ODS depende de LibreOffice; Excel Desktop/OnlyOffice/WPS/mobile não homologados.
- Builds mobile Android/iOS, assinaturas comerciais, atualizador com rede e releases públicas permanecem pendentes; o shell Tauri 2 e o workflow desktop estão em homologação no CI.
