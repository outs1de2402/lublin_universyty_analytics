# Metodyka

Ten plik istnieje po to, zeby kazda liczba w raporcie dala sie obronic.
Jesli ktos zapyta "skad to wiesz", odpowiedz jest tutaj.

## Co dokladnie mierzymy

**Studiowanie, nie student.** Jednostka obserwacji w raportach RAD-on to
studiowanie. Jedna osoba zapisana na dwa kierunki liczy sie dwa razy. Suma
studiowan jest wiec zawsze wyzsza niz liczba osob, a roznica nie jest stala -
rosnie tam, gdzie wiecej osob studiuje rownolegle. Dlatego:

- kolumny nazywaja sie `liczba_studiowan`, nie `liczba_studentow`,
- opis osi na kazdym wykresie mowi "studiowania",
- nie porownujemy tych liczb wprost z danymi GUS o liczbie **osob**.

**Obywatelstwo, nie pochodzenie.** "Student z Ukrainy" to osoba z ukrainskim
obywatelstwem. W tej grupie sa zarowno ktos, kto przyjechal we wrzesniu, jak
i ktos, kto mieszka w Polsce od dziesieciu lat i skonczyl polskie liceum.
Danych o tym, kto jest kim, w zrodle nie ma i nie da sie ich dolozyc.

**Stan na 31 grudnia.** To zdjecie jednego dnia, nie srednia roczna. Student,
ktory zrezygnowal w listopadzie, nie istnieje w danych za ten rok.

## Zakres

| Wymiar | Zakres | Uwaga |
|---|---|---|
| Lata | 2019-2025 | tyle udostepnia slownik parametru `year` |
| Uczelnie | 9 z Lublina | wszystkie dzialajace, bez filii spoza miasta |
| Panstwa | wszystkie wystepujace | kody ISO-2, wartosci zerowe pomijane |

Studiowanie w filii uczelni jest w zrodle przypisywane do uczelni glownej.
Oznacza to, ze liczby dla uczelni z filiami poza Lublinem sa zawyzone wzgledem
samego miasta. Dotyczy to zwlaszcza uczelni niepublicznych.

## Wskazniki

**Udzial Ukrainy** = studiowania Ukraincow / wszystkie studiowania cudzoziemcow
na danej uczelni w danym roku. Mianownik to cudzoziemcy, nie wszyscy studenci -
inaczej wskaznik mieszalby dwie rozne rzeczy.

**HHI (indeks Herfindahla-Hirschmana)** = suma kwadratow udzialow procentowych
panstw pochodzenia. Zakres 0-10000. Interpretacja przyjeta w tym projekcie:

| HHI | Odczyt |
|---|---|
| ponizej 1500 | zdywersyfikowana rekrutacja |
| 1500-3000 | umiarkowana koncentracja |
| 3000-5000 | wyrazna zaleznosc od kilku rynkow |
| powyzej 5000 | uczelnia oparta w praktyce na jednym rynku |

Progi sa zapozyczone z analizy konkurencji na rynkach i sa **umowne** - sluza
porownaniu uczelni miedzy soba, nie sa norma prawna. Przy malych liczbach
wskaznik jest niestabilny: uczelnia z dziesiecioma cudzoziemcami z jednego kraju
dostaje HHI 10000, co nie znaczy nic ciekawego. Dlatego HHI pokazujemy tylko dla
uczelni z co najmniej 100 studiowaniami w danym roku.

## Kontrola jakosci

Trzy niezalezne sprawdzenia, zautomatyzowane w `scripts/sprawdz_dane.py`:

1. **Zgodnosc z interfejsem.** Suma studiowan Ukraincow w Lublinie za 2025
   policzona z API wynosi 4280. Ta sama liczba odczytana recznie z wykresu
   w raporcie RAD-on (filtr Miasto = Lublin) to rowniez 4280. Zimbabwe: 1072
   w obu zrodlach.
2. **Kompletnosc.** Zestawienie ma dokladnie 63 wiersze: 9 uczelni x 7 lat.
3. **Spojnosc wewnetrzna.** Suma wyszczegolnionych krajow nie moze przekraczac
   sumy ogolem, a HHI musi miescic sie w przedziale 0-10000.

## Czego ten zbior nie powie

- Ilu studentow faktycznie konczy studia - do tego potrzebne sa dane o absolwentach.
- Ile uczelnia na nich zarabia - znamy stawki czesnego, ale nie wiemy, ilu placi
  pelna stawke, a ilu ma stypendium albo znizke.
- Dlaczego potok z danego kraju rosnie albo wysycha - dane pokazuja "co",
  nigdy "dlaczego". Kazde wyjasnienie w tym repozytorium jest hipoteza i jest
  jako hipoteza oznaczone.
