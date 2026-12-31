import { Link } from 'react-router-dom';
import { CheckCircle2, Download, FileSpreadsheet, HelpCircle, Info, KeyRound, Mail, RefreshCw, ShieldAlert, ShieldCheck, Upload } from 'lucide-react';
import { Card } from '../components/ui';

export function HelpPage() {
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
        <Card title={<span><KeyRound size={17} /> 1. Ativar por serial textual</span>} subtitle="A ativação é feita exclusivamente no Dashboard">
          <ol className="steps-list help-steps">
            <li><span className="step-num">1</span> Abra <Link to="/licenca">Minha Licença</Link> (na primeira execução o Dashboard já abre a tela <strong>Ativar Korvetlia Suite</strong>).</li>
            <li><span className="step-num">2</span> Clique em <strong>COPIAR CÓDIGO DO DISPOSITIVO</strong>. Esse Computer ID é estável, calculado com <code>uol-hw-v1</code> (sem IP/MAC), e não é uma licença.</li>
            <li><span className="step-num">3</span> Envie o código ao suporte oficial (<strong>jonathandebritolabs@gmail.com</strong>) informando os dados de contratação negociados. Você receberá o <strong>serial textual KVS1 do titular</strong> para o produto <code>korvetlia-suite</code>; o Computer ID é apenas informativo e não vincula a licença a um único aparelho.</li>
            <li><span className="step-num">4</span> Cole o <strong>serial KVS1</strong> (texto longo que começa com <code>KVS1.</code> e tem 3 partes: <code>KVS1.&lt;payload&gt;.&lt;assinatura&gt;</code>) e clique em <strong>ATIVAR LICENÇA</strong>. <strong>Não use</strong> o ID de ativação (<code>ACT-…</code>) nem o ID da licença (<code>LIC-…</code>) exibidos no License Manager: eles não são o serial. No License Manager, o serial é obtido em <strong>Licenças → Detalhes da licença → Copiar serial KVS1</strong> (ou <code>license serial LIC-…</code> na CLI). O Dashboard valida a assinatura Ed25519, o produto, o escopo do titular e a modalidade vitalícia localmente.</li>
            <li><span className="step-num">5</span> Se aprovado, a licença é registrada localmente e o produto é liberado. Não é preciso importar arquivos de licença, executar comandos nem manter internet ativa.</li>
          </ol>
          <div className="info-box subtle">
            <ShieldAlert size={16} />
            <div>O serial KVS1 é único do titular e funciona em todos os dispositivos e plataformas compatíveis com o Korvetlia Suite, sem limite quantitativo e sem nova compra. Guarde-o em local seguro; ele é individual e não pode ser compartilhado, revendido ou sublicenciado. Reinstalação/limpeza de dados exige apenas reativar o mesmo serial.</div>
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
            <li className="ok"><CheckCircle2 size={15} /> <strong>Licença vitalícia:</strong> pagamento único, sem mensalidade, anuidade ou renovação obrigatória. Novas releases oficiais do mesmo produto são gratuitas durante toda a vida da licença.</li>
            <li><RefreshCw size={15} /> <strong>Atualizações:</strong> nesta build a verificação de rede ainda está desabilitada (veja <Link to="/atualizacoes">Atualizações</Link>); o manifesto assinado já é validado localmente.</li>
            <li><ShieldAlert size={15} /> <strong>Limitações offline:</strong> uma revogação administrativa posterior não chega automaticamente a um dispositivo sem internet. Os builds Tauri/mobile existem como validação; assinaturas comerciais e publicação oficial dependem de credenciais e autorização.</li>
          </ul>
        </Card>
      </div>

      <Card title={<span><HelpCircle size={17} /> Perguntas frequentes</span>} subtitle="Respostas curtas e honestas">
        <div className="faq-grid">
          <div><h3>Preciso comprar a planilha separadamente?</h3><p>Não. A planilha completa ODS/XLSX é incluída gratuitamente na licença do Korvetlia Suite e não exige ativação, serial ou pagamento próprio.</p></div>
          <div><h3>O Dashboard funciona sem internet?</h3><p>Sim. A ativação por serial, a verificação Ed25519, os dados, o backup, a exportação XLSX/ODS/PDF e a importação funcionam offline, sem LibreOffice.</p></div>
          <div><h3>Vou receber avisos de renovação?</h3><p>Não. A licença é vitalícia, sem expiração, e não há renovação obrigatória. Em Minha Licença consta “Expiração: sem expiração” e “Pagamento: único”.</p></div>
          <div><h3>Como faço para usar em outro dispositivo ou sistema?</h3><p>Use exatamente o mesmo serial do titular no novo dispositivo (Windows, Linux, macOS, Android ou iOS/iPadOS). A licença é única e vale para todos os dispositivos do titular, sem limite quantitativo e sem novo pagamento; reinstalação exige apenas reativar o mesmo serial.</p></div>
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
