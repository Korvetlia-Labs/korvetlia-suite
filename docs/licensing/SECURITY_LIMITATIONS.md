# Limitações de Segurança do Licenciamento Offline

Seja honesto sobre o que este sistema **não** faz:

1. **Clonagem possível**: quem copiar a instalação inteira (licença +
   identidade) executa a cópia. Offline não há como impedir; mitigações:
   vínculo à chave da instalação, termos comerciais, auditoria.
2. **Revogação offline é limitada**: `revoked` só vale para licenças
   reemitidas; não há lista de revogação online por desenho.
3. **Relógio do sistema**: datas (`expires_at`, `maintenance_until`) usam
   o relógio local; alterá-lo afeta verificações temporais (perpétua é
   imune por não depender de data para uso).
4. **Armazenamento seguro depende do SO**: sem keyring/Secret
   Service/Keychain, nos recusamos a gravar a privada em texto puro
   (salvo opt-in explícito de desenvolvimento, documentado como inseguro).
5. **Emissor é o ponto crítico**: quem detém a privada emissora assina
   licenças válidas. Protegê-la (cofre, backup off-line, acesso mínimo)
   é responsabilidade operacional do proprietário.
6. **Sem telemetria**: nada disto telefona para casa; suporte/diagnóstico
   somente por ação explícita do usuário/cliente.

## O que está protegido

- Adulteração do payload (assinatura sobre tudo, exceto a assinatura).
- Uso em outra instalação sem reemissão (vínculo à pública).
- Produto errado / chave desconhecida / arquivo malformado (rejeitados).
- Dados do cliente em qualquer falha (uso/backup/exportação livres).
