"""Limites conservadores por domínio; bloqueios nunca acionam troca de IP."""
from __future__ import annotations

import time
from collections import defaultdict
from urllib.parse import urlparse


class DomainRateLimiter:
    def __init__(self, min_interval_seconds: float = 3.0) -> None:
        self.min_interval_seconds = min_interval_seconds
        self._last_request: dict[str, float] = defaultdict(float)

    def wait(self, url: str) -> None:
        domain = urlparse(url).netloc.lower()
        remaining = self.min_interval_seconds - (time.monotonic() - self._last_request[domain])
        if remaining > 0:
            time.sleep(remaining)
        self._last_request[domain] = time.monotonic()

    @staticmethod
    def should_pause(status_code: int | None, page_text: str = "") -> bool:
        signals = ("captcha", "cloudflare", "access denied", "too many requests")
        return status_code in {403, 429} or any(signal in page_text.lower() for signal in signals)
