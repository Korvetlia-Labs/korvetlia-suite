# Modelo de licença vitalícia (definitivo)

Atualizado em 2026-12-17. Este documento descreve o funcionamento técnico do
modelo comercial definido pelo proprietário: **licença única, pagamento
único, direito de uso vitalício**.

## Resumo para o cliente

1. Baixa o Korvetlia Suite gratuitamente pelos canais oficiais.
2. Instala normalmente.
3. Na primeira abertura, vê a tela de ativação.
4. Sem licença válida, só pode: ativar, consultar o estado, diagnosticar,
   recuperar a instalação e exportar informações de suporte.
5. Adquire a licença pelo canal comercial oficial.
6. Recebe a chave/arquivo de licença (`.lic`).
7. Cola a chave na tela de ativação (ou importa o arquivo).
8. O aplicativo valida a assinatura Ed25519, o produto e o vínculo com a
   instalação.
9. Ativada a licença, o uso é liberado de forma permanente.
10. Fecha e reabre: a licença continua reconhecida.
11. Funciona offline indefinidamente, sem consulta a servidor.

## O que a licença NÃO tem

- Mensalidade, anuidade, assinatura ou renovação obrigatória.
- Expiração automática da licença vitalícia.
- Verificação online periódica.
- Perda do direito por ficar offline, reiniciar ou atualizar o aplicativo.

Licenças **temporárias** continuam existindo no formato apenas para casos
especiais (avaliação, contrato específico). Quando expiram, o uso é
bloqueado. A licença comercial padrão é `license_type=perpetual`.

## Validação técnica

- Formato `korvetlia-license/2`, JSON canônico assinado com Ed25519.
- O aplicativo embute **somente chaves públicas** (`TRUSTED_KEYS`).
- A chave privada do emissor fica fora do repositório e dos binários.
- Verificações: assinatura, `product_id`, vínculo com a chave pública da
  instalação, revogação e (licenças temporárias) expiração.
- `maintenance_until` é independente do uso: manutenção vencida **não**
  bloqueia (o direito de uso é vitalício).

## Bloqueio no núcleo

- `LicenseGate` (app/infrastructure/license_gate.py) valida e persiste a
  licença em `<data_dir>/license.lic`.
- `GatedDatabase` bloqueia o banco fora da lista de operações livres
  (diagnóstico, backup, exportação de suporte, fechamento).
- A interface redireciona qualquer módulo para a ativação enquanto não
  houver licença ativa.
- `python -m app.main --check` continua funcionando como diagnóstico,
  mesmo sem licença.

Limitação documentada: num cliente local com código visível é impossível
impedir tecnicamente a alteração do próprio binário; o bloqueio cobre o uso
normal, rotas internas e chamadas diretas ao serviço/banco, e os termos
comerciais tratam da tentativa de contorno.

## Emissão (proprietário)

```bash
python scripts/issuer.py inspect-request cliente.req
python scripts/issuer.py issue --from-req cliente.req \
  --licensee-ref "Cliente LTDA" --edition pro \
  --features crm,erp,templates \
  --key-file /segredo/producao.pem --key-id prod-<fp16> \
  --out cliente.lic
```

- A chave de desenvolvimento **não** deve ser usada para clientes
  (o emissor avisa).
- O ledger administrativo registra emissões sem segredos.
- A chave de produção ainda não existe: é uma decisão do proprietário
  (procedimento em `docs/developer/SIGNING_AND_NOTARIZATION.md` e
  `docs/licensing/ISSUER_OPERATIONS.md`).

## Reinstalação e troca de computador

- A identidade da instalação fica no armazenamento seguro do sistema
  (Keychain/Keyring/Secret Service/Keystore).
- Reinstalar no mesmo equipamento, mantendo essa identidade, mantém a
  licença válida.
- Em outro equipamento/identidade, a licença original aparece como
  `INSTALACAO_INCOMPATIVEL`; a recuperação é feita por reemissão/transferência
  administrativa (nova `.req` + nova `.lic`), sem nova compra.
- **Política comercial de transferência (quantas vezes, custo, prazo)
  aguarda aprovação do proprietário.** O mecanismo técnico já existe.

## Decisões ainda pendentes do proprietário

- Preço e canal de pagamento.
- Política de transferência entre computadores.
- Política de reembolso, garantia e suporte.
- Revisão jurídica da EULA/política de privacidade.
- Geração e guarda da chave Ed25519 de produção.
