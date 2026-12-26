# Zrodla danych - szczegoly techniczne

## 1. RAD-on / POL-on REST API (automatycznie)

Baza: `https://radon.nauka.gov.pl/opendata`
Autoryzacja: **brak**, API jest publiczne.
Lista wszystkich uslug: `GET /polon/metadata` (24 uslugi, stan 2026-12-21).

Stronicowanie: parametr `resultNumbers` (max 100) i `token`. Pierwsze zapytanie
wysyla pusty token, kazda odpowiedz zwraca `pagination.token`.
**Pulapka:** API zwraca token rowniez na ostatniej stronie, wiec warunkiem stopu
musi byc `pagination.maxCount` albo pusta strona, nie sam brak tokenu.

Uslugi uzywane w projekcie:

| Endpoint | Co daje | Kluczowe filtry |
|---|---|---|
| `/polon/institutions` | rejestr uczelni i instytucji naukowych, filie, status, adres | `city`, `voivodeshipCode`, `name`, `institutionUuid` |
| `/polon/courses` | kierunki studiow i ich uruchomienia, poziom, profil, ISCED, dyscypliny | `mainInstitutionUuid`, `leadingInstitutionCity`, `courseName` |
| `/polon/courseFees` | oplaty pobierane od studentow wg kierunku i roku akademickiego | `institutionUuid`, `courseUuid`, `kindCode` |

Przyklad, ktory zwrocil UUID-y do `config/uczelnie.yml`:

```
GET /polon/institutions?city=Lublin&resultNumbers=100&token=
```

**Czego w API nie ma:** liczby studentow i cudzoziemcow. W katalogu nie ma zadnej
uslugi studenckiej - sa instytucje, kierunki, oplaty, pracownicy, publikacje,
projekty, awanse. Dane o studentach sa wylacznie w raportach na portalu.

## 2. Raporty RAD-on (recznie)

Potrzebne raporty z sekcji "Studenci":

- **Studenci cudzoziemcy**
- **Panstwa pochodzenia studentow cudzoziemcow** - pozwala analizowac liczbe
  studiowan cudzoziemcow z poszczegolnych panstw na uczelniach w Polsce, w podziale
  na kategorie. Stan na 31 grudnia danego roku, zrodlo: sprawozdania uczelni
  skladane do GUS, generowane w POL-on, metodyka GUS + OPI PIB.
- **Absolwenci cudzoziemcy** i **Panstwa pochodzenia absolwentow cudzoziemcow**
  (warstwa rozszerzajaca: ilu z nich konczy studia)

**Eksport: sprawdzony 2026-12-21.** Nad kazdym wykresem jest przycisk POBIERZ,
ktory rozwija trzy opcje: `wykres PNG`, `dane XLSX`, `dane CSV`. Czyli dane da sie
pobrac maszynowo, z nalozonymi filtrami - nie trzeba przepisywac recznie.

Filtry raportu (sprawdzone): Rok, Plec, Wiek, Forma studiow, Poziom studiow,
Profil studiow, **Nazwa uczelni**, **Miasto**, Wojewodztwo, Rodzaj uczelni, Typ uczelni.
To wystarcza, zeby zrobic przekroj uczelnia x panstwo x rok.

Scenariusz pobierania: dla kazdego roku ustawiamy filtr Miasto = Lublin, zakladka
"Ranking panstw - liczba studentow", POBIERZ > dane CSV. Pliki ladujemy do
`data/manual/` z data pobrania w nazwie. Przy wiekszej liczbie lat warto to
zautomatyzowac Playwrightem - sciezka klikniec jest stala.

Pierwszy zweryfikowany przekroj (Miasto = Lublin, stan na 31.12.2025, top 10):
Ukraina 4 280, Zimbabwe 1 072, Bialorus 842, Indie 239, Nigeria 184, Tajwan 181,
Francja 110. Zimbabwe na drugim miejscu to nieoczywisty wynik i dobry punkt
wyjscia do analizy - warto sprawdzic, ktora uczelnia za to odpowiada.

