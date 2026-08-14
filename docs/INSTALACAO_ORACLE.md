# Preparação da VM Oracle Ubuntu

## Antes de qualquer mudança

Mantenha a sessão atual aberta e abra uma **segunda sessão** por chave SSH. Só prossiga quando ambas funcionarem. No Console Oracle, confirme que há acesso serial/console de recuperação. Atualizar SSH, UFW, VCN/NSG ou rotas de forma incorreta pode bloquear o acesso administrativo.

Para o SOCKS por SSH, o servidor já encaminha conexões por padrão na maioria das instalações Ubuntu. A porta necessária é somente `TCP/22`; `1080` nunca é aberta na Oracle.

## Procedimento manual

1. Atualize: `sudo apt update && sudo apt upgrade`.
2. Confirme a chave em `~ubuntu/.ssh/authorized_keys`, permissões `700` para `.ssh` e `600` para `authorized_keys`.
3. Em `/etc/ssh/sshd_config.d/99-egress-hardening.conf`, use `PasswordAuthentication no`, `PermitRootLogin no` e `PubkeyAuthentication yes`. Valide com `sudo sshd -t`; **só então** aplique `sudo systemctl reload ssh`.
4. Instale/ative UFW com regra administrativa estreita: `sudo ufw allow from SEU_IP_PUBLICO/32 to any port 22 proto tcp`, depois `sudo ufw enable` e `sudo ufw status verbose`.
5. Na VCN Security List/NSG, permita `TCP/22` somente do mesmo IP/CIDR. Remova regras amplas de SSH quando o acesso estiver confirmado. Não exponha 1080, 3128 ou 51820 sem a respectiva implementação e necessidade.

O script `oracle/preparar_servidor.sh` encapsula essas mudanças, mas só age com `--apply --admin-cidr X.X.X.X/32 --confirm-key-login`; leia-o primeiro. Fail2ban é opcional: faz sentido se a porta SSH estiver inevitavelmente exposta a uma origem ampla; com uma regra de origem estreita, o benefício é menor.
