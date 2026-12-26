"""Warstwa BRONZE: pobiera surowe dane z API RAD-on do plikow JSONL.

Uruchomienie:
    python -m src.extract all
    python -m src.extract institutions
    python -m src.extract courses --tylko-lublin
    python -m src.extract fees

Pliki trafiaja do data/bronze/<encja>__<data>.jsonl - jeden rekord na linie,
dokladnie tak jak zwrocilo API. Nic nie jest tu czyszczone ani laczone.
"""

from __future__ import annotations

import argparse
import json
import logging
from datetime import date
from pathlib import Path
from typing import Any, Dict, Iterable, List

import yaml

from .radon_client import RadonClient

ROOT = Path(__file__).resolve().parents[1]
BRONZE = ROOT / "data" / "bronze"
CONFIG = ROOT / "config" / "uczelnie.yml"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("extract")


def wczytaj_uczelnie() -> List[Dict[str, Any]]:
    with CONFIG.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)["uczelnie"]


def zapisz_jsonl(nazwa: str, rekordy: Iterable[Dict[str, Any]]) -> Path:
    BRONZE.mkdir(parents=True, exist_ok=True)
    sciezka = BRONZE / f"{nazwa}__{date.today().isoformat()}.jsonl"
    liczba = 0
    with sciezka.open("w", encoding="utf-8") as fh:
        for rekord in rekordy:
            fh.write(json.dumps(rekord, ensure_ascii=False) + "\n")
            liczba += 1
    log.info("Zapisano %s rekordow do %s", liczba, sciezka.relative_to(ROOT))
    return sciezka


def extract_institutions(client: RadonClient, tylko_lublin: bool) -> None:
    if tylko_lublin:
        zapisz_jsonl("institutions", client.institutions(city="Lublin"))
    else:
        # cala Polska - potrzebne do porownan krajowych
        zapisz_jsonl("institutions", client.institutions())


def extract_courses(client: RadonClient, tylko_lublin: bool) -> None:
    def generuj():
        if tylko_lublin:
            for uczelnia in wczytaj_uczelnie():
                log.info("Kierunki: %s", uczelnia["nazwa"])
                yield from client.courses(mainInstitutionUuid=uczelnia["uuid"])
        else:
            yield from client.courses(leadingInstitutionVoivodeshipCode="PL81")

    zapisz_jsonl("courses", generuj())


def extract_fees(client: RadonClient) -> None:
    def generuj():
        for uczelnia in wczytaj_uczelnie():
            log.info("Oplaty: %s", uczelnia["nazwa"])
            yield from client.course_fees(institutionUuid=uczelnia["uuid"])

    zapisz_jsonl("course_fees", generuj())


def main() -> None:
    parser = argparse.ArgumentParser(description="Pobieranie danych POL-on do warstwy bronze")
    parser.add_argument("encja", choices=["institutions", "courses", "fees", "all"])
    parser.add_argument("--tylko-lublin", action="store_true", help="ogranicz do uczelni z config/uczelnie.yml")
    args = parser.parse_args()

    client = RadonClient()
    if args.encja in ("institutions", "all"):
        extract_institutions(client, args.tylko_lublin)
    if args.encja in ("courses", "all"):
        extract_courses(client, args.tylko_lublin or args.encja == "all")
    if args.encja in ("fees", "all"):
        extract_fees(client)


if __name__ == "__main__":
    main()
