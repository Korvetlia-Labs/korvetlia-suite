# Licenciamento comercial (offline-first)

Implementação: `app/infrastructure/licensing.py` (Ed25519, arquivo `.lic`).

## Como funciona

1. O emissor gera o par de chaves **fora** do repositório/binários
   (chave privada protegida; somente a pública é embutida no app).
2. Emissão: `scripts/issue_license.py` assina o payload
   (licenciado, `device_id`, features, validade, `license_id`).
3. Validação **local e offline**: `verify_license()` retorna
   `VALIDA | EXPIRADA | REVOGADA | INVALIDA`, com motivo.

## Identidade do dispositivo

Deriva de hash estável (machine-id quando disponível; senão UUID em
arquivo local de app-data). **Nunca** MAC, série de disco ou CPU —
objetivo é minimizar falsos bloqueios. Transferência e reemissão são
previstas (`transfer_from`); recuperação pelo emissor.

## Garantias ao cliente

- Nenhuma consulta online obrigatória para uso normal.
- Término de manutenção **não** bloqueia leitura, exportação nem backup
  dos dados (status EXPIRADA é informativo).
- Lojas (Apple/Google): fluxos de pagamento/desbloqueio devem respeitar
  as políticas de cada distribuidor; diferenças por plataforma são
  documentadas antes de qualquer publicação (ver `docs/developer/builds.md`).

## Chaves

- Desenvolvimento: par local em `licensing/keys/` (**ignorado pelo Git**;
  nunca publicar). A chave pública de dev está embutida para testes.
- Produção: gerar novo par, embutir **somente** a pública e guardar a
  privada em cofre/Secrets do emissor. Nunca embutir tokens/credenciais
  em binários.
