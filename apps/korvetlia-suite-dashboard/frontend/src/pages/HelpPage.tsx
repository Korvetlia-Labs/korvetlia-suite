import { useState } from 'react';
import { Link } from 'react-router-dom';
import { CheckCircle2, Download, FileSpreadsheet, HelpCircle, Info, KeyRound, Mail, RefreshCw, ShieldAlert, ShieldCheck, Upload } from 'lucide-react';
import { Card } from '../components/ui';

const TROUBLESHOOTING = [
  { code: 'UNKNOWN_KEY', title: 'O aplicativo não reconhece a chave da licença', text: 'A licença foi assinada por uma chave que esta versão não conhece. Atualize o aplicativo para a versão mais recente ou peça ao suporte uma licença emitida com a chave ativa atual.' },
  { code: 'REVOKED_KEY / REVOKED', title: 'Licença ou chave revogada', text: 'A chave foi revogada por segurança ou a licença consta na lista KRL importada. Solicite ao administrador uma nova autorização emitida com a chave ativa.' },
  { code: 'WRONG_INSTALLATION / WRONG_DEVICE', title: 'Autorização de outra instalação ou hardware', text: 'Cada KVA vale para uma única instalação/dispositivo. Gere um novo KVR neste computador e peça ao administrador uma nova KVA.' },
  { code: 'NO_INSTALLATION', title: 'Gere a solicitação KVR primeiro', text: 'Antes de importar a KVA, informe o serial KVS2 na etapa 3 e clique em Gerar solicitação KVR para criar a identidade desta instalação.' },
  { code: 'LEGACY_FORMAT', title: 'Serial KVS1 ou identificador administrativo', text: 'Seriais KVS1 antigos não ativam a versão atual. Use um serial comercial KVS2 e o fluxo KVR → KVA. IDs ACT-/LIC-/REQ- não são seriais.' },
  { code: 'BAD_SIGNATURE / CORRUPT', title: 'Arquivo alterado ou corrompido', text: 'O arquivo .kvr/.kva/.json foi alterado, truncado ou corrompido. Peça ao administrador uma nova cópia e importe o arquivo original.' },
  { code: 'EXPIRED', title: 'Licença expirada', text: 'A licença temporária expirou. Solicite ao administrador uma nova licença dentro do prazo desejado.' },
  { code: 'KRL_ROLLBACK', title: 'Lista de revogação antiga', text: 'A KRL importada tem sequência anterior à lista local e foi rejeitada por segurança. Use a KRL mais recente exportada pelo License Manager.' },
];
const GLOSSARY = [
  ['KVS2', 'Serial comercial assinado que identifica a licença, o titular e o limite de instalações. Não ativa sozinho.'],
  ['KVR', 'Solicitação exclusiva gerada pelo Dashboard para uma instalação. É enviada ao administrador.'],
  ['KVA', 'Autorização individual assinada pelo License Manager e vinculada a uma instalação/hardware. É o arquivo .kva que ativa o Dashboard.'],
  ['KRL', 'Lista de revogação offline assinada. Ao importar uma KRL mais recente, licenças/autorizações revogadas deixam de ser aceitas.'],
  ['Cota / limite de instalações', 'Quantidade máxima de autorizações KVA ativas que uma licença pode ter (padrão 1; configurável de 1 a 100).'],
  ['Computer ID / instalação', 'Identificação local do dispositivo e identificador da instalação usados para vincular a KVA e para suporte.'],
  ['Licença vitalícia', 'Licença sem prazo de expiração, paga uma única vez, com atualizações gratuitas do mesmo produto.'],
];

