# Squid privado opcional

Use esta alternativa somente se houver necessidade de proxy HTTP explícito. Não é necessário para o túnel SOCKS inicial. Instale `squid` na Oracle e use [oracle/squid.conf.example](../oracle/squid.conf.example) como ponto de partida apenas depois que WireGuard estiver funcionando; ajuste a rede `10.66.0.0/24` se necessário.

O Squid escuta somente em `10.66.0.1`, sem interface pública. A ACL libera apenas a rede WireGuard e portas 80/443; a última regra nega tudo. Mantenha UFW/NSG sem `3128` público. Não habilite `ssl_bump`, certificados próprios ou inspeção TLS. Configure logrotate conforme sua política de retenção e use um `User-Agent` de identificação do bot, sem dados sensíveis.
