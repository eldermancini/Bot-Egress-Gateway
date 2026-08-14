import pathlib
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "python"))
from egress_proxy import EgressConfig, verificar_saida  # noqa: E402


def config(**overrides):
    values = dict(enabled=True, proxy_type="socks5h", host="127.0.0.1", port=1080,
                  fail_closed=True, expected_ip="198.51.100.42", ip_check_url="https://check.invalid", timeout_seconds=1)
    values.update(overrides)
    return EgressConfig(**values)


class EgressIpTests(unittest.TestCase):
    @patch("egress_proxy.socket.create_connection")
    def test_expected_ip_is_accepted(self, create_connection):
        create_connection.return_value.__enter__.return_value = Mock()
        session = Mock()
        session.get.return_value = Mock(text="198.51.100.42\n")
        session.get.return_value.raise_for_status.return_value = None
        self.assertEqual(verificar_saida(config(), session), "198.51.100.42")
        self.assertEqual(session.get.call_args.kwargs["proxies"]["https"], "socks5h://127.0.0.1:1080")
