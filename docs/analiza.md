# Analiza: trzy modele umiedzynarodowienia Lublina

Wszystkie liczby to studiowania cudzoziemcow, stan na 31 grudnia danego roku.
Zrodlo i zastrzezenia: [metodyka.md](metodyka.md).

## Punkt wyjscia

W 2019 roku na dziewieciu lubelskich uczelniach bylo 6 437 studiowan
cudzoziemcow, w 2025 - 7 898. Wzrost o 23%. To zdanie jest prawdziwe i zupelnie
nic nie mowi, bo pod ta srednia kryja sie trzy przeciwstawne trendy.

## Model wschodni

**UMCS, Politechnika Lubelska, KUL, WSPA.**

Ukraina i Bialorus, reszta swiata jako margines. UMCS ma najwieksze liczby
bezwzgledne w miescie (1 101 studiowan z Ukrainy i 488 z Bialorusi w 2025),
ale struktura od lat sie nie zmienia.

Politechnika Lubelska jest skrajnym przypadkiem: w 2025 roku mialaby
cudzoziemcow z zaledwie 7 panstw, przy HHI 7 099. W 2019 bylo ich 19.
Uczelnia nie tylko nie zdywersyfikowala rekrutacji - ona ja zawezila.

Hipoteza: brak oferty anglojezycznej zamyka te uczelnie na rynki pozaeuropejskie.
Do sprawdzenia na danych o kierunkach (`/polon/courses`, pole
`educationLanguageCode`) - to naturalny kolejny krok projektu.

## Model afrykanski

**ANS Wincentego Pola, Uniwersytet WSEI.**

Obie uczelnie w ciagu dekady zbudowaly druga noge rekrutacyjna.

| Rok | WSEI: Ukraina | WSEI: Zimbabwe | WSEI: ogolem |
|---|---|---|---|
| 2019 | 305 | 69 | 477 |
| 2021 | 348 | 373 | 980 |
| 2023 | 638 | 809 | 1 699 |
| 2025 | 905 | 533 | 1 750 |

W latach 2021-2024 studiowan z Zimbabwe w WSEI bylo wiecej niz z Ukrainy.
W ANS Wincentego Pola skala byla jeszcze wieksza: 1 276 studiowan z Zimbabwe
w 2022 roku, przy 467 z Ukrainy.

Potok z Zimbabwe osiagnal szczyt w latach 2022-2023 i od tego czasu maleje
(WSEI: 809 to 710 to 533). Jednoczesnie rosnie Indie (41 to 77 to 134) i utrzymuje
sie Nigeria. Wyglada to na wymiane rynku, nie na odwrot od rekrutacji
pozaeuropejskiej.

Hipoteza co do przyczyny spadku: zmiany wizowe albo wyczerpanie sie konkretnego
kanalu posrednika. Danych o tym w zrodle nie ma - to pytanie do osoby z dzialu
rekrutacji, nie do tabeli.

## Model globalny

**Uniwersytet Medyczny w Lublinie.**

Zupelnie inna uczelnia niz reszta miasta. Dominuja Tajwan, USA i Tajlandia,
Ukraina to kilkadziesiat studiowan rocznie. Najnizsze HHI w Lublinie - 1 218
w 2025 - czyli najbardziej zdywersyfikowana rekrutacja.

Problem w tym, ze liczby spadaja konsekwentnie: 1 347 studiowan w 2019,
628 w 2025. Czyli uczelnia najlepiej zdywersyfikowana jest jednoczesnie ta,
ktora traci najszybciej. Dywersyfikacja chroni przed szokiem na jednym rynku,
ale nie zastepuje popytu.

## Wniosek, ktory wychodzi poza same liczby

Narracja "polskie uczelnie zyja z ukrainskich studentow" jest jednoczesnie
prawdziwa i mylaca. Liczby z Ukrainy sa rekordowe - w Lublinie 3 459 w 2019
i 4 280 w 2025. Ale ich udzial w cudzoziemcach spada, bo inne rynki rosly
szybciej. Obie rzeczy sa prawda naraz i wiekszosc doniesien wybiera jedna z nich.

Dla uczelni praktyczne pytanie nie brzmi "ilu mamy Ukraincow", tylko
"co sie stanie, jesli za piec lat bedzie ich o jedna trzecia mniej".
Odpowiedz na to pytanie daje kolumna HHI, i dla czterech lubelskich uczelni
jest ona niepokojaca.

## Czesne: dlaczego to pytanie zostaje bez odpowiedzi

Hipoteza byla prosta: uczelnie, ktore najmocniej rekrutuja za granica, konkuruja
cena. Do sprawdzenia sluzy publiczny rejestr oplat w POL-on.

Rejestr tego nie udzwignie. Cztery lubelskie uczelnie - WSEI, WSPA,
ANS Wincentego Pola i KUL - nie maja w nim **ani jednego** rekordu oplaty.
To dokladnie te uczelnie, ktore zbudowaly rekrutacje pozaeuropejska. WSEI
figuruje w rejestrze z trzema kierunkami i zerem kwot, przy realnej ofercie
kilkudziesieciu kierunkow.

Raportuja za to uczelnie publiczne: Przyrodniczy 570 rekordow, Politechnika 241.
Czesne dla cudzoziemcow w 2025/2026 wynosi tam odpowiednio 3000-10000 zl
(mediana 3000) i 2400-6400 zl (mediana 3000) za semestr, a na UMCS 3000-4250 zl.

Trzy uczelnie to nie jest proba, na ktorej liczy sie korelacje. Mozna bylo
policzyc wspolczynnik i wstawic go do raportu - wyszlaby liczba, ktora nic nie
znaczy. Zamiast tego zostaje wynik negatywny z dowodem w postaci tabeli pokrycia.

Dla kogos, kto planuje komercyjna analize polskiego szkolnictwa wyzszego, to
prawdopodobnie najbardziej uzyteczna informacja w calym repozytorium: rejestr
oplat nie nadaje sie do porownan publiczne vs niepubliczne i trzeba szukac
danych gdzie indziej - na stronach uczelni albo wprost w dziekanatach.
