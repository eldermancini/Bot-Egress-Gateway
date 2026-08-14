import pathlib
import sys
import unittest
from unittest.mock import Mock, patch

import requests

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "python"))
from egress_proxy import EgressConfig, EgressProxyError, SessaoSegura, verificar_saida  # noqa: E402


def config(**overrides):
    values = dict(enabled=True, proxy_type="socks5h", host="127.0.0.1", port=1080,
                  fail_closed=True, expected_ip="198.51.100.42", ip_check_url="https://check.invalid", timeout_seconds=1)
    values.update(overrides)
    return EgressConfig(**values)


class FailClosedTests(unittest.TestCase):
    @patch("egress_proxy.socket.create_connection", side_effect=OSError("closed"))
    def test_tunnel_off_aborts_before_external_request(self, _connection):
        with self.assertRaisesRegex(EgressProxyError, "Proxy indisponível"):
            verificar_saida(config())

    @patch("egress_proxy.socket.create_connection")
    def test_wrong_egress_ip_aborts(self, connection):
        connection.return_value.__enter__.return_value = Mock()
        session = Mock()
        session.get.return_value = Mock(text="203.0.113.9")
        session.get.return_value.raise_for_status.return_value = None
        with self.assertRaisesRegex(EgressProxyError, "IP de saída inesperado"):
            verificar_saida(config(), session)

    @patch("egress_proxy.verificar_saida", side_effect=EgressProxyError("offline"))
    def test_secure_session_never_falls_back_to_direct_connection(self, verified):
        session = SessaoSegura(config())
        with patch.object(requests.Session, "request") as direct_request:
            with self.assertRaises(EgressProxyError):
                session.get("https://example.invalid")
            direct_request.assert_not_called()
        verified.assert_called_once()
