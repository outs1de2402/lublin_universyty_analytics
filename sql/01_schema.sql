-- Model danych: bronze -> silver -> gold (PostgreSQL)
-- bronze trzymamy jako pliki JSONL na dysku; w bazie zaczynamy od silver.

CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;

-- ---------------------------------------------------------------- SILVER

DROP TABLE IF EXISTS silver.f_studenci_cudzoziemcy CASCADE;
DROP TABLE IF EXISTS silver.f_oplaty CASCADE;
DROP TABLE IF EXISTS silver.dim_kierunek CASCADE;
DROP TABLE IF EXISTS silver.dim_uczelnia CASCADE;

CREATE TABLE silver.dim_uczelnia (
    uczelnia_uuid     uuid PRIMARY KEY,
    nazwa             text NOT NULL,
    rodzaj            text,              -- publiczna / niepubliczna / koscielna
    typ_uczelni       text,
    status            text,              -- Dzialajaca / W likwidacji / Zlikwidowana
    miasto            text,
    wojewodztwo       text,
    www               text,
    data_utworzenia   date,
    liczba_filii      smallint
);

CREATE TABLE silver.dim_kierunek (
    kierunek_uuid        uuid PRIMARY KEY,
    kierunek             text NOT NULL,
    uczelnia_uuid        uuid REFERENCES silver.dim_uczelnia(uczelnia_uuid),
    uczelnia             text,
    poziom               text,
    profil               text,
    isced                text,
    status               text,
    data_utworzenia      date,
    data_likwidacji      date,
    miasto               text,
    dyscyplina_wiodaca   text,
    liczba_uruchomien    smallint
);

CREATE TABLE silver.f_oplaty (
    id              bigserial PRIMARY KEY,
    uczelnia_uuid   uuid REFERENCES silver.dim_uczelnia(uczelnia_uuid),
    uczelnia        text,
    kierunek_uuid   uuid,
    kierunek        text,
    poziom          text,
    profil          text,
    rok_akademicki  text,
    rodzaj_oplaty   text,
    kod_rodzaju     text,
    czestotliwosc   text,
    kwota_pln       numeric(12,2)
);

-- Uwaga metodologiczna: jednostka obserwacji w raportach RAD-on to STUDIOWANIE,
-- nie student. Jedna osoba moze w tym samym czasie studiowac na kilku kierunkach,
-- wiec suma studiowan jest wyzsza niz liczba osob. Nazwa kolumny mowi o tym wprost.
CREATE TABLE silver.f_studenci_cudzoziemcy (
    id                bigserial PRIMARY KEY,
    rok               smallint NOT NULL,          -- stan na 31 grudnia danego roku
    uczelnia          text NOT NULL,
    uczelnia_uuid     uuid REFERENCES silver.dim_uczelnia(uczelnia_uuid),
    panstwo           text NOT NULL,
    poziom            text,
    forma             text,
    liczba_studiowan  integer NOT NULL
);

CREATE INDEX ix_cudz_rok      ON silver.f_studenci_cudzoziemcy (rok);
CREATE INDEX ix_cudz_panstwo  ON silver.f_studenci_cudzoziemcy (panstwo);
CREATE INDEX ix_cudz_uczelnia ON silver.f_studenci_cudzoziemcy (uczelnia_uuid);
CREATE INDEX ix_oplaty_ucz    ON silver.f_oplaty (uczelnia_uuid, rok_akademicki);
