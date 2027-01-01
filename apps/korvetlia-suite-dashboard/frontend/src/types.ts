export type FieldType =
  | 'id' | 'text' | 'textarea' | 'select' | 'number' | 'integer' | 'percent' | 'money'
  | 'date' | 'datetime' | 'boolean' | 'ref' | 'json';

export interface FieldDef {
  key: string;
  label: string;
  type: FieldType;
  required?: boolean;
  readonly?: boolean;
  computed?: boolean;
  auto?: boolean;
  unique?: boolean;
  options?: string[] | null;
  suggest?: string[] | null;
  ref?: string | null;
  ref_label?: string | null;
  default?: unknown;
  help?: string | null;
  format?: string | null;
  min?: number | null;
  max?: number | null;
}

export interface EntityDef {
  label: string;
  table?: string | null;
  module: string;
  virtual?: boolean;
  readonly?: boolean;
  prefix?: string | null;
  id_label?: string | null;
  id_editable?: boolean;
  fields: FieldDef[];
  computed?: FieldDef[];
  default_order?: string | null;
  help?: string | null;
  managed?: boolean;
}

export interface ModuleDef {
  id: string;
  label: string;
  entities: { name: string }[];
}

export interface MetaResponse {
  product: string;
  product_id: string;
  app_version: string;
  schema_version: string;
  modules: ModuleDef[];
  entities: Record<string, EntityDef>;
  supported_calculators: number;
}

export type Rec = Record<string, unknown> & { id: string };

export interface ListResponse {
  items: Rec[];
  total: number;
  limit: number;
  offset: number;
}

export interface OptionItem { id: string; label: string }

export interface CalcInputDef {
  key: string; label: string; unit?: string | null; default?: unknown; fmt?: string | null;
  desc?: string | null; min?: number | null; max?: number | null; example?: string | null;
}

export interface CalcOutputDef {
  key: string; label: string; unit?: string | null; fmt?: string | null; formula_text?: string | null;
  desc?: string | null; bold?: boolean;
}

export interface CalculatorMeta {
  code: string; title: string; category: string; objective?: string | null; sheet?: string | null;
  inputs: CalcInputDef[]; outputs: CalcOutputDef[]; example?: string | null; warnings: string[];
}

export interface CalcValue { key: string; label: string; value: unknown; unit?: string | null; fmt?: string | null; desc?: string | null; formula_text?: string | null; bold?: boolean }

export interface CalcResult {
  code: string; title: string; category: string; objective?: string | null; sheet?: string | null;
  inputs: CalcValue[]; outputs: CalcValue[]; memory: CalcValue[]; interpretation?: string | null;
  example?: string | null; warnings: string[];
}

export interface TemplateRecord extends Rec {
  codigo: string; nome: string; categoria: string; segmento: string; descricao?: string | null;
  conteudo_json: TemplateContent; instrucoes?: string | null; versao: string; changelog?: string | null;
  dependencias_json?: unknown; builtin: boolean; ativo: boolean;
}

export interface TemplateSection {
  id: string; titulo: string; conteudo: string;
  campos?: { key: string; label: string; tipo?: string; obrigatorio?: boolean; valor?: unknown; personalizado?: boolean }[];
  personalizado?: boolean;
}

export interface TemplateContent {
  escopo?: string;
  secoes?: TemplateSection[];
  checklist_implantacao?: string[];
}

export interface TemplateInstance extends Rec {
  id_template: string; id_cliente?: string | null; nome_personalizado: string;
  conteudo_json: TemplateContent; conteudo_efetivo: TemplateContent;
  personalizacoes_json: { campos?: Record<string, unknown>; secoes?: Record<string, string>; escopo?: string };
  versao_template_origem?: string | null; status: string; template_nome?: string | null;
  template_versao_atual?: string | null; atualizacao_disponivel?: boolean; cliente_nome?: string | null;
  total_personalizacoes?: number; updated_at?: string | null; created_at?: string | null;
}

