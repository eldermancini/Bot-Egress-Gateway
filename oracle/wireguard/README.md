# WireGuard opcional: Oracle como gateway de saída

Não aplique isto sem confirmar o impacto. `AllowedIPs = 0.0.0.0/0` no Windows envia todo o tráfego IPv4 daquele perfil pela Oracle; se o túnel cair, o comportamento depende do kill switch. Para começar, prefira um Windows/VM/conta dedicada aos bots. Esta alternativa não é iniciada nem configurada automaticamente por este projeto.

## Servidor Ubuntu

Com acesso console da Oracle disponível, instale `sudo apt update && sudo apt install wireguard`, gere chaves com `umask 077; wg genkey | tee server.key | wg pubkey > server.pub` e guarde os arquivos somente em `/etc/wireguard` com `600`. Habilite encaminhamento criando `/etc/sysctl.d/99-wireguard-forward.conf`:

```conf
net.ipv4.ip_forward=1
```

Execute `sudo sysctl --system`. Determine a interface externa (`ip route show default`) e crie `/etc/wireguard/wg0.conf` a partir do modelo abaixo, substituindo chaves, interface e IPs. Em UFW/VCN/NSG, abra UDP/51820 somente das origens que usarão a VPN. Se preferir não expor UDP, fique no SSH SOCKS.

```ini
[Interface]
Address = 10.66.0.1/24
ListenPort = 51820
PrivateKey = CHAVE_PRIVADA_SERVIDOR
PostUp = iptables -A FORWARD -i wg0 -o ens3 -j ACCEPT; iptables -A FORWARD -i ens3 -o wg0 -m conntrack --ctstate RELATED,ESTABLISHED -j ACCEPT; iptables -t nat -A POSTROUTING -s 10.66.0.0/24 -o ens3 -j MASQUERADE
PostDown = iptables -D FORWARD -i wg0 -o ens3 -j ACCEPT; iptables -D FORWARD -i ens3 -o wg0 -m conntrack --ctstate RELATED,ESTABLISHED -j ACCEPT; iptables -t nat -D POSTROUTING -s 10.66.0.0/24 -o ens3 -j MASQUERADE

[Peer]
PublicKey = CHAVE_PUBLICA_WINDOWS
AllowedIPs = 10.66.0.2/32
```

Depois de revisar `ens3`, ative `sudo systemctl enable --now wg-quick@wg0` e teste `sudo wg`. As regras `PostUp` são reversíveis com `wg-quick down wg0`; persistência de iptables deve ser planejada separadamente se for necessária.

## Cliente Windows

Instale WireGuard oficial, gere as chaves pela interface e importe um perfil como este (proteja o arquivo, pois contém chave privada):

```ini
[Interface]
PrivateKey = CHAVE_PRIVADA_WINDOWS
Address = 10.66.0.2/24
DNS = 1.1.1.1

[Peer]
PublicKey = CHAVE_PUBLICA_SERVIDOR
Endpoint = IP_DA_ORACLE:51820
AllowedIPs = 0.0.0.0/0
PersistentKeepalive = 25
```

Ative e confirme `curl https://api.ipify.org` e uma consulta DNS (`Resolve-DnsName example.com`). Ative o kill switch da interface WireGuard somente se aceitar que todo tráfego daquele Windows seja bloqueado quando a VPN cair. Para desligamento intencional, desative o túnel na interface; a rede normal volta pelas rotas usuais. Para encaminhar apenas bots, use uma máquina/VM dedicada, ou mantenha o SOCKS por processo; split tunneling por aplicativo no Windows requer desenho e testes específicos, não uma regra genérica segura.

## Reversão

Desative o perfil Windows. Na Oracle, `sudo systemctl disable --now wg-quick@wg0`, remova `/etc/wireguard/wg0.conf`, o arquivo sysctl e as regras UFW/NSG criadas especificamente para UDP/51820 após verificar que não há pares ativos. Não remova a regra SSH administrativa.