Oczekiwany uklad `data/manual/studenci_cudzoziemcy.csv`:

```
rok,uczelnia,uczelnia_uuid,panstwo,poziom,forma,liczba_studiowan
```

Dodatkowo roczny raport PDF **"Cudzoziemcy na uczelniach w Polsce"** (edycje 2022,
2023, 2024) z `radon.nauka.gov.pl/opendata/reports/download/pdf/` - dobry do
kontroli krzyzowej liczb krajowych i do cytowania w opisie.

## 3. GUS (recznie)

Coroczna "Informacja sygnalna: Szkolnictwo wyzsze w roku akademickim ...".
Daje liczby studentow i cudzoziemcow wg wojewodztw - uzywamy do sprawdzenia,
czy suma po uczelniach Lublina zgadza sie z suma dla wojewodztwa lubelskiego.
Bank Danych Lokalnych ma wskaznik "Odsetek studentow cudzoziemcow", ale tylko
do poziomu wojewodztwa.

## 4. ELA (warstwa rozszerzajaca)

`ela.nauka.gov.pl` - losy absolwentow na podstawie danych ZUS i POL-on.
Pozwala dolozyc pytanie "co sie z nimi dalej dzieje": zarobki, bezrobocie,
migracje po dyplomie. Dane sa anonimowe i zagregowane.

## Kontrola jakosci

Przed kazda analiza:

1. Suma `liczba_studiowan` po uczelniach Lublina vs liczba dla wojewodztwa z GUS.
2. Suma dla Ukrainy w kraju vs liczba z raportu "Cudzoziemcy na uczelniach w Polsce".
3. Czy uczelnia nie zmienila nazwy w badanym okresie - API zwraca historie nazw
   w polu `names`, laczenie zawsze po `institutionUuid`, nigdy po nazwie.
4. Czy uczelnia nie jest "W likwidacji" / "Zlikwidowana" - takie rekordy zostaja
   w danych, ale na wykresach musza byc oznaczone.

## 5. Rejestr oplat `/polon/courseFees` - sprawdzony 2026-12-26

Usluga dziala i nie wymaga klucza, ale **pokrycie danych jest bardzo nierowne**.
Liczba kierunkow w rejestrze i liczba rekordow oplat dla uczelni Lublina:

| Uczelnia | Kierunki | Rekordy oplat | W tym dla cudzoziemcow |
|---|---:|---:|---:|
| Uniwersytet Przyrodniczy | 69 | 570 | 121 |
| Politechnika Lubelska | 34 | 241 | 56 |
| ANS Spolecznych i Medycznych | 13 | 38 | 0 |
| UMCS | 21 | 17 | 4 |
| Uniwersytet Medyczny | 21 | 12 | 0 |
| WSEI | 3 | 0 | 0 |
| KUL | 10 | 0 | 0 |
| WSPA | 24 | 0 | 0 |
| ANS Wincentego Pola | 17 | 0 | 0 |

Wniosek: rejestr nadaje sie do analizy uczelni publicznych, nie nadaje sie do
porownan publiczne vs niepubliczne. Kazda analiza czesnego oparta na tym zrodle
bez podania tej tabeli jest wprowadzaniem w blad.

Rodzaj oplaty istotny dla tego projektu nazywa sie w slowniku
"Ksztalcenie cudzoziemcow na studiach stacjonarnych". Kwoty sa podawane jako
liczby, czestotliwosc w osobnym polu ("Semestralna", "Roczna", "Jednorazowa") -
nie wolno ich sumowac bez sprawdzenia czestotliwosci.

### Pulapka techniczna

Parametr `institutionUuid` przyjmuje UUID z myslnikami. Niektore rozszerzenia
przegladarki blokuja zapytania z takim ciagiem w query string, biorac go za
token sesji. Przy wolaniu z Pythona problemu nie ma.
