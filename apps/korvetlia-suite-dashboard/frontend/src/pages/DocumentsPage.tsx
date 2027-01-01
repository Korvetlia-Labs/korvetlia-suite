import { Link } from 'react-router-dom';
import { BookOpenText, ExternalLink, FileText, Info, ShieldCheck } from 'lucide-react';
import { Badge, Card } from '../components/ui';
import { useMeta } from '../meta-context';

const DOCS: { group: string; items: { file: string; title: string; desc: string }[] }[] = [
  {
    group: 'Produto e operação',
    items: [
      { file: 'CHANGELOG.md', title: 'Changelog do Dashboard', desc: 'Histórico de versões, mudanças e limitações conhecidas desta build.' },
      { file: 'ARCHITECTURE_DESKTOP_MOBILE.md', title: 'Arquitetura desktop/mobile', desc: 'Runtime local Rust/SQLite, fronteira Tauri 2, frontend React/Vite e dados locais.' },
      { file: 'DATA_MODEL.md', title: 'Modelo de dados', desc: 'Entidades, relacionamentos, IDs estáveis, cálculos e dicionário de dados.' },
      { file: 'DATABASE_MIGRATIONS.md', title: 'Migrações de banco', desc: 'Versionamento do schema, migrações e cuidados de atualização.' },
    ],
  },
  {
    group: 'Licenciamento e segurança',
    items: [
      { file: 'LICENSING.md', title: 'Licenciamento e ativação KVS2/KVR/KVA', desc: 'Serial textual KVS1, Ed25519, Computer ID uol-hw-v1, ativação offline, Minha Licença e recuperação.' },
      { file: 'SECURITY.md', title: 'Segurança', desc: 'Modelo de ameaças, permissões locais, proteção de dados, servidor local e limitações.' },
      { file: 'PRIVACY.md', title: 'Privacidade e LGPD', desc: 'Dados locais, ausência de telemetria e responsabilidades do controlador.' },
      { file: 'THIRD_PARTY_NOTICES.md', title: 'Avisos de terceiros', desc: 'Licenças de bibliotecas de terceiros usadas pelo Dashboard.' },
    ],
  },
  {
    group: 'Planilha completa e interoperabilidade',
    items: [
      { file: 'SPREADSHEET_INTEROP.md', title: 'Exportação e importação da planilha', desc: 'Planilha completa ODS/XLSX, modos com dados/vazia, fórmulas, gráficos, limites e importação controlada.' },
      { file: 'FEATURE_PARITY_MATRIX.md', title: 'Matriz de paridade Dashboard × planilha', desc: 'Comparação funcional e de dados entre Dashboard e planilha completa, com evidências.' },
      { file: 'PARITY_GAPS.md', title: 'Lacunas de paridade', desc: 'O que ainda não é equivalente entre as interfaces e o que depende de builds externos.' },
      { file: 'COMPATIBILITY.md', title: 'Compatibilidade', desc: 'Ambientes testados (LibreOffice Calc) e não homologados (Excel Desktop, OnlyOffice, mobile).' },
    ],
  },
  {
    group: 'Backup, atualização e distribuição',
    items: [
      { file: 'BACKUP_RECOVERY.md', title: 'Backup e recuperação', desc: 'Backup local, restauração, backup automático antes de importação e limitações.' },
      { file: 'UPDATER.md', title: 'Atualizador', desc: 'Manifesto assinado, verificação SHA-256/Ed25519, modos assistida/manual/desativada e pendências de rede.' },
      { file: 'ROLLBACK.md', title: 'Rollback e compatibilidade', desc: 'Procedimentos de recuperação e restauração sem perda silenciosa de dados.' },
      { file: 'BUILD.md', title: 'Build e empacotamento', desc: 'Como compilar o runtime local, frontend e preparar builds desktop/mobile.' },
      { file: 'RELEASES.md', title: 'Releases e versionamento', desc: 'Versionamento comercial, artefatos, hashes e o que ainda não foi publicado.' },
      { file: 'MOBILE.md', title: 'Aplicativos mobile', desc: 'Planejamento e requisitos de Android/iOS; builds ainda pendentes de SDKs e assinatura.' },
      { file: 'TESTING.md', title: 'Testes', desc: 'Estratégia, comandos e evidências de testes do Dashboard, licenciamento e planilha.' },
      { file: 'TROUBLESHOOTING.md', title: 'Solução de problemas', desc: 'Diagnóstico de ativação KVA, exportação ODS, importação, backup e servidor local.' },
    ],
  },
];

export function DocumentsPage() {
  const meta = useMeta();
  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Documentos e manuais</h2>
          <p>
            Documentação técnica e operacional do Korvetlia Suite <code>v{meta.app_version}</code>. Os arquivos ficam no repositório público do produto em <code>docs/desktop-mobile/</code>; o pacote instalado pode incluir os mesmos documentos em <code>04_DOCUMENTACAO/</code>.
          </p>
        </div>
        <div className="page-intro-actions">
          <Link className="btn" to="/ajuda"><BookOpenText size={15} /> Ajuda rápida</Link>
          <Link className="btn" to="/licenca"><ShieldCheck size={15} /> Minha Licença</Link>
        </div>
      </div>

      <div className="info-box">
        <Info size={17} />
        <div>
          Documentação viva: o que está pendente (builds Tauri/mobile, releases públicas, atualizador com rede, chave de produção UOL) está declarado honestamente nos documentos de lacunas e releases. Este aplicativo não anuncia funcionalidades não implementadas.
        </div>
      </div>

      {DOCS.map((g) => (
        <Card key={g.group} title={g.group} subtitle="Documentos oficiais do produto">
          <div className="docs-grid">
            {g.items.map((d) => (
              <article key={d.file} className="doc-card">
                <div className="doc-card-head">
                  <FileText size={18} />
                  <div>
                    <h3>{d.title}</h3>
                    <Badge tone="neutral">{d.file}</Badge>
                  </div>
                </div>
                <p>{d.desc}</p>
                <a className="btn btn-sm" href={`https://github.com/Korvetlia-Labs/korvetlia-suite/blob/main/docs/desktop-mobile/${d.file}`} target="_blank" rel="noreferrer">
                  <ExternalLink size={13} /> Abrir no repositório
                </a>
              </article>
            ))}
          </div>
        </Card>
      ))}
    </div>
  );
}
