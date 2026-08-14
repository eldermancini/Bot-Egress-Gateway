"""Configura e valida uma saída SOCKS/HTTP em modo fail closed.

Este módulo nunca instala um proxy global no processo. Cada cliente precisa receber
explicitamente a configuração retornada por ele, evitando fallback acidental.
"""
from __future__ import annotations

import ipaddress
import logging
import os
import socket
from dataclasses import dataclass
from typing import Any, Mapping

import requests

try:
    from dotenv import load_dotenv
except ImportError:  # permite usar variáveis de ambiente sem python-dotenv
    load_dotenv = None

LOG = logging.getLogger(__name__)


class EgressProxyError(RuntimeError):
    """A saída segura não pôde ser comprovada; o bot deve encerrar."""


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _mask_ip(value: str) -> str:
    try:
        ip = ipaddress.ip_address(value)
    except ValueError:
        return "[inválido]"
    if ip.version == 4:
        parts = value.split(".")
        return f"{parts[0]}.{parts[1]}.***.***"
    return f"{value[:6]}***"


@dataclass(frozen=True)
class EgressConfig:
    enabled: bool
    proxy_type: str
    host: str
    port: int
    fail_closed: bool
    expected_ip: str
    ip_check_url: str = "https://api.ipify.org"
    timeout_seconds: float = 10.0

    @property
    def proxy_url(self) -> str:
        return f"{self.proxy_type}://{self.host}:{self.port}"

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None, dotenv_path: str | None = None) -> "EgressConfig":
        if dotenv_path and load_dotenv:
            load_dotenv(dotenv_path, override=False)
        values = os.environ if env is None else env
        enabled = _as_bool(values.get("EGRESS_PROXY_ENABLED"), False)
        proxy_type = values.get("EGRESS_PROXY_TYPE", "socks5h").strip().lower()
        if proxy_type not in {"socks5", "socks5h", "http", "https"}:
            raise EgressProxyError("EGRESS_PROXY_TYPE deve ser socks5, socks5h, http ou https.")
        host = values.get("EGRESS_PROXY_HOST", "127.0.0.1").strip()
        try:
            port = int(values.get("EGRESS_PROXY_PORT", "1080"))
        except ValueError as exc:
            raise EgressProxyError("EGRESS_PROXY_PORT deve ser numérica.") from exc
        if not 1 <= port <= 65535:
            raise EgressProxyError("EGRESS_PROXY_PORT deve estar entre 1 e 65535.")
        expected = values.get("EXPECTED_EGRESS_IP", "").strip()
        if enabled and not expected:
            raise EgressProxyError("EXPECTED_EGRESS_IP é obrigatório quando o gateway está ativo.")
        try:
            timeout = float(values.get("EGRESS_VERIFY_TIMEOUT_SECONDS", "10"))
        except ValueError as exc:
            raise EgressProxyError("EGRESS_VERIFY_TIMEOUT_SECONDS deve ser numérico.") from exc
        return cls(enabled, proxy_type, host, port, _as_bool(values.get("EGRESS_FAIL_CLOSED"), True), expected,
                   values.get("EGRESS_IP_CHECK_URL", "https://api.ipify.org").strip(), timeout)


def carregar_configuracao(dotenv_path: str | None = None) -> EgressConfig:
    """Carrega `.env` (se python-dotenv estiver instalado) e variáveis de ambiente."""
    if dotenv_path is None:
        dotenv_path = os.path.join(os.getcwd(), ".env")
    return EgressConfig.from_env(dotenv_path=dotenv_path)


def _raise_or_warn(config: EgressConfig, message: str) -> bool:
    if config.fail_closed:
        raise EgressProxyError(message)
    LOG.warning(message)
    return False


