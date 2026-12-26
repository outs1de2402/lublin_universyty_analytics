"""Generuje wykresy do README z zestawien w data/gold/."""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / "data" / "gold"
IMG = ROOT / "docs" / "img"
IMG.mkdir(parents=True, exist_ok=True)

TLO = "#FAFAF7"
TEKST = "#2B2B28"
SIATKA = "#DEDED6"
KOLORY = ["#2E5EAA", "#C9452F", "#E0A32E", "#4A8C6F", "#7A6CA8"]

plt.rcParams.update({
    "figure.facecolor": TLO,
    "axes.facecolor": TLO,
    "axes.edgecolor": SIATKA,
    "axes.labelcolor": TEKST,
    "text.color": TEKST,
    "xtick.color": TEKST,
    "ytick.color": TEKST,
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def wczytaj():
    with (GOLD / "cudzoziemcy_lublin_agg.csv").open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def tysiace(x, _):
    return f"{int(x):,}".replace(",", " ")


def wykres_wsei(dane):
    wsei = sorted([w for w in dane if w["uczelnia"] == "WSEI"], key=lambda w: w["rok"])
    lata = [int(w["rok"]) for w in wsei]
    serie = [
        ("Ukraine", "ukraina", KOLORY[0]),
        ("Zimbabwe", "zimbabwe", KOLORY[1]),
        ("India", "indie", KOLORY[2]),
        ("Nigeria", "nigeria", KOLORY[3]),
    ]
    fig, ax = plt.subplots(figsize=(9, 5))
    for etykieta, kolumna, kolor in serie:
        wartosci = [int(w[kolumna]) for w in wsei]
        ax.plot(lata, wartosci, marker="o", color=kolor, linewidth=2.2, label=etykieta)
        ax.annotate(f"{wartosci[-1]}", (lata[-1], wartosci[-1]),
                    textcoords="offset points", xytext=(8, -3), color=kolor, fontsize=10)
    ax.set_title("WSEI, Lublin: foreign enrolments by country of citizenship", fontsize=13, pad=14)
    ax.set_ylabel("enrolments (not people)")
    ax.set_xlim(2019, 2025.6)
    ax.grid(axis="y", color=SIATKA, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper left")
    fig.text(0.125, -0.02, "Source: RAD-on / POL-on, snapshot on 31 December of each year.",
             fontsize=9, color="#6B6B63")
    fig.tight_layout()
    fig.savefig(IMG / "wsei-countries.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def wykres_modele(dane):
    wybor = {
        "Lublin Tech": "Politechnika Lubelska",
        "ANS W. Pola": "ANS Wincentego Pola",
        "Medical Univ.": "Uniwersytet Medyczny",
        "WSEI": "WSEI",
        "UMCS": "UMCS",
    }
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    for i, (etykieta, nazwa) in enumerate(wybor.items()):
        rzedy = sorted([w for w in dane if w["uczelnia"] == nazwa], key=lambda w: w["rok"])
        lata = [int(w["rok"]) for w in rzedy]
        ax1.plot(lata, [int(w["cudzoziemcy_ogolem"]) for w in rzedy],
                 marker="o", color=KOLORY[i % len(KOLORY)], linewidth=2, label=etykieta)
        ax2.plot(lata, [int(w["hhi"]) for w in rzedy],
                 marker="o", color=KOLORY[i % len(KOLORY)], linewidth=2, label=etykieta)

    ax1.set_title("Foreign enrolments", fontsize=12)
    ax1.yaxis.set_major_formatter(FuncFormatter(tysiace))
    ax2.set_title("Concentration of countries of origin (HHI)", fontsize=12)
    ax2.axhline(5000, color="#C9452F", linestyle="--", linewidth=1)
    ax2.annotate("one-market dependence", (2019.1, 5200), color="#C9452F", fontsize=9)
    for ax in (ax1, ax2):
        ax.grid(axis="y", color=SIATKA, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.set_xlim(2019, 2025)
    ax2.legend(frameon=False, fontsize=9, loc="lower left", ncol=2)
    fig.suptitle("Three models of internationalisation in one city", fontsize=13)
    fig.tight_layout()
    fig.savefig(IMG / "three-models.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    dane = wczytaj()
    wykres_wsei(dane)
    wykres_modele(dane)
    print("Zapisano wykresy do docs/img/")