export function HelpPage() {
  const [q, setQ] = useState('');
  const query = q.trim().toLowerCase();
  const troubleshooting = TROUBLESHOOTING.filter((x) => !query || `${x.code} ${x.title} ${x.text}`.toLowerCase().includes(query));
  const glossary = GLOSSARY.filter((x) => !query || `${x[0]} ${x[1]}`.toLowerCase().includes(query));
  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Ajuda e guia rápido</h2>
          <p>Guia passo a passo para ativar o Korvetlia Suite, exportar a planilha completa, importar alterações com segurança e cuidar dos seus dados — tudo offline, em português.</p>
        </div>
        <div className="page-intro-actions">
          <Link className="btn" to="/documentos">Documentos completos</Link>
          <Link className="btn btn-primary" to="/licenca"><KeyRound size={15} /> Minha Licença</Link>
        </div>
      </div>

      <div className="two-col">
        <Card title={<span><KeyRound size={17} /> 1. Ativar com KVS2 → KVR → KVA (100% offline)</span>} subtitle="Licença por instalação com autorização individual Ed25519">
          <ol className="steps-list help-steps">
            <li><span className="step-num">1</span> Abra <Link to="/licenca">Minha Licença</Link> (na primeira execução o Dashboard já abre a tela <strong>Ativar Korvetlia Suite</strong>).</li>
            <li><span className="step-num">2</span> No License Manager, abra <strong>Licenças → Detalhes → Serial KVS2</strong> e copie o serial comercial. Ele identifica a licença, o titular e o limite de instalações, mas <strong>não ativa sozinho</strong>. Seriais KVS1 antigos são rejeitados.</li>
            <li><span className="step-num">3</span> No Dashboard, cole o <strong>serial KVS2</strong> e clique em <strong>GERAR SOLICITAÇÃO KVR</strong>. O arquivo <code>.kvr</code> contém a chave pública, o identificador e o hardware (hashes) exclusivos desta instalação; o serial comercial não é incluído.</li>
            <li><span className="step-num">4</span> Envie o arquivo <code>.kvr</code> ao administrador. No License Manager, em <strong>Autorizações KVA → Importar KVR</strong>, ele verifica a licença ativa e a cota (limite finito, padrão 1, configurável por licença) e emite a <strong>autorização KVA</strong> individual assinada com a chave ativa.</li>
            <li><span className="step-num">5</span> Importe o arquivo <code>.kva</code> no Dashboard e clique em <strong>ATIVAR COM KVA</strong>. O Dashboard valida assinatura Ed25519, produto, licença, instalação, fingerprint, integridade, expiração e revogação local; depois funciona totalmente offline.</li>
          </ol>
          <div className="info-box subtle">
            <ShieldAlert size={16} />
            <div>A KVA é vinculada a uma única instalação. Copiá-la para outro computador, reutilizá-la após reinstalação ou compartilhar o serial não contorna a cota. Troca de equipamento, perda ou reinstalação: gere novo KVR e peça nova KVA; o administrador revoga a anterior e exporta a lista <strong>KRL</strong> para revogação offline.</div>
          </div>
        </Card>

        <Card title={<span><FileSpreadsheet size={17} /> 2. Exportar a planilha completa</span>} subtitle="ODS ou XLSX, com dados ou vazia, incluída gratuitamente">
          <ol className="steps-list help-steps">
            <li><span className="step-num">1</span> Com a licença ativa, abra <Link to="/planilha/exportar">Exportar planilha</Link>.</li>
            <li><span className="step-num">2</span> Escolha o formato nativo: <strong>XLSX</strong> (OOXML), <strong>ODS</strong> (OpenDocument gerado localmente) ou <strong>PDF completo</strong> (nativo, 139 abas).</li>
            <li><span className="step-num">3</span> Escolha <strong>com dados</strong> (registros reais do Dashboard nas abas mapeadas) ou <strong>vazia</strong> (mesma estrutura funcional, sem registros de negócio).</li>
            <li><span className="step-num">4</span> Clique em <strong>EXPORTAR PLANILHA COMPLETA KORVETLIA SUITE</strong>. O arquivo completo tem 139 abas, fórmulas, gráficos e validações preservados.</li>
            <li><span className="step-num">5</span> A exportação funciona offline em desktop, Android e iOS, sem LibreOffice instalado. Altere na planilha e reimporte quando quiser.</li>
          </ol>
          <div className="info-box subtle">
            <Download size={16} />
            <div>XLSX e ODS preservam fórmulas e gráficos (recalculados pelo aplicativo de planilha); o PDF nativo do workbook traz rótulos e dados preenchidos por aba e não substitui os relatórios PDF calculados. A planilha não é sincronizada automaticamente com o Dashboard; use exportação/importação manual. Ela é proprietária: <strong>PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.</strong></div>
          </div>
        </Card>

        <Card title={<span><Upload size={17} /> 3. Importar alterações da planilha</span>} subtitle="Controlada, com pré-visualização, backup e transação">
          <ol className="steps-list help-steps">
            <li><span className="step-num">1</span> Abra <Link to="/planilha/importar">Importar planilha</Link> e selecione o arquivo XLSX/ODS.</li>
            <li><span className="step-num">2</span> Clique em <strong>Analisar e pré-visualizar</strong>. Nada é gravado nesta etapa: você vê criações, atualizações, registros inalterados, duplicidades e erros por entidade.</li>
            <li><span className="step-num">3</span> Se houver erro, corrija a planilha e analise novamente. IDs duplicados e valores inválidos bloqueiam a aplicação.</li>
            <li><span className="step-num">4</span> Revise e marque a confirmação. O Dashboard cria automaticamente um backup do banco e aplica em transação.</li>
            <li><span className="step-num">5</span> Confira o relatório final por entidade e o ID do backup automático em <Link to="/backup">Backup e restauração</Link>.</li>
          </ol>
        </Card>

        <Card title={<span><ShieldCheck size={17} /> 4. Segurança, backup e atualizações</span>} subtitle="O que você precisa saber">
          <ul className="check-notes">
            <li className="ok"><CheckCircle2 size={15} /> Todos os dados ficam na sua máquina (SQLite local). Não há telemetria nem envio automático de dados empresariais.</li>
            <li className="ok"><CheckCircle2 size={15} /> Faça backups regulares em <Link to="/backup">Backup e restauração</Link> antes de alterações grandes. A restauração preserva uma cópia do banco anterior.</li>
            <li className="ok"><CheckCircle2 size={15} /> <strong>Licença do titular:</strong> pagamento único, sem mensalidade; novas releases oficiais do mesmo produto são gratuitas. Cada licença possui limite finito e configurável de instalações autorizadas simultaneamente.</li>
            <li><RefreshCw size={15} /> <strong>Atualizações:</strong> nesta build a verificação de rede ainda está desabilitada (veja <Link to="/atualizacoes">Atualizações</Link>); o manifesto assinado já é validado localmente.</li>
            <li><ShieldAlert size={15} /> <strong>Limitações offline:</strong> revogação administrativa posterior não é instantânea: depende de importar uma KRL assinada atualizada. A criptografia impede forjar autorizações, mas não impede que um administrador local altere arquivos ou o próprio binário.</li>
          </ul>
        </Card>
      </div>

      <Card title={<span><ShieldAlert size={17} /> Solução de problemas de ativação</span>} subtitle="Mensagens comuns e o que fazer">
        <div className="field">
          <label htmlFor="help-search">Pesquisar na ajuda</label>
          <input id="help-search" className="input" type="search" placeholder="ex.: UNKNOWN_KEY, KVA, revogação, backup…" value={q} onChange={(e) => setQ(e.target.value)} />
          <small className="hint">Filtra os tópicos de problemas e o glossário abaixo. Limpe o campo para ver tudo.</small>
        </div>
        {troubleshooting.length === 0 ? <p className="muted">Nenhum tópico encontrado para “{q}”.</p> : (
          <div className="faq-grid">
            {troubleshooting.map((x) => (
              <div key={x.code}><h3>{x.title} <code>{x.code}</code></h3><p>{x.text}</p></div>
            ))}
          </div>
        )}
      </Card>

      <Card title={<span><Info size={17} /> Glossário de licenciamento</span>} subtitle="Termos explicados em linguagem simples">
        {glossary.length === 0 ? <p className="muted">Nenhum termo encontrado para “{q}”.</p> : (
          <div className="faq-grid">
            {glossary.map((g) => <div key={g[0]}><h3>{g[0]}</h3><p>{g[1]}</p></div>)}
          </div>
        )}
      </Card>

      <Card title={<span><HelpCircle size={17} /> Perguntas frequentes</span>} subtitle="Respostas curtas e honestas">
        <div className="faq-grid">
          <div><h3>Preciso comprar a planilha separadamente?</h3><p>Não. A planilha completa ODS/XLSX é incluída gratuitamente na licença do Korvetlia Suite e não exige ativação, serial ou pagamento próprio.</p></div>
          <div><h3>O Dashboard funciona sem internet?</h3><p>Sim. A geração do KVR, a validação da KVA assinada (Ed25519), a importação de KRL, os dados, o backup, a exportação XLSX/ODS/PDF e a importação funcionam offline, sem LibreOffice.</p></div>
          <div><h3>Vou receber avisos de renovação?</h3><p>Não. A licença é vitalícia, sem expiração, e não há renovação obrigatória. Em Minha Licença consta “Expiração: sem expiração” e “Pagamento: único”.</p></div>
          <div><h3>Como faço para usar em outro dispositivo?</h3><p>Gere uma nova solicitação KVR no novo dispositivo com o mesmo serial KVS2 (ou com a cópia que o administrador fornecer) e peça a emissão de uma KVA individual. Se o limite de instalações estiver cheio, o administrador deve revogar a autorização antiga (KRL) ou aumentar explicitamente a cota.</p></div>
          <div><h3>Por que o botão de exportar está bloqueado?</h3><p>Porque a licença ainda não está ativa neste dispositivo. Verifique <Link to="/licenca">Minha Licença</Link> e o aviso exibido.</p></div>
          <div><h3>Onde encontro os manuais completos?</h3><p>Em <Link to="/documentos">Documentos</Link>, com os arquivos técnicos e operacionais do produto e as limitações conhecidas.</p></div>
        </div>
      </Card>

      <Card title={<span><Mail size={17} /> Suporte oficial</span>} subtitle="Korvetlia Labs · Korvetlia Suite">
        <p>
          Contato oficial: <strong>jonathandebritolabs@gmail.com</strong>. Para agilizar, informe o Computer ID copiado em <Link to="/licenca">Minha Licença</Link>, o número da licença (quando houver) e o sistema operacional.
        </p>
        <p className="proprietary-note">PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.</p>
        <p className="hint"><Info size={13} /> Suporte personalizado, treinamento, consultoria e desenvolvimento sob encomenda não estão automaticamente incluídos na licença.</p>
      </Card>
    </div>
  );
}
