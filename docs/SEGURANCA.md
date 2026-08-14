# Segurança operacional

- Use chave `ed25519` protegida por passphrase; a chave privada nunca entra no repositório, `.env` ou log.
- Desabilite senha e root remoto somente após validar uma segunda sessão por chave e `sshd -t`.
- Mantenha Ubuntu atualizado e reveja periodicamente UFW, Security List/NSG e usuários autorizados.
- O `-D 127.0.0.1:1080` é essencial: não troque por `0.0.0.0`, que exporia um proxy SOCKS local à rede.
- O módulo não usa `HTTP_PROXY`/`HTTPS_PROXY` do ambiente e obriga `proxies` explicitamente. Para requests, `socks5h` evita DNS local.
- Não implemente interceptação HTTPS, certificado próprio, TLS inspection ou `ssl_bump`.
- Registre IP apenas mascarado em logs persistentes. Logs de bloqueio devem conter domínio, hora e classe (403/429/CAPTCHA), nunca cookies, URLs com token ou credenciais.
