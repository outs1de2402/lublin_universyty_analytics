# Foreign students at Lublin universities, 2019-2025

Seven years of Polish government data on where international students in Lublin
come from, rebuilt from public APIs and turned into a star-schema model you can
open in Power BI.

Reference point: **Uniwersytet WSEI w Lublinie**, benchmarked against the eight
other universities in the city. 9 universities x 7 years x every country of
origin = 2,029 university-country-year observations.

Polish version: [README.md](README.md).

![Foreign enrolments at WSEI by country](docs/img/wsei-countries.png)

## What the data shows

Lublin does not have one internationalisation story. It has three:

**The eastern model** - UMCS, Lublin University of Technology, KUL, WSPA.
Ukraine plus Belarus, and almost nothing else. Lublin University of Technology
had foreign students from just 7 countries in 2025, with a Herfindahl index of
7,099 - the most concentrated in the city, and the most exposed if eastern
recruitment slows down.

**The African model** - ANS Wincentego Pola and WSEI. Both built a second leg
over the decade. At WSEI the number of foreign enrolments went from 477 to 1,750,
and in 2022-2024 there were **more enrolments from Zimbabwe than from Ukraine**
(2023: 809 vs 638). At ANS Wincentego Pola, Zimbabwe peaked at 1,276 in 2022.

**The global model** - Medical University of Lublin. English-language programmes,
dominated by Taiwan, the US and Thailand; Ukraine is marginal. Lowest
concentration in the city (HHI 1,218), but the numbers are falling: 1,347 foreign
enrolments in 2019, 628 in 2025.

Across Lublin: 6,437 foreign enrolments in 2019, 7,898 in 2025.
Ukraine: 3,459 to 4,280. Zimbabwe: 246 to 1,072.

Ukrainian numbers are at a record high **and** their share is falling, because
other markets grew faster. Both statements are true, and most coverage picks one.

![Three models of internationalisation](docs/img/three-models.png)

## The tuition question, and why it has no answer

The obvious follow-up is whether tuition explains any of this: do the universities
that recruit hardest abroad charge less? Poland has a public register of student
fees, exposed through the RAD-on API, so this looked like a two-hour job.

It isn't answerable, and the reason is the finding:

| University | Type | Programmes in the fee register | Fee records | Fees for foreign students |
|---|---|---:|---:|---:|
| Uniwersytet Przyrodniczy | public | 69 | 570 | 121 |
| Lublin University of Technology | public | 34 | 241 | 56 |
| ANS Spolecznych i Medycznych | private | 13 | 38 | 0 |
| UMCS | public | 21 | 17 | 4 |
| Medical University | public | 21 | 12 | 0 |
| **WSEI** | private | **3** | **0** | **0** |
| KUL | church | 10 | 0 | 0 |
| WSPA | private | 24 | 0 | 0 |
| ANS Wincentego Pola | private | 17 | 0 | 0 |

Every university that built a non-European recruitment channel reports **zero**
fee records. WSEI appears in the register with three degree programmes and no
amounts at all. The register is usable for public universities and empty exactly
where the commercial question lives.

What can be said: among the public universities that do report, tuition for
foreign students in 2025/2026 runs 2,400-6,400 PLN per semester at Lublin Tech
(median 3,000), 3,000-10,000 at Uniwersytet Przyrodniczy (median 3,000) and
3,000-4,250 at UMCS. Three institutions is not a sample you can correlate
anything against, so this repository does not try.

A negative result with its evidence is still a result - and for anyone planning
to study Polish higher education commercially, it is probably the single most
useful thing in this repository.

## How the data was obtained

The RAD-on open data catalogue exposes 24 POL-on services - institutions,
degree programmes, tuition fees, staff, publications - but **no student service**.
Per-university student counts exist only inside the portal's interactive reports.

Those reports are rendered from a public endpoint that takes JSON filters and
needs no key:

```
POST https://radon.nauka.gov.pl/opendata/report/execute?logRequest=false
{"id":"studenci_cudzoziemcy_mapa_2025","lang":"pl",
 "params":[{"id":"year","value":[2025]},{"id":"institution_id","value":[2154]}]}
```

The response carries a `map_1` section whose `datasets[0].data` is a list of
`{"x": "<ISO-2 country>", "y": <enrolments>}`. That is the whole extractor.

## Data quality

The pipeline ships with a built-in check: total Ukrainian enrolments in Lublin
for 2025 must equal **4,280**. That figure was read independently from the report
UI and matches the API sum exactly. Zimbabwe likewise: 1,072.

## Known limitations

- The unit of observation is an **enrolment**, not a person. One student on two
  degree programmes is counted twice. Every chart label has to say so.
- Figures are a snapshot on 31 December of each year, not an annual average.
- Citizenship is not residence or origin: "students from Ukraine" includes people
  who have lived in Poland for years.
- Universities carry different ids and different names in POL-on and in the
  report dictionary. Join on id, never on name.
- No personal data is processed. Every figure is aggregated and public.

## Stack

Python (requests, pandas), PostgreSQL, Microsoft Fabric (PySpark, Delta),
Power BI, Git.

## Running it

```bash
pip install -r requirements.txt
python -m src.extract all --tylko-lublin   # institutions, programmes, fees
python -m src.extract_report               # foreign students 2019-2025
python -m src.transform                    # silver layer
psql -d lublin -f sql/01_schema.sql && psql -d lublin -f sql/02_gold.sql
```

Licence: MIT. Source data: RAD-on / POL-on (OPI PIB), based on the S-10 report
submitted by universities to Statistics Poland.