def verificar_proxy_ativo(config: EgressConfig | None = None) -> bool:
    """Garante que a porta local do proxy aceita TCP; não abre conexão direta a sites."""
    config = config or carregar_configuracao()
    if not config.enabled:
        return _raise_or_warn(config, "Gateway de saída está desativado; recusando iniciar sem uma rota comprovada.")
    try:
        with socket.create_connection((config.host, config.port), timeout=config.timeout_seconds):
            return True
    except OSError as exc:
        return _raise_or_warn(config, f"Proxy indisponível em {config.host}:{config.port}; bot interrompido. ({exc.__class__.__name__})")


def proxies_requests(config: EgressConfig | None = None) -> dict[str, str]:
    config = config or carregar_configuracao()
    if not config.enabled:
        raise EgressProxyError("Gateway desativado: não há configuração segura para requests.")
    # socks5h delega DNS ao proxy. Não use trust_env=True como fallback implícito.
    return {"http": config.proxy_url, "https": config.proxy_url}


def verificar_saida(config: EgressConfig | None = None, session: requests.Session | None = None) -> str:
    """Consulta o IP exclusivamente pelo proxy e compara com a Oracle configurada."""
    config = config or carregar_configuracao()
    verificar_proxy_ativo(config)
    client = session or requests.Session()
    client.trust_env = False
    try:
        response = client.get(config.ip_check_url, proxies=proxies_requests(config), timeout=config.timeout_seconds)
        response.raise_for_status()
        observed = response.text.strip()
        ipaddress.ip_address(observed)
    except (requests.RequestException, ValueError) as exc:
        _raise_or_warn(config, f"Não foi possível comprovar o IP pelo proxy; bot interrompido. ({exc.__class__.__name__})")
        return ""
    if observed != config.expected_ip:
        _raise_or_warn(config, f"IP de saída inesperado ({_mask_ip(observed)}; esperado {_mask_ip(config.expected_ip)}); bot interrompido.")
        return ""
    print(f"Gateway confirmado: saída {_mask_ip(observed)} (IP completo não é gravado em log).")
    return observed


def configurar_proxy(options: Any, config: EgressConfig | None = None) -> Any:
    """Configura Chrome, Opera ou Opera GX baseado em Chromium.

    Para Chromium, SOCKS5 envia a resolução de hosts por meio do proxy. O esquema
    aceito pelo navegador é `socks5://`, mesmo quando requests usa `socks5h://`.
    """
    config = config or carregar_configuracao()
    # Mesmo quando o chamador esquece a chamada explícita, não inicie Chromium
    # sem confirmar que a rota pelo SOCKS sai no IP configurado.
    verificar_saida(config)
    if config.proxy_type not in {"socks5", "socks5h"}:
        raise EgressProxyError("Selenium/Chromium neste projeto requer um proxy SOCKS5.")
    options.add_argument(f"--proxy-server=socks5://{config.host}:{config.port}")
    # O proxy SSH é local: ele também precisa ficar fora da regra que impede
    # resoluções DNS diretas. Sem esta exclusão, Chromium pode falhar ao abrir
    # a própria conexão para 127.0.0.1.
    options.add_argument("--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE localhost, EXCLUDE 127.0.0.1")
    options.add_argument("--disable-quic")  # evita UDP/QUIC fora de um SOCKS TCP
    return options


def configurar_requests(session: requests.Session | None = None, config: EgressConfig | None = None) -> requests.Session:
    """Devolve uma sessão que não usa proxy de ambiente nem rota direta."""
    config = config or carregar_configuracao()
    verificar_saida(config)
    client = session or requests.Session()
    client.trust_env = False
    client.proxies = proxies_requests(config)
    return client


class SessaoSegura(requests.Session):
    """Sessão requests que revalida o gateway antes de cada requisição."""

    def __init__(self, config: EgressConfig | None = None) -> None:
        super().__init__()
        self.egress_config = config or carregar_configuracao()
        self.trust_env = False
        self.proxies = proxies_requests(self.egress_config)

    def request(self, *args: Any, **kwargs: Any) -> requests.Response:
        verificar_saida(self.egress_config)
        kwargs["proxies"] = self.proxies
        return super().request(*args, **kwargs)
