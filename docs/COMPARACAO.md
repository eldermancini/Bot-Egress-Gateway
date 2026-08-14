# Comparação das opções

| Opção | Instalação | Segurança | Desempenho/VM | Selenium / requests | Windows automático / só alguns bots | Vazamento residencial | Manutenção |
|---|---|---|---|---|---|---|---|
| SSH + SOCKS5 | Baixa | Alta (chave + SSH) | Muito bom / mínimo | Sim / sim (`socks5h`) | Sim / sim | Baixo com fail closed | Baixa |
| WireGuard como gateway | Média | Alta, com kill switch | Excelente / baixo | Transparente / transparente | Sim / mais difícil por-app | Baixo se regras corretas | Média |
| Squid privado | Média | Alta com ACLs | Bom / baixo-médio | Sim / sim | Baixo se inacessível publicamente | Média |
| Bots na Oracle | Média | Alta, sem tráfego residencial | Depende de Chrome / VM mais exigida | Sim / sim | N/A / por VM | Nenhum para o bot | Média |
| Proxy dedicado pago | Baixa | Varia por fornecedor | Bom / sem carga própria | Sim / sim | Baixo se validado | Baixa, com custo |

## Recomendação

Comece com SSH + SOCKS5: nenhum serviço de proxy fica publicado, a VM mínima suporta bem e apenas os bots que recebem o módulo usam a rota. O OpenSSH nativo do Windows é mantido e suficiente; este projeto atua como supervisor simples e usa `ServerAliveInterval=30` e `ServerAliveCountMax=3`, em vez de introduzir `autossh`.

## WireGuard

É a melhor segunda opção para um ambiente de bots isolado: pode enviar todo o Windows ou somente uma VM/ambiente dedicado. Não roteie o computador inteiro até compreender o impacto (inclusive perda de conectividade se a VPN cair). Instruções e arquivos-modelo estão em [oracle/wireguard/README.md](../oracle/wireguard/README.md).

## Squid

Use apenas atrás do WireGuard ou alcançável via SSH, com uma ACL da rede privada e `http_access deny all` ao final. Não publique `3128`, não habilite `ssl_bump` e mantenha logs mínimos com rotação. Um identificador de bot pode ir no `User-Agent` sem colocar tokens/credenciais nos logs.

## Saídas distintas autorizadas

Cada IP exige sua própria infraestrutura: VM/IP reservado, VM separada ou proxy dedicado confiável. Atribua uma saída fixa e registrada para cada finalidade; nunca troque automaticamente após bloqueio. Considere custos, cotas e limites da Oracle.
