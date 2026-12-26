"""Warstwa SILVER: z surowego JSONL robi plaskie, typowane tabele.

    python -m src.transform

Wejscie:  data/bronze/*.jsonl  (API POL-on)
          data/manual/*.csv    (recznie pobrane zestawienia RAD-on / GUS)
Wyjscie:  data/silver/*.csv

Zasady:
  - jeden wiersz = jedna obserwacja, bez list i slownikow w komorkach,
  - kwoty i liczby jako liczby, daty jako daty,
  - nazwy kolumn snake_case po polsku,
  - nic nie jest agregowane - to robi warstwa gold.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BRONZE = ROOT / "data" / "bronze"
MANUAL = ROOT / "data" / "manual"
SILVER = ROOT / "data" / "silver"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("transform")


def najnowszy(encja: str) -> Optional[Path]:
    pliki = sorted(BRONZE.glob(f"{encja}__*.jsonl"))
    if not pliki:
        log.warning("Brak plikow bronze dla encji %s", encja)
        return None
    return pliki[-1]


def czytaj_jsonl(sciezka: Path) -> List[Dict]:
    with sciezka.open(encoding="utf-8") as fh:
        return [json.loads(linia) for linia in fh if linia.strip()]


def zapisz(df: pd.DataFrame, nazwa: str) -> None:
    SILVER.mkdir(parents=True, exist_ok=True)
    cel = SILVER / f"{nazwa}.csv"
    df.to_csv(cel, index=False, encoding="utf-8")
    log.info("%s: %s wierszy, %s kolumn -> %s", nazwa, len(df), df.shape[1], cel.relative_to(ROOT))


def dim_uczelnia() -> Optional[pd.DataFrame]:
    sciezka = najnowszy("institutions")
    if sciezka is None:
        return None
    rekordy = czytaj_jsonl(sciezka)
    df = pd.DataFrame(
        [
            {
                "uczelnia_uuid": r.get("institutionUuid"),
                "nazwa": r.get("name"),
                "rodzaj": r.get("iKindName"),
                "typ_uczelni": r.get("uTypeName"),
                "status": r.get("status"),
                "miasto": r.get("city"),
                "wojewodztwo": r.get("voivodeship"),
                "www": r.get("www"),
                "data_utworzenia": r.get("iStartDT"),
                "liczba_filii": len(r.get("branches") or []),
            }
            for r in rekordy
        ]
    )
    df["data_utworzenia"] = pd.to_datetime(df["data_utworzenia"], errors="coerce")
    df = df.drop_duplicates(subset="uczelnia_uuid")
    return df


def dim_kierunek() -> Optional[pd.DataFrame]:
    sciezka = najnowszy("courses")
    if sciezka is None:
        return None
    rekordy = czytaj_jsonl(sciezka)
    wiersze = []
    for r in rekordy:
        dyscypliny = r.get("disciplines") or []
        wiersze.append(
            {
                "kierunek_uuid": r.get("courseUuid"),
                "kierunek": r.get("courseName"),
                "uczelnia_uuid": r.get("mainInstitutionUuid") or r.get("leadingInstitutionUuid"),
                "uczelnia": r.get("mainInstitutionName") or r.get("leadingInstitutionName"),
                "poziom": r.get("levelName"),
                "profil": r.get("profileName"),
                "isced": r.get("iscedName"),
                "status": r.get("currentStatusName"),
                "data_utworzenia": r.get("creationDate"),
                "data_likwidacji": r.get("liquidationDate"),
                "miasto": r.get("leadingInstitutionCity"),
                "dyscyplina_wiodaca": (dyscypliny[0] or {}).get("disciplineName") if dyscypliny else None,
                "liczba_uruchomien": len(r.get("courseInstances") or []),
            }
        )
    df = pd.DataFrame(wiersze)
    for kol in ("data_utworzenia", "data_likwidacji"):
        df[kol] = pd.to_datetime(df[kol], errors="coerce")
    return df.drop_duplicates(subset="kierunek_uuid")


def f_oplaty() -> Optional[pd.DataFrame]:
    """Oplaty sa zagniezdzone: jeden kierunek ma liste oplat. Rozbijamy na wiersze."""
    sciezka = najnowszy("course_fees")
    if sciezka is None:
        return None
    wiersze = []
    for r in czytaj_jsonl(sciezka):
        for oplata in r.get("fees") or []:
            wiersze.append(
                {
                    "uczelnia_uuid": r.get("institutionUuid"),
                    "uczelnia": r.get("institutionName"),
                    "kierunek_uuid": r.get("courseUuid"),
                    "kierunek": r.get("courseName"),
                    "poziom": r.get("levelName"),
                    "profil": r.get("profileName"),
                    "rok_akademicki": oplata.get("academicYear"),
                    "rodzaj_oplaty": oplata.get("kind"),
                    "kod_rodzaju": oplata.get("kindCode"),
                    "czestotliwosc": oplata.get("frequency"),
                    "kwota_pln": oplata.get("amount"),
                }
            )
    df = pd.DataFrame(wiersze)
    if df.empty:
        return df
    # API oddaje kwote jako tekst; moze miec przecinek dziesietny
    df["kwota_pln"] = (
        df["kwota_pln"].astype(str).str.replace(r"\s", "", regex=True).str.replace(",", ".", regex=False)
    )
    df["kwota_pln"] = pd.to_numeric(df["kwota_pln"], errors="coerce")
    return df


def f_studenci_cudzoziemcy() -> Optional[pd.DataFrame]:
    """Zestawienia pobrane recznie z RAD-on (raport: Panstwa pochodzenia studentow cudzoziemcow).

    Oczekiwany uklad pliku data/manual/studenci_cudzoziemcy.csv:
        rok, uczelnia, uczelnia_uuid, panstwo, poziom, forma, liczba_studiowan
    Jednostka obserwacji w raporcie RAD-on to STUDIOWANIE, nie student -
    jedna osoba moze liczyc sie wiecej niz raz. Kolumna nazywa sie wprost.
    """
    sciezka = MANUAL / "studenci_cudzoziemcy.csv"
    if not sciezka.exists():
        log.warning("Brak %s - pomijam fakt o cudzoziemcach", sciezka.relative_to(ROOT))
        return None
    df = pd.read_csv(sciezka)
    wymagane = {"rok", "uczelnia", "panstwo", "liczba_studiowan"}
    brakujace = wymagane - set(df.columns)
    if brakujace:
        raise ValueError(f"W pliku {sciezka.name} brakuje kolumn: {sorted(brakujace)}")
    df["rok"] = pd.to_numeric(df["rok"], errors="coerce").astype("Int64")
    df["liczba_studiowan"] = pd.to_numeric(df["liczba_studiowan"], errors="coerce").astype("Int64")
    df["panstwo"] = df["panstwo"].str.strip()
    return df


def main() -> None:
    for nazwa, funkcja in (
        ("dim_uczelnia", dim_uczelnia),
        ("dim_kierunek", dim_kierunek),
        ("f_oplaty", f_oplaty),
        ("f_studenci_cudzoziemcy", f_studenci_cudzoziemcy),
    ):
        df = funkcja()
        if df is not None:
            zapisz(df, nazwa)


if __name__ == "__main__":
    main()
