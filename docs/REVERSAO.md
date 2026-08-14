# Reversão e recuperação

## Túnel SSH

Execute `powershell -ExecutionPolicy Bypass -File .\windows\parar_tunel.ps1`. Para desativar permanentemente, remova a tarefa com `Unregister-ScheduledTask -TaskName 'Bot Egress SSH Tunnel'` e retire as variáveis `EGRESS_*` dos ambientes dos bots. A rede normal do Windows não foi alterada por esse método.

## SSH/UFW Oracle

Se a segunda sessão ainda estiver aberta, remova o arquivo de hardening adicionado, valide `sudo sshd -t` e recarregue: `sudo rm /etc/ssh/sshd_config.d/99-egress-hardening.conf && sudo sshd -t && sudo systemctl reload ssh`. Para UFW, confira primeiro `sudo ufw status numbered`; depois remova apenas a regra criada pelo projeto, ou desabilite temporariamente com `sudo ufw disable`. Atualize também a VCN/NSG para restaurar uma regra de SSH conhecida. Se perdeu todo acesso, use o Console/serial da Oracle para restaurar SSH/UFW; nunca elimine a única sessão funcional antes de testar a substituta.

## WireGuard

No Windows, desative o túnel na interface WireGuard; na Oracle, `sudo systemctl disable --now wg-quick@wg0`. Remova as regras NAT/forwarding específicas de `wg0` somente depois de desativar a interface. Veja a seção de reversão em [wireguard/README.md](../oracle/wireguard/README.md).
