# Checklist de preparação para versão estável

## Critérios técnicos (executáveis sem intervenção externa)

- [x] 90 testes passando, ruff limpo
- [x] YAML dos 7 workflows válido
- [x] Site institucional publicado e no ar
- [x] Release v0.1.0 publicada como pré-release (17 artefatos)
- [x] Checksums validados por download remoto
- [x] Documentação reconciliada
- [x] Chave de desenvolvimento preservada fora do workspace
- [x] Auditoria de licenciamento (docs/licensing/)
- [x] Checklist de revisão jurídica (docs/legal/EULA_REVIEW_CHECKLIST.md)
- [x] Windows ARM64: cadeia nativa comprovada (não declarado suportado)

## Critérios bloqueados (dependem do proprietário)

- [ ] Billing do GitHub Actions regularizado → CI remoto pode rodar
- [ ] Chave Ed25519 de produção gerada → licenças comerciais
- [ ] Certificados de assinatura configurados → builds assinados
- [ ] Revisão jurídica concluída → conformidade legal
- [ ] Gate de autorização de release estável → publicação final

## O que está preparado para execução imediata

Quando o billing for regularizado:
1. Rodar `build-windows.yml` (job ARM64) para validar PyInstaller/smoke/ZIP/Inno
2. Rodar `build-matrix.yml` para revalidar todos os builds
3. Se todos verdes, criar tag `v0.1.1` e release estável (não pré-release)
4. Atualizar site com links de download para a release estável

Quando a chave de produção for gerada:
1. Registrar pública em TRUSTED_KEYS
2. Testar emissão/verificação com par de teste
3. Atualizar app com a chave pública de produção

Quando os certificados forem configurados:
1. Configurar secrets no repositório
2. Rodar builds com assinatura
3. Verificar assinatura/notarização dos artefatos

Quando a revisão jurídica for concluída:
1. Atualizar EULA.md, PRIVACY_POLICY.md, LICENSE-COMMERCIAL.md
2. Declarar conformidade
3. Publicar distribuição comercial
