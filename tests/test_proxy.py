import pathlib
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "python"))
from egress_proxy import EgressConfig, configurar_proxy, proxies_requests  # noqa: E402


def config():
    return EgressConfig(True, "socks5h", "127.0.0.1", 1080, True, "198.51.100.42")


class ProxyConfigurationTests(unittest.TestCase):
    def test_requests_uses_remote_dns_scheme(self):
        self.assertEqual(proxies_requests(config())["https"], "socks5h://127.0.0.1:1080")

    @patch("egress_proxy.verificar_saida", return_value="198.51.100.42")
    def test_chromium_options_work_for_chrome_opera_and_opera_gx(self, _proxy_up):
        for browser in ("Chrome", "Opera", "Opera GX"):
            with self.subTest(browser=browser):
                options = Mock()
                configurar_proxy(options, config())
                self.assertIn("--proxy-server=socks5://127.0.0.1:1080", [c.args[0] for c in options.add_argument.call_args_list])
                self.assertIn("--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE localhost, EXCLUDE 127.0.0.1", [c.args[0] for c in options.add_argument.call_args_list])
