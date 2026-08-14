#!/usr/bin/env bash
set -euo pipefail
echo '== atualizações pendentes =='; apt list --upgradable 2>/dev/null || true
echo '== configuração SSH efetiva =='; sshd -T | grep -E 'passwordauthentication|permitrootlogin|pubkeyauthentication|allowtcpforwarding'
echo '== UFW =='; ufw status verbose || true
echo '== portas em escuta =='; ss -lntup
echo '== regras IPv4 =='; iptables -S 2>/dev/null || true
