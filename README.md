# Studenci z Ukrainy na uczelniach Lublina

Analiza umiedzynarodowienia lubelskich uczelni ze szczegolnym uwzglednieniem
studentow z Ukrainy: ilu ich jest, gdzie studiuja, jak zmienia sie ich udzial
i jak bardzo lubelskie uczelnie sa uzaleznione od jednego rynku rekrutacyjnego.

Punkt odniesienia: **Uniwersytet WSEI w Lublinie** na tle osmiu pozostalych
uczelni miasta. Dane: 2019-2025, dziewiec uczelni, ponad 2000 par uczelnia-panstwo.

## Pytania badawcze

1. Jak zmienialy sie liczby studentow z Ukrainy na poszczegolnych uczelniach Lublina?
2. Jak spada udzial Ukraincow wraz z naplywem studentow z Afryki i Azji?
3. Ktore uczelnie sa najbardziej uzaleznione od jednego kraju pochodzenia (HHI)?
4. Czy wysokosc czesnego wiaze sie z liczba studentow zagranicznych?
   **Odpowiedz: nie da sie tego sprawdzic** - publiczny rejestr oplat jest pusty
   dla wszystkich uczelni niepublicznych z Lublina. Szczegoly i dowody nizej.
5. Jakie kierunki oferuja uczelnie, ktore rosna najszybciej? (w toku)

![Cudzoziemcy w WSEI wedlug panstwa](docs/img/wsei-countries.png)

## Pierwsze wyniki

Umiedzynarodowienie Lublina to nie jedna historia, tylko trzy rozne modele:

- **Model wschodni** (UMCS, Politechnika, KUL, WSPA) - Ukraina plus Bialorus
  i niewiele poza tym. Politechnika Lubelska w 2025 ma cudzoziemcow z zaledwie
  7 panstw i HHI 7099, najwyzsze w miescie. To uczelnie najbardziej narazone na
  spadek rekrutacji zza wschodniej granicy.
- **Model afrykanski** (ANS Wincentego Pola, WSEI) - w ciagu dekady zbudowaly
  druga noge. W WSEI liczba cudzoziemcow wzrosla z 477 do 1750, a w latach
  2022-2024 studiowan z Zimbabwe bylo **wiecej niz z Ukrainy** (2023: 809 vs 638).
  W ANS Wincentego Pola Zimbabwe siegalo 1276 studiowan w 2022 roku.
- **Model globalny** (Uniwersytet Medyczny) - kierunki po angielsku, dominuje
  Tajwan, USA i Tajlandia, Ukraina to margines. Najnizsze HHI w miescie (1218),
  ale liczby spadaja: 1347 cudzoziemcow w 2019, 628 w 2025.

Calkowita liczba studiowan cudzoziemcow w Lublinie: 6 437 (2019) -> 7 898 (2025).
Ukraina: 3 459 -> 4 280. Zimbabwe: 246 -> 1 072.

Pelne zestawienie: [`data/gold/cudzoziemcy_lublin_agg.csv`](data/gold/cudzoziemcy_lublin_agg.csv).

![Trzy modele](docs/img/three-models.png)

## Czesne: pytanie bez odpowiedzi, i to jest wynik

Publiczny rejestr oplat (`/polon/courseFees`) mial pozwolic sprawdzic, czy
uczelnie rekrutujace najmocniej za granica biora mniej. Nie pozwala:

- **WSEI: 3 kierunki w rejestrze, zero kwot.**
- WSPA, ANS Wincentego Pola, KUL: zero rekordow oplat.
- Uniwersytet Przyrodniczy: 570 rekordow. Politechnika: 241.

Czyli rejestr dziala dla uczelni publicznych i jest pusty dokladnie tam, gdzie
zaczyna sie pytanie komercyjne. Wszystkie uczelnie, ktore zbudowaly rekrutacje
pozaeuropejska, nie raportuja nic.

