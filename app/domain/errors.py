"""Catalogo centralizado de erros (secao 20) — codigos permanentes."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ErrorDef:
    code: str
    module: str
    description: str
    probable_cause: str
    recommended_action: str
    severity: str = "ERRO"


ERRORS = {
    "DB-REL-001": ErrorDef("DB-REL-001", "banco", "Violacao de integridade referencial.",
                           "Registro referenciado nao existe ou foi arquivado.",
                           "Verifique a tabela/coluna indicadas e crie o registro pai."),
    "DB-CON-001": ErrorDef("DB-CON-001", "banco", "Banco indisponivel ou bloqueado.",
                           "Arquivo SQLite bloqueado por outro processo ou encerramento inesperado.",
                           "Feche outros acessos, verifique o arquivo e tente restaurar o backup."),
    "DB-MIG-001": ErrorDef("DB-MIG-001", "banco", "Migracao de schema nao aplicada ou incompativel.",
                           "Versao do banco difere da versao do aplicativo.",
                           "Execute as migracoes na ordem; faca backup antes."),
    "VAL-REQ-001": ErrorDef("VAL-REQ-001", "validacao", "Campo obrigatorio ausente.",
                            "Campo exigido nao informado.",
                            "Preencha o campo indicado."),
    "VAL-FMT-001": ErrorDef("VAL-FMT-001", "validacao", "Formato invalido.",
                            "Valor fora do formato/tipo esperado.",
                            "Corrija o valor conforme a descricao do campo."),
    "VAL-INJ-001": ErrorDef("VAL-INJ-001", "validacao", "Risco de formula injection detectado.",
                            "Texto iniciado por =, +, -, @ ou tab/CR.",
                            "Remova o caractere inicial; o valor foi neutralizado na exportacao."),
    "VAL-DOC-001": ErrorDef("VAL-DOC-001", "validacao", "Documento regional invalido (CPF/CNPJ).",
                            "Digitos verificadores invalidos.",
                            "Confira o documento com o pacote regional do pais."),
    "CRM-CLI-001": ErrorDef("CRM-CLI-001", "crm", "Cliente nao encontrado.",
                            "ID/codigo inexistente ou arquivado.",
                            "Pesquise pelo nome/codigo e verifique o arquivamento."),
    "CRM-OPP-001": ErrorDef("CRM-OPP-001", "crm", "Transicao de pipeline invalida.",
                            "Etapa de destino nao permitida a partir da etapa atual.",
                            "Escolha uma etapa valida para a oportunidade."),
    "FIN-PAG-001": ErrorDef("FIN-PAG-001", "financeiro", "Liquidacao excede o saldo do titulo.",
                            "Soma de liquidacoes maior que o valor do titulo.",
                            "Reduza o valor da liquidacao ou estorne a anterior."),
    "FIN-TRF-001": ErrorDef("FIN-TRF-001", "financeiro", "Transferencia invalida.",
                            "Origem igual ao destino ou valor nao positivo.",
                            "Corrija contas/valores; transferencia nao eh receita/despesa."),
    "EST-MOV-001": ErrorDef("EST-MOV-001", "estoque", "Movimentacao de estoque invalida.",
                            "Produto inexistente ou quantidade nao positiva.",
                            "Verifique produto e quantidade; o saldo deriva das movimentacoes."),
    "EST-SAL-001": ErrorDef("EST-SAL-001", "estoque", "Saldo insuficiente para a saida.",
                            "Saida maior que o saldo calculado pelas movimentacoes.",
                            "Lance entrada/ajuste inventario antes da saida."),
    "IMP-XLSX-001": ErrorDef("IMP-XLSX-001", "importacao", "Arquivo de planilha invalido.",
                             "Formato nao reconhecido, corrompido ou sem abas tecnicas.",
                             "Use ODS/XLSX gerados pela Korvetlia ou CSV/JSON validos."),
    "IMP-OFX-001": ErrorDef("IMP-OFX-001", "importacao", "Arquivo OFX invalido ou nao suportado.",
                            "Cabecalho/valores/datas fora do formato OFX esperado.",
                            "Exporte o extrato em OFX 1.x/2.x e tente novamente."),
    "IMP-MAP-001": ErrorDef("IMP-MAP-001", "importacao", "Mapeamento de campos incompleto.",
                            "Colunas obrigatorias nao mapeadas.",
                            "Mapeie todos os campos obrigatorios e revise a previa."),
    "TPL-FLD-001": ErrorDef("TPL-FLD-001", "templates", "Campo dinamico invalido.",
                            "Tipo/limite/obrigatoriedade violados.",
                            "Corrija o valor conforme os_limites definidos no template."),
    "KIT-EXEC-001": ErrorDef("KIT-EXEC-001", "kits", "Execucao de kit em estado incompativel.",
                             "Transicao de estado nao permitida.",
                             "Verifique o estado atual e as pendencias antes de avancar."),
    "LIC-001": ErrorDef("LIC-001", "licenciamento", "Licenca ausente.",
                        "Nenhum arquivo .lic valido encontrado.",
                        "Ative uma licenca vitalicia na tela de ativacao."),
    "LIC-002": ErrorDef("LIC-002", "licenciamento", "Assinatura da licenca invalida.",
                        "Arquivo alterado apos a emissao ou chave publica divergente.",
                        "Solicite a reemissao da licenca."),
    "LIC-003": ErrorDef("LIC-003", "licenciamento", "Licenca expirada ou revogada.",
                        "Licenca temporaria vencida ou revogada pelo emissor.",
                        "Solicite reemissao ao emissor; licencas vitalicias nao expiram."),
    "LIC-004": ErrorDef("LIC-004", "licenciamento", "Funcionalidade protegida sem licenca valida.",
                        "A licenca nao foi ativada ou nao confere com esta instalacao.",
                        "Ative a licenca vitalicia; sem ela so ativacao, diagnostico e suporte ficam livres."),
    "API-LOCAL-001": ErrorDef("API-LOCAL-001", "api-local", "API REST local indisponivel.",
                              "Servico local desligado ou porta ocupada (padrao 127.0.0.1).",
                              "Habilite a API no desktop ou use a API interna."),
}


class KorvetliaError(Exception):
    def __init__(self, code: str, message: str = "", context: dict | None = None):
        self.code = code
        self.definition = ERRORS.get(code)
        self.message = message or (self.definition.description if self.definition else code)
        self.context = context or {}
        super().__init__(f"[{code}] {self.message}")


def show_error(code: str, entity: str = "", record: str = "", location: str = "") -> str:
    d = ERRORS.get(code)
    if d is None:
        return f"[{code}] Erro nao catalogado."
    parts = [f"Codigo: {d.code}", f"Modulo: {d.module}", f"Descricao: {d.description}"]
    if entity:
        parts.append(f"Entidade: {entity}")
    if record:
        parts.append(f"Registro: {record}")
    parts.append(f"Causa provavel: {d.probable_cause}")
    if location:
        parts.append(f"Local: {location}")
    parts.append(f"Acao recomendada: {d.recommended_action}")
    parts.append(f"Gravidade: {d.severity}")
    return "\n".join(parts)
