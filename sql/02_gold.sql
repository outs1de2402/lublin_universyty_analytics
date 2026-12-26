-- Warstwa GOLD: widoki gotowe pod Power BI. Kazdy odpowiada na jedno pytanie.

-- 1. Ilu Ukraincow studiuje na danej uczelni i jaki maja udzial wsrod cudzoziemcow
CREATE OR REPLACE VIEW gold.v_ukraincy_per_uczelnia AS
SELECT
    f.rok,
    f.uczelnia,
    u.rodzaj                                              AS rodzaj_uczelni,
    SUM(f.liczba_studiowan) FILTER (WHERE f.panstwo = 'Ukraina') AS studiowania_ukraina,
    SUM(f.liczba_studiowan)                               AS studiowania_cudzoziemcy,
    ROUND(
        100.0 * SUM(f.liczba_studiowan) FILTER (WHERE f.panstwo = 'Ukraina')
        / NULLIF(SUM(f.liczba_studiowan), 0), 1
    )                                                     AS udzial_ukrainy_proc
FROM silver.f_studenci_cudzoziemcy f
LEFT JOIN silver.dim_uczelnia u USING (uczelnia_uuid)
GROUP BY f.rok, f.uczelnia, u.rodzaj;

-- 2. Dynamika rok do roku
CREATE OR REPLACE VIEW gold.v_dynamika_ukraina AS
SELECT
    rok,
    uczelnia,
    studiowania_ukraina,
    LAG(studiowania_ukraina) OVER (PARTITION BY uczelnia ORDER BY rok) AS rok_poprzedni,
    studiowania_ukraina - LAG(studiowania_ukraina) OVER (PARTITION BY uczelnia ORDER BY rok) AS zmiana_bezwzgledna,
    ROUND(
        100.0 * (studiowania_ukraina - LAG(studiowania_ukraina) OVER (PARTITION BY uczelnia ORDER BY rok))
        / NULLIF(LAG(studiowania_ukraina) OVER (PARTITION BY uczelnia ORDER BY rok), 0), 1
    ) AS zmiana_proc
FROM gold.v_ukraincy_per_uczelnia;

-- 3. Dywersyfikacja panstw pochodzenia - indeks HHI (0 = pelna dywersyfikacja,
--    10000 = wszyscy cudzoziemcy z jednego kraju). Mierzy ryzyko uczelni
--    opartej na jednym rynku rekrutacyjnym.
CREATE OR REPLACE VIEW gold.v_hhi_panstw AS
WITH udzialy AS (
    SELECT
        rok,
        uczelnia,
        panstwo,
        1.0 * SUM(liczba_studiowan) / NULLIF(SUM(SUM(liczba_studiowan)) OVER (PARTITION BY rok, uczelnia), 0) AS udzial
    FROM silver.f_studenci_cudzoziemcy
    GROUP BY rok, uczelnia, panstwo
)
SELECT
    rok,
    uczelnia,
    ROUND(SUM(POWER(udzial * 100, 2))) AS hhi,
    COUNT(*)                           AS liczba_panstw
FROM udzialy
GROUP BY rok, uczelnia;

-- 4. Cena studiow a liczba studentow z Ukrainy (oplata semestralna, studia I stopnia)
CREATE OR REPLACE VIEW gold.v_cena_vs_ukraina AS
SELECT
    u.rok,
    u.uczelnia,
    u.studiowania_ukraina,
    ROUND(AVG(o.kwota_pln), 0) AS srednia_oplata_semestr
FROM gold.v_ukraincy_per_uczelnia u
LEFT JOIN silver.f_oplaty o
       ON o.uczelnia = u.uczelnia
      AND o.czestotliwosc ILIKE '%semestr%'
      AND o.poziom ILIKE '%pierwszego%'
GROUP BY u.rok, u.uczelnia, u.studiowania_ukraina;

-- 5. Oferta kierunkow: co uczelnia w ogole oferuje (baza do analizy dopasowania)
CREATE OR REPLACE VIEW gold.v_oferta_kierunkow AS
SELECT
    u.nazwa            AS uczelnia,
    u.rodzaj           AS rodzaj_uczelni,
    k.isced            AS obszar_isced,
    k.poziom,
    COUNT(*)           AS liczba_kierunkow,
    COUNT(*) FILTER (WHERE k.status = 'Aktywny') AS aktywne
FROM silver.dim_kierunek k
JOIN silver.dim_uczelnia u USING (uczelnia_uuid)
GROUP BY u.nazwa, u.rodzaj, k.isced, k.poziom;
