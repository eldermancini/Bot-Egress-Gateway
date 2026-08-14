# Bot-Egress-Gateway

Gateway independente para fazer bots Python/Selenium no Windows saírem para a Internet pelo IP público de uma VM Oracle. Ele não altera nenhum bot existente, não usa proxies públicos e opera em modo **fail closed**: se o túnel ou o IP esperado não puderem ser comprovados, o bot deve parar antes de fazer consultas.

## Arquitetura inicial

```text
Bot (requests / Selenium / Chromium)
             |
     SOCKS5 em 127.0.0.1:1080
             |
        SSH criptografado
             |
     VM Oracle Ubuntu (IP público fixo)
             |
          site autorizado
```

Portas usadas: `TCP/22` de Windows para Oracle; `TCP/1080` fica somente em `127.0.0.1` do Windows e **não** é exposta na VM. A VCN/NSG/UFW deve permitir SSH apenas a partir do IP residencial (ou VPN administrativa) quando possível.

## Início rápido seguro

1. Copie `.env.example` para `.env`, ajuste `EXPECTED_EGRESS_IP` e os campos `ORACLE_SSH_*`. Mantenha a chave fora do repositório.
2. Confirme em uma segunda sessão que o acesso por chave à VM funciona: `ssh -i "C:\\...\\oracle_egress_ed25519" ubuntu@IP_DA_ORACLE`.
3. Execute `powershell -ExecutionPolicy Bypass -File .\windows\iniciar_tunel.ps1`.
4. Em outro terminal, execute `powershell -ExecutionPolicy Bypass -File .\windows\verificar_tunel.ps1`.
5. Instale `pip install -r requirements.txt`, execute `python -B -m unittest discover -s tests -v` e use o módulo em `python/` conforme [a integração](docs/INTEGRACAO_BOTS.md).

O script fica em execução para reiniciar o `ssh` se ele encerrar. Para parar, use `windows/parar_tunel.ps1`. Para iniciar no logon, siga [INSTALACAO_WINDOWS.md](docs/INSTALACAO_WINDOWS.md).

## Limites e comportamento responsável

Esta ferramenta protege a saída de rede; ela não serve para contornar CAPTCHA, 403/429, Cloudflare, bloqueios, limites ou termos de uso. Use uma saída fixa por bot/finalidade, limite o ritmo e pause para intervenção humana quando houver bloqueio. Não existe rotação automática de IP.

Leia também: [comparação](docs/COMPARACAO.md), [Oracle](docs/INSTALACAO_ORACLE.md), [segurança](docs/SEGURANCA.md), [WireGuard](oracle/wireguard/README.md), [Squid](docs/SQUID.md) e [reversão](docs/REVERSAO.md).