export interface KitComponentView {
  id: string; tipo: string; entidade: string; titulo: string; descricao?: string | null; categoria?: string | null;
  objetivo?: string | null; publico?: string | null; canal?: string | null; assunto?: string | null; corpo?: string | null;
  conteudo?: string | null; horizonte?: string | null; versao?: string | null;
  schema_json?: { key: string; label: string; type?: string; required?: boolean; options?: string[] }[] | null;
  etapas_json?: { nome: string; prazo_dias?: number; descricao?: string; canal?: string }[] | null;
  itens_json?: Record<string, unknown>[] | null;
  itens?: { id: string; ordem: number; titulo: string; descricao?: string | null; obrigatorio: boolean; prazo_dias?: number | null }[];
}

export interface KitComponent extends Rec {
  id_kit: string; ordem: number; tipo: string; id_componente: string; titulo: string; titulo_componente?: string | null;
  obrigatorio: boolean; prazo_dias?: number | null; instrucoes?: string | null; componente: KitComponentView | null;
}

export interface Kit extends Rec {
  codigo: string; nome: string; categoria?: string | null; segmento?: string | null; descricao?: string | null;
  objetivo?: string | null; versao: string; status: string; builtin: boolean; changelog?: string | null;
  total_componentes?: number; componentes?: KitComponent[];
}

export interface ExecutionCheck {
  id: string; id_checklist_item: string; ordem: number; titulo: string; descricao?: string | null;
  obrigatorio: boolean; concluido: boolean; evidencia?: string | null; data_conclusao?: string | null;
}

export interface ExecutionItem {
  id: string; id_execution: string; id_kit_component?: string | null; ordem: number; tipo: string; id_componente: string;
  titulo: string; instrucoes?: string | null; obrigatorio: boolean; prazo_dias?: number | null; prazo_data?: string | null;
  atrasado: boolean; status: string; data_conclusao?: string | null; evidencia?: string | null; observacao?: string | null;
  id_form_response?: string | null; checks: ExecutionCheck[];
  resposta_form?: { id: string; respondente?: string; data_resposta?: string; status?: string; respostas?: Record<string, unknown> } | null;
  snapshot?: KitComponentView | null;
}

export interface Execution extends Rec {
  id_kit: string; id_cliente?: string | null; id_projeto?: string | null; nome: string; responsavel?: string | null;
  status: string; data_inicio: string; prazo?: string | null; data_conclusao?: string | null; resumo?: string | null;
  progresso_percentual: number; total_itens: number; itens_concluidos: number; atrasada: boolean;
  id_kit_nome?: string | null; kit_versao?: string | null; id_cliente_nome?: string | null; id_projeto_nome?: string | null;
  itens?: ExecutionItem[]; obrigatorios_total?: number; obrigatorios_concluidos?: number; pode_concluir?: boolean;
}

