# Warstwa prezentacji: Power BI

## Model (gwiazda)

```
gold_dim_rok ──┐
gold_dim_uczelnia ──┼── gold_fakt_studiowania ── gold_dim_panstwo
                    │
            gold_wskazniki (HHI, udzialy - tabela pomocnicza 1:1 z rok+uczelnia)
```

Relacje: jednokierunkowe, z wymiarow do faktu, kardynalnosc 1:*. `gold_wskazniki`
podlaczamy przez klucz zlozony `rok & uczelnia_id` (kolumna wyliczana) albo jako
osobna tabela z relacja do `gold_dim_uczelnia`.

## Miary DAX

```dax
Studiowania = SUM(gold_fakt_studiowania[liczba_studiowan])

Studiowania Ukraina =
CALCULATE([Studiowania], gold_dim_panstwo[panstwo_iso2] = "ua")

Udzial Ukrainy % =
DIVIDE([Studiowania Ukraina], [Studiowania])

Studiowania rok poprzedni =
CALCULATE([Studiowania], gold_dim_rok[rok] = MAX(gold_dim_rok[rok]) - 1)

Zmiana r/r % =
VAR Poprzedni = [Studiowania rok poprzedni]
RETURN DIVIDE([Studiowania] - Poprzedni, Poprzedni)

-- HHI liczony w locie, zeby reagowal na filtry (wersja z gold_wskazniki
-- jest wstepnie policzona i szybsza, ale nie filtruje sie po panstwie)
HHI =
VAR Suma = [Studiowania]
RETURN
SUMX(
    VALUES(gold_dim_panstwo[panstwo_iso2]),
    VAR Udzial = DIVIDE([Studiowania], Suma) * 100
    RETURN Udzial * Udzial
)

Liczba panstw = DISTINCTCOUNT(gold_fakt_studiowania[panstwo_iso2])

-- Uwaga przy opisach wizualow: to sa STUDIOWANIA, nie osoby.
Etykieta jednostki = "studiowania (jedna osoba moze byc liczona kilka razy)"
```

## Uklad raportu

**Strona 1 - Przeglad.** Cztery karty: studiowania ogolem, udzial Ukrainy,
liczba panstw, HHI. Wykres liniowy 2019-2025 z podzialem na uczelnie. Mapa
swiata wypelniona wartoscia `Studiowania` (kolumna ISO-2 ustawiona jako
kategoria geograficzna "Country/Region" - inaczej Power BI pomyli kody).

**Strona 2 - Uczelnie.** Wykres kolumnowy grupowany: Ukraina vs reszta swiata
per uczelnia. Tabela ze wskaznikami i warunkowym formatowaniem HHI: powyzej
5000 czerwony, 3000-5000 zolty, ponizej 3000 zielony.

**Strona 3 - Panstwa.** Wykres kaskadowy zmiany r/r wedlug panstw. Top 10 krajow
z suwakiem roku. Wyroznienie przypadku Zimbabwe.

**Strona 4 - Metoda.** Zrodlo, data pobrania, definicja studiowania, lista
ograniczen. Bez tej strony raport jest nie do obrony na rozmowie o prace.

## Pulapki, ktore widac dopiero przy skladaniu raportu

- Kody ISO-2 trzeba oznaczyc jako kategorie geograficzna, inaczej mapa potraktuje
  `in` jako tekst, a nie Indie.
- Rok jest liczba calkowita, nie data - nie wlaczac automatycznej hierarchii dat.
- Uczelnie laczyc po `uczelnia_id`, nigdy po nazwie: w POL-on i w slowniku raportu
  te same uczelnie maja inne nazwy (WSEI wystepuje jako "Lubelska Akademia WSEI").
- Przy filtrze na jedno panstwo miara HHI traci sens - ukryc ja wtedy zakladka
  albo opisac w tooltipie.