Co da sie powiedziec: czesne dla cudzoziemcow w 2025/2026 na uczelniach
publicznych, ktore raportuja, to 2400-6400 zl za semestr na Politechnice
(mediana 3000), 3000-10000 na Przyrodniczym (mediana 3000) i 3000-4250 na UMCS.
Trzy uczelnie to nie jest proba, na ktorej liczy sie korelacje - i dlatego
ten projekt tego nie robi.

Dane: [`data/gold/pokrycie_rejestru_oplat.csv`](data/gold/pokrycie_rejestru_oplat.csv),
[`data/gold/czesne_cudzoziemcy.csv`](data/gold/czesne_cudzoziemcy.csv).

## Zrodla danych

| Zrodlo | Zakres | Dostep |
|---|---|---|
| RAD-on `/polon/*` REST API | instytucje, kierunki studiow, oplaty od studentow | automatyczny, bez klucza |
| RAD-on `/report/execute` | studiowania cudzoziemcow: uczelnia x panstwo x rok | automatyczny, bez klucza |
| GUS, "Szkolnictwo wyzsze w roku akademickim ..." | dane zbiorcze wg wojewodztw, do kontroli krzyzowej | recznie (XLSX) |
| ELA (ela.nauka.gov.pl) | losy absolwentow, zarobki wg kierunkow | warstwa rozszerzajaca |

Dokladne endpointy i pulapki: [`docs/zrodla-danych.md`](docs/zrodla-danych.md).

## Architektura

```
RAD-on API  ──> data/bronze/*.jsonl ──> data/silver/*.csv ──> PostgreSQL ──> Power BI
 (surowe)        (bez zmian)            (plaskie, typowane)   (gold: widoki)
                        │
                        └──────────> Fabric Lakehouse (Delta) ──> Power BI
                                     bronze / silver / gold
```

Dwie sciezki prowadza do tego samego modelu gwiazdy - lokalna na PostgreSQL
i chmurowa na Fabric. Projekt dziala w calosci na kazdej z nich.

- **bronze** - odpowiedz API bez zadnych zmian, jeden rekord na linie.
- **silver** - jeden wiersz = jedna obserwacja, kwoty jako liczby, daty jako daty.
- **gold** - model gwiazdy i wskazniki, gotowe pod raport.

## Uruchomienie

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m src.extract all --tylko-lublin   # uczelnie, kierunki, oplaty
python -m src.extract_report               # studenci cudzoziemcy 2019-2025
python -m src.transform                    # silver

psql -d lublin -f sql/01_schema.sql
psql -d lublin -f sql/02_gold.sql
```

Fabric: wgraj `data/bronze/*.jsonl` do `Files/bronze/` w Lakehouse i uruchom
[`notebooks/fabric_medalion.py`](notebooks/fabric_medalion.py).
Power BI: model, miary DAX i uklad stron w [`docs/powerbi.md`](docs/powerbi.md).

## Kontrola jakosci

Pipeline ma wbudowany test: suma studiowan Ukraincow w Lublinie za 2025 musi
wynosic **4 280**. Ta liczba zostala niezaleznie odczytana z interfejsu raportu
RAD-on i zgadza sie co do jednego ze suma policzona z API. Podobnie Zimbabwe: 1 072.

## Ograniczenia, o ktorych trzeba pamietac

- **Jednostka obserwacji to studiowanie, nie student.** Jedna osoba moze w tym
  samym czasie studiowac na dwoch kierunkach i liczy sie dwa razy. Dlatego
  kolumna nazywa sie `liczba_studiowan` - i tak trzeba to opisywac na wykresach.
- Dane sa stanem na 31 grudnia danego roku, nie srednia roczna.
- Obywatelstwo to nie to samo co miejsce zamieszkania ani pochodzenie: w liczbie
  "studenci z Ukrainy" sa tez osoby mieszkajace w Polsce od lat.
- Uczelnie maja inne identyfikatory i inne nazwy w POL-on i w slowniku raportu.
  Laczenie zawsze po id, nigdy po nazwie.
- Zadne dane osobowe nie sa przetwarzane. Wszystkie liczby sa zagregowane i publiczne.

## Stos

Python (requests, pandas), PostgreSQL, Microsoft Fabric (PySpark, Delta),
Power BI, Git.