export interface DashboardData {
  data_referencia: string;
  kpis: {
    vendas: { pedidos: number; receita_bruta: number; descontos: number; receita_liquida: number; custo_total: number; lucro_bruto: number; margem_bruta: number; ticket_medio: number };
    receber: { total: number; liquidado: number; em_aberto: number; vencido: number; a_vencer: number; inadimplencia_pct: number; titulos_vencidos: number };
    pagar: { total: number; liquidado: number; em_aberto: number; vencido: number; a_vencer: number };
    caixa: { saldo_inicial: number; saldo_atual: number; contas: { id: string; nome: string; tipo: string; saldo_inicial: number; saldo_atual: number }[] };
    estoque: { valor_custo: number; itens: number; abaixo_minimo: number; sem_estoque: number };
    crm: { total_leads: number; leads_abertos: number; convertidos: number; taxa_conversao: number; pipeline_potencial: number; pipeline_ponderado: number; clientes_ativos: number };
    compras: { total: number; valor: number; recebidas: number; valor_recebido: number };
    operacoes: { os_abertas: number; os_atrasadas: number; projetos_ativos: number; tarefas_atrasadas: number };
    marketing: { campanhas: number; investimento: number; receita_atribuida: number; roi: number; leads_atribuidos: number };
    metas: { meta_faturamento_ano: number; receita_ano: number; atingimento_faturamento: number; meta_margem: number; margem_atual: number; margem_meta_atingida: boolean };
  };
  alertas: { titulos_vencidos: number; titulos_vencidos_valor: number; estoque_baixo: number; tarefas_atrasadas: number; os_atrasadas: number; documentos_vencidos: number };
  series: {
    vendas_mensais: { mes: string; receita: number; custos: number; lucro: number }[];
    financeiro_mensal: { mes: string; receber_previsto: number; receber_realizado: number; pagar_previsto: number; pagar_realizado: number }[];
    funil_crm: { estagio: string; qtd: number; valor_potencial: number; valor_ponderado: number }[];
    top_produtos: { descricao: string; quantidade: number; receita: number }[];
    despesas_categoria: { grupo: string; valor: number }[];
    estoque_status: { status: string; itens: number }[];
  };
  contas: { id: string; nome: string; tipo: string; saldo_inicial: number; saldo_atual: number }[];
  ultimos_pedidos: { id: string; data: string; cliente?: string | null; status: string; receita_liquida: number; lucro_bruto: number; margem_bruta: number }[];
  producao?: {
    ordens: number; abertas: number; atrasadas: number; planejada: number; produzida: number; perdas: number;
    rendimento: number; custo_total: number; boms: number; status: { status: string; qtd: number }[];
  };
  administrativo?: {
    funcionarios_ativos: number; folha_mensal: number; dias_ausencia: number; reembolsos_pendentes: number;
    obrigacoes_fiscais: number; obrigacoes_atrasadas: number; obrigacoes_pagas: number; obrigacoes_valor_estimado: number;
    documentos_fiscais: number; documentos_fiscais_valor: number; tributos_documentos: number;
    orcamento_previsto: number; orcamento_realizado: number; orcamento_atingimento: number;
  };
}

export interface LicenseStatus {
  mode: string; compat_mode?: boolean; agent_available: boolean; agent_path?: string | null; agent_source?: string | null;
  product_id: string; product_name: string; state: string; state_known?: boolean; valid: boolean;
  license_id?: string | null; holder_name?: string | null; holder_email?: string | null; expires_at?: string | null;
  key_id?: string | null; device_fingerprint?: string | null; message: string; checked_at: string;
  exit_code?: number | null; activated_by_app: boolean; limitations?: string[]; product_match?: boolean; raw_output?: string | null;
  license_type?: string | null; modality?: string | null; expiration_label?: string | null;
  payment_policy?: string | null; updates_policy?: string | null; features?: string[] | null; components?: string[] | null;
  issued_at?: string | null; issued_by?: string | null; activation_id?: string | null; activated_at?: string | null;
  activation_source?: string | null; serial_sha256?: string | null; serial_activation_supported?: boolean;
  has_local_activation?: boolean; device_code?: string | null; fingerprint_algorithm?: string | null;
  platform?: string | null; error_code?: string | null;
  authorization_id?: string | null; installation_id?: string | null; max_installations?: number | null;
  devices_policy?: string | null; license_scope?: string | null; device_binding?: boolean;
  kva_activation_supported?: boolean; hardware_tolerance_used?: boolean;
  revocation_list_loaded?: boolean; device_binding_algorithm?: string | null;
}

export interface KvrResponse {
  request_id: string; license_id: string; holder_name: string; holder_email: string;
  product_name: string; license_type: string; expires_at?: string | null; features: string[];
  max_installations: number; key_id: string; installation_id: string; device_fingerprint: string;
  platform: string; request: string; filename: string; instructions: string;
}

