#!/usr/bin/env bash
# Leia docs/INSTALACAO_ORACLE.md. Não executar sem uma segunda sessão SSH por chave aberta.
set -euo pipefail

apply=false; confirmed=false; admin_cidr=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --apply) apply=true ;;
    --confirm-key-login) confirmed=true ;;
    --admin-cidr) admin_cidr="${2:?CIDR ausente}"; shift ;;
    *) echo "Uso: $0 --apply --confirm-key-login --admin-cidr X.X.X.X/32" >&2; exit 2 ;;
  esac
  shift
done
if ! $apply; then echo "Modo de visualização: nenhuma mudança. Use --apply somente após validar a segunda sessão SSH."; exit 0; fi
if ! $confirmed || [[ -z "$admin_cidr" ]]; then echo "Recusado: informe --confirm-key-login e --admin-cidr." >&2; exit 2; fi
if [[ $EUID -ne 0 ]]; then echo "Execute com sudo." >&2; exit 1; fi

backup="/etc/ssh/sshd_config.d/99-egress-hardening.conf.bak.$(date +%Y%m%d%H%M%S)"
apt update
DEBIAN_FRONTEND=noninteractive apt -y upgrade
apt -y install ufw
if [[ -f /etc/ssh/sshd_config.d/99-egress-hardening.conf ]]; then cp /etc/ssh/sshd_config.d/99-egress-hardening.conf "$backup"; fi
install -d -m 755 /etc/ssh/sshd_config.d
cat > /etc/ssh/sshd_config.d/99-egress-hardening.conf <<'EOF'
PasswordAuthentication no
PermitRootLogin no
PubkeyAuthentication yes
EOF
sshd -t
ufw allow from "$admin_cidr" to any port 22 proto tcp
ufw --force enable
systemctl reload ssh
echo "Concluído. Mantenha a sessão atual e teste uma nova antes de fechar. Backup SSH: $backup"
