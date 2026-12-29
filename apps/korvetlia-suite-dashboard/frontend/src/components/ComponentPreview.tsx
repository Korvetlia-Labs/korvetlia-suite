import type { KitComponentView } from '../types';

const TYPE_ENTITY: Record<string, string> = {
  'Formulário': 'forms',
  'Checklist': 'checklists',
  'POP': 'procedures',
  'Briefing': 'briefings',
  'Mensagem': 'messages',
  'Jornada': 'journeys',
  'Plano de Ação': 'action_plans',
  'Manual': 'manuals',
};

export const COMPONENT_TYPES = Object.keys(TYPE_ENTITY);

export function componentEntityFor(tipo: string): string | null {
  return TYPE_ENTITY[tipo] ?? null;
}

/** Renderiza o conteúdo resolvido de um componente de kit (snapshot). */
export function ComponentPreview({ view }: { view: KitComponentView | null | undefined }) {
  if (!view) return <p className="muted">Conteúdo do componente indisponível.</p>;
  const etapas = view.etapas_json ?? [];
  const itensPlano = view.itens_json ?? [];
  const schema = view.schema_json ?? [];
  return (
    <div className="comp-preview">
      {view.descricao && <p>{view.descricao}</p>}
      {view.objetivo && <p><strong>Objetivo:</strong> {view.objetivo}</p>}
      {view.publico && <p><strong>Público-alvo:</strong> {view.publico}</p>}
      {view.canal && <p><strong>Canal:</strong> {view.canal}</p>}
      {view.assunto && <p><strong>Assunto:</strong> {view.assunto}</p>}
      {view.corpo && <pre className="pre-block">{view.corpo}</pre>}
      {view.conteudo && <pre className="pre-block">{view.conteudo}</pre>}
      {view.horizonte && <p><strong>Horizonte:</strong> {view.horizonte}</p>}
      {schema.length > 0 && (
        <div className="comp-list">
          <strong>Campos do formulário ({schema.length})</strong>
          <ul>
            {schema.map((f) => (
              <li key={f.key}>
                {f.label} {f.required && <span className="req">*</span>} <code>{f.key}</code> {f.options && f.options.length > 0 && <span className="muted">— opções: {f.options.join(', ')}</span>}
              </li>
            ))}
          </ul>
        </div>
      )}
      {(view.itens ?? []).length > 0 && (
        <div className="comp-list">
          <strong>Itens do checklist ({(view.itens ?? []).length})</strong>
          <ol>
            {(view.itens ?? []).map((i) => (
              <li key={i.id}>{i.titulo} {!i.obrigatorio && <span className="muted">(opcional)</span>} {i.descricao && <span className="muted"> — {i.descricao}</span>}</li>
            ))}
          </ol>
        </div>
      )}
      {etapas.length > 0 && (
        <div className="comp-list">
          <strong>Etapas da jornada</strong>
          <ol>
            {etapas.map((e, i) => (
              <li key={i}><strong>{e.nome}</strong>{e.prazo_dias !== undefined && <span className="muted"> · D+{e.prazo_dias}</span>}{e.canal && <span className="muted"> · {e.canal}</span>}{e.descricao && <> — {e.descricao}</>}</li>
            ))}
          </ol>
        </div>
      )}
      {itensPlano.length > 0 && (
        <div className="comp-list">
          <strong>Itens do plano de ação</strong>
          <ol>
            {itensPlano.map((p, i) => (
              <li key={i}>
                <strong>{String(p.acao ?? '')}</strong>
                {p.responsavel ? <span className="muted"> · resp.: {String(p.responsavel)}</span> : null}
                {p.prazo_dias !== undefined ? <span className="muted"> · prazo: {String(p.prazo_dias)} dias</span> : null}
                {p.indicador ? <span className="muted"> · indicador: {String(p.indicador)}</span> : null}
              </li>
            ))}
          </ol>
        </div>
      )}
    </div>
  );
}
