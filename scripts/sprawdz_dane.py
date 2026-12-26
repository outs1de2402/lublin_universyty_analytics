"""Test danych: sprawdza, czy zestawienie zgadza sie z raportem RAD-on.

Liczby kontrolne zostaly odczytane recznie z interfejsu raportu
"Panstwa pochodzenia studentow cudzoziemcow" (filtr: Miasto = Lublin, rok 2025).
Jesli ten test padnie, to znaczy ze zrodlo przeliczylo dane albo my cos zepsulismy.
"""

import csv
import sys
from pathlib import Path

PLIK = Path(__file__).resolve().parents[1] / "data" / "gold" / "cudzoziemcy_lublin_agg.csv"

KONTROLE = {
    ("2025", "ukraina"): 4280,
    ("2025", "zimbabwe"): 1072,
    ("2019", "ukraina"): 3459,
}


def main() -> int:
    with PLIK.open(encoding="utf-8") as fh:
        wiersze = list(csv.DictReader(fh, delimiter=";"))

    if len(wiersze) != 63:
        print(f"BLAD: oczekiwano 63 wierszy (9 uczelni x 7 lat), jest {len(wiersze)}")
        return 1

    bledy = 0
    for (rok, kolumna), oczekiwane in KONTROLE.items():
        suma = sum(int(w[kolumna]) for w in wiersze if w["rok"] == rok)
        status = "OK " if suma == oczekiwane else "BLAD"
        print(f"{status} {rok} {kolumna}: {suma} (oczekiwane {oczekiwane})")
        if suma != oczekiwane:
            bledy += 1

    for w in wiersze:
        skladowe = sum(int(w[k]) for k in ("ukraina", "zimbabwe", "bialorus", "indie", "nigeria"))
        if skladowe > int(w["cudzoziemcy_ogolem"]):
            print(f"BLAD: {w['rok']} {w['uczelnia']} - suma krajow przekracza ogolem")
            bledy += 1
        if not 0 <= int(w["hhi"]) <= 10000:
            print(f"BLAD: {w['rok']} {w['uczelnia']} - HHI poza zakresem 0-10000")
            bledy += 1

    print("Wszystko sie zgadza." if not bledy else f"Bledow: {bledy}")
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())