export interface KvaPreview {
  valid: boolean; authorization_id: string; license_id: string; product_id: string;
  product_name: string; holder_name: string; holder_email: string; license_type: string;
  modality: string; license_expires_at?: string | null; features: string[];
  max_installations: number; issued_at: string; issued_by: string; key_id: string;
  hardware_tolerance_used: boolean; ready_to_activate: boolean; message: string;
}

export interface InstallationInfo {
  ok: boolean; installation_id?: string | null; platform?: string; created_at?: string;
  public_key_sha256?: string; note?: string; code?: string; error?: string;
}

export interface DeviceInfo {
  ok: boolean; device_code?: string | null; device_fingerprint?: string | null;
  fingerprint_algorithm?: string; platform?: string; warnings?: string[]; error?: string;
}

export interface KeyringInfo {
  ok: boolean; source?: string; count: number; keys?: { key_id: string; status: string }[]; code?: string; error?: string;
}

export interface WorkbookInfo {
  available: boolean; template_sheets: number; mapped_entities: number; entities_in_app: number; mapped_sheets: number;
  library_sheets: string[]; formats: string[]; data_modes: string[]; ods_requires: string;
  independent: boolean; requires_second_activation: boolean; note: string;
}

export interface ImportEntityReport {
  entity: string; label?: string; creates: number; updates: number; unchanged: number; errors?: number;
}

export interface ImportPreview {
  ok: boolean; generated_at?: string; product_id?: string;
  totals: { creates: number; updates: number; unchanged: number; errors: number };
  entities: ImportEntityReport[];
  errors: { entity?: string; sheet?: string; row?: number; id?: string; message: string; details?: unknown }[];
  warnings?: string[];
  requires_confirmation?: boolean;
  note?: string;
}

export interface ImportApplied {
  ok: boolean; applied: boolean; generated_at?: string; product_id?: string;
  backup?: { id?: string; file?: string; size_bytes?: number };
  backup_id?: string | null;
  totals: { creates: number; updates: number; unchanged: number; errors: number };
  entities: ImportEntityReport[];
  warnings?: string[];
  note?: string;
}

export interface UpdatesStatus {
  current_version: string; product_id: string; mode: string; mode_source: string; supported_modes: string[];
  feed_configured: boolean; network_enabled: boolean; update_check_enabled: boolean; message: string;
  verification: { sha256: boolean; ed25519: boolean; public_key_id: string; public_key_source: string; note: string };
  target?: { platform: string; arch: string };
  pending: string[];
}

export interface UpdateCheck {
  result: string; available: boolean; current_version: string; latest_version?: string;
  channel?: string; published_at?: string; notes?: string; message?: string;
  artifact?: { platform: string; arch: string; url?: string | null; sha256: string; size: number } | null;
  manifest?: unknown; key_id?: string; public_key_source?: string; mode?: string;
}

export interface UpdateHistoryItem {
  id: string; at: string; event: string; version?: string; latest_version?: string; result?: string;
  current_version?: string; available?: boolean; sha256?: string; size?: number; backup_id?: string;
  filename?: string; previous_version?: string; restored_version?: string; from_version?: string;
}

export interface BackupItem {
  id: string; file: string; size_bytes: number; valid: boolean; encrypted?: boolean; integrity_checked?: boolean; error?: string | null;
  manifest?: {
    format?: string; version?: number; created_at?: string; label?: string | null; db_sha256?: string;
    size_bytes?: number; schema_version?: number; app_version?: string;
    tables?: Record<string, number>;
    encryption?: { alg?: string; kdf?: string; salt_b64?: string; nonce_b64?: string; m_cost_kib?: number; t_cost?: number; p_cost?: number } | null;
  } | null;
}

export interface ImportReport {
  entity: string; format: string; mode: string; total_rows: number; valid_rows: number; invalid_rows: number;
  errors: { row: number; errors: string[] }[]; dry_run: boolean; applied: boolean;
  would_create: number; would_update: number; created: number; updated: number;
  backup: { id?: string; file?: string } | null;
}
