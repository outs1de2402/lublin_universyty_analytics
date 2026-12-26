"""Klient otwartego API RAD-on (dane POL-on).

Dokumentacja uslug: https://radon.nauka.gov.pl/opendata/polon/metadata
Autoryzacja: brak - API jest publiczne.

Stronicowanie dziala na zasadzie tokenu: pierwsze zapytanie wysyla pusty token,
kazda odpowiedz zwraca pagination.token do pobrania kolejnej strony.
Uwaga: API zwraca token takze na ostatniej stronie, dlatego petla zatrzymuje sie
po osiagnieciu pagination.maxCount albo gdy strona wroci pusta.
"""

from __future__ import annotations

import logging
import time
from typing import Any, Dict, Iterator, Optional

import requests

BASE_URL = "https://radon.nauka.gov.pl/opendata"
MAX_PAGE_SIZE = 100

log = logging.getLogger(__name__)


class RadonError(RuntimeError):
    pass


class RadonClient:
    def __init__(
        self,
        base_url: str = BASE_URL,
        page_size: int = MAX_PAGE_SIZE,
        pause_s: float = 0.4,
        timeout_s: int = 60,
        max_retries: int = 3,
    ) -> None:
        if not 1 <= page_size <= MAX_PAGE_SIZE:
            raise ValueError(f"page_size musi byc w zakresie 1-{MAX_PAGE_SIZE}")
        self.base_url = base_url.rstrip("/")
        self.page_size = page_size
        self.pause_s = pause_s
        self.timeout_s = timeout_s
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def _get(self, url: str, params: Dict[str, Any]) -> Dict[str, Any]:
        last_exc: Optional[Exception] = None
        for attempt in range(1, self.max_retries + 1):
            try:
                resp = self.session.get(url, params=params, timeout=self.timeout_s)
                if resp.status_code == 429 or resp.status_code >= 500:
                    raise RadonError(f"HTTP {resp.status_code} dla {resp.url}")
                resp.raise_for_status()
                return resp.json()
            except Exception as exc:  # noqa: BLE001 - swiadomie lapiemy wszystko i ponawiamy
                last_exc = exc
                sleep_for = self.pause_s * (2 ** attempt)
                log.warning("Proba %s/%s nieudana (%s). Czekam %.1fs.", attempt, self.max_retries, exc, sleep_for)
                time.sleep(sleep_for)
        raise RadonError(f"Nie udalo sie pobrac {url}: {last_exc}")

    def iter_records(self, path: str, **filters: Any) -> Iterator[Dict[str, Any]]:
        """Zwraca kolejne rekordy z uslugi, przechodzac przez wszystkie strony.

        path: sciezka uslugi, np. "/polon/institutions".
        filters: parametry zapytania zgodne ze swaggerem danej uslugi.
        """
        url = f"{self.base_url}{path}"
        params = {k: v for k, v in filters.items() if v is not None}
        params["resultNumbers"] = self.page_size
        token = ""
        seen = 0
        max_count: Optional[int] = None
        seen_tokens: set[str] = set()

        while True:
            params["token"] = token
            payload = self._get(url, params)
            results = payload.get("results") or []
            pagination = payload.get("pagination") or {}
            if max_count is None:
                max_count = pagination.get("maxCount")
                log.info("%s: maxCount=%s", path, max_count)

            for row in results:
                seen += 1
                yield row

            if not results:
                break
            if max_count is not None and seen >= max_count:
                break
            next_token = pagination.get("token")
            if not next_token or next_token in seen_tokens:
                break
            seen_tokens.add(next_token)
            token = next_token
            time.sleep(self.pause_s)

        log.info("%s: pobrano %s rekordow", path, seen)

    # --- skroty do konkretnych uslug -------------------------------------

    def institutions(self, **filters: Any) -> Iterator[Dict[str, Any]]:
        return self.iter_records("/polon/institutions", **filters)

    def courses(self, **filters: Any) -> Iterator[Dict[str, Any]]:
        return self.iter_records("/polon/courses", **filters)

    def course_fees(self, **filters: Any) -> Iterator[Dict[str, Any]]:
        return self.iter_records("/polon/courseFees", **filters)
