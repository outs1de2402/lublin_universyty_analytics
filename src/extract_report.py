"""Warstwa BRONZE, czesc druga: dane o studentach cudzoziemcach z raportow RAD-on.

W katalogu API RAD-on nie ma uslugi studenckiej, ale portal renderuje raporty
z tego samego backendu, ktory odpowiada pod publicznym endpointem:

    POST https://radon.nauka.gov.pl/opendata/report/execute?logRequest=false
    Content-Type: application/json
    {"id":"<id raportu>","lang":"pl","params":[{"id":"year","value":[2024]}, ...]}

Autoryzacja: brak. Odpowiedz zawiera sekcje; sekcja `map_1` ma `datasets[0].data`
w postaci [{"x":"<kod ISO panstwa>","y":<liczba studiowan>}].

Endpoint ustalony przez podejrzenie ruchu sieciowego raportu w przegladarce.
To publiczne dane, ten sam zakres co w interfejsie - tyle ze bez klikania.

Uruchomienie:
    python -m src.extract_report
"""

from __future__ import annotations

import json
import logging
import time
from datetime import date
from pathlib import Path
from typing import Any, Dict, Iterator, List

import requests

ROOT = Path(__file__).resolve().parents[1]
BRONZE = ROOT / "data" / "bronze"

URL = "https://radon.nauka.gov.pl/opendata/report/execute"
REPORT_ID = "studenci_cudzoziemcy_mapa_2025"
LATA = [2019, 2020, 2021, 2022, 2023, 2024, 2025]

# id uczelni w slowniku raportu (parametr institution_id) - to INNE id niz
# institutionUuid z POL-on, dlatego trzymamy mapowanie w jednym miejscu.
# Nazwy tez sie roznia: w raporcie WSEI wystepuje jako "Lubelska Akademia WSEI".
UCZELNIE = {
    2154: "Uniwersytet WSEI w Lublinie",
    3834: "Uniwersytet Marii Curie-Sklodowskiej w Lublinie",
    3854: "Politechnika Lubelska",
    3842: "Katolicki Uniwersytet Lubelski Jana Pawla II",
    3890: "Uniwersytet Medyczny w Lublinie",
    3865: "Uniwersytet Przyrodniczy w Lublinie",
    2346: "Wyzsza Szkola Przedsiebiorczosci i Administracji w Lublinie",
    2254: "Akademia Nauk Stosowanych Wincentego Pola w Lublinie",
    2152: "Akademia Nauk Spolecznych i Medycznych w Lublinie",
}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("extract_report")


def pobierz(session: requests.Session, rok: int, uczelnia_id: int) -> List[Dict[str, Any]]:
    payload = {
        "id": REPORT_ID,
        "lang": "pl",
        "params": [
            {"id": "year", "value": [rok]},
            {"id": "institution_id", "value": [uczelnia_id]},
        ],
    }
    resp = session.post(
        URL,
        params={"logRequest": "false"},
        json=payload,
        timeout=60,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
    )
    resp.raise_for_status()
    dane = resp.json()
    if dane.get("errors"):
        log.warning("Raport zwrocil bledy dla %s/%s: %s", rok, uczelnia_id, dane["errors"])
    sekcja = next((s for s in dane.get("sections", []) if s.get("id") == "map_1"), None)
    if sekcja is None:
        return []
    zbiory = sekcja.get("datasets") or []
    return (zbiory[0].get("data") or []) if zbiory else []


def zbieraj() -> Iterator[Dict[str, Any]]:
    session = requests.Session()
    for rok in LATA:
        for uczelnia_id, nazwa in UCZELNIE.items():
            punkty = pobierz(session, rok, uczelnia_id)
            liczba = 0
            for punkt in punkty:
                wartosc = punkt.get("y")
                if not wartosc:
                    continue
                liczba += 1
                yield {
                    "rok": rok,
                    "uczelnia_id": uczelnia_id,
                    "uczelnia": nazwa,
                    "panstwo_iso2": punkt.get("x"),
                    "liczba_studiowan": wartosc,
                }
            log.info("%s / %s: %s panstw", rok, nazwa, liczba)
            time.sleep(0.2)


def main() -> None:
    BRONZE.mkdir(parents=True, exist_ok=True)
    cel = BRONZE / f"studenci_cudzoziemcy__{date.today().isoformat()}.jsonl"
    n = 0
    with cel.open("w", encoding="utf-8") as fh:
        for rekord in zbieraj():
            fh.write(json.dumps(rekord, ensure_ascii=False) + "\n")
            n += 1
    log.info("Zapisano %s rekordow do %s", n, cel.relative_to(ROOT))
    log.info("Kontrola: suma Ukrainy za 2025 powinna wynosic 4280 studiowan.")


if __name__ == "__main__":
    main()
