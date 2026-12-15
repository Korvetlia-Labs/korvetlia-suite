# Fluxo de Ativação Offline por Arquivos

Sem servidor de licenciamento, sem internet obrigatória.

```
Instalação do cliente                Emissor (proprietário)
─────────────────────                ─────────────────────
1. get_or_create_installation_        (nunca vê a privada)
   identity(storage seguro)
2. build+sign .req ─── arquivo ───▶   3. inspect-request (confere assinatura)
                                      4. issue --from-req (assina v2 com
                                         device_public_key da instalação)
        ◀── arquivo .lic ─────────    5. ledger registra emissão
6. importar .lic na tela
   Licenciamento (verifica assinatura,
   produto e device_public_key)
7. estado VALIDA / MANUTENCAO_VENCIDA
```

## Solicitação `.req` (`korvetlia-activation/1`)

Somente dados públicos: `product_id`, `device_public_key`, `device_id`,
`app_version`, `created_at` + `signature` da própria instalação (prova de
posse da privada; o emissor confere com a pública declarada).

## Identidade da instalação

Par Ed25519 gerado na primeira ativação, guardado no armazenamento seguro
da plataforma (`secure_storage.py`): keyring → Secret Service (`secret-tool`)
→ Keychain (`security`). A privada nunca sai do dispositivo e nunca é
enviada ao emissor. `device_id` deriva do fingerprint da pública
(estável, sem MAC/CPU/disco).

## Regras

- Sem licença, o app continua utilizável (dados/backup/exportação livres).
- Manutenção vencida não desativa o uso da versão licenciada.
- Troca de equipamento = nova solicitação + transferência/reemissão
  (`TRANSFER_AND_RECOVERY.md`), não cópia de arquivos.
