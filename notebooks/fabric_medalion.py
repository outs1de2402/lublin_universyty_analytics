# Notebook dla Microsoft Fabric - uruchamiac w Lakehouse jako notatnik PySpark.
# Warstwy: bronze (surowe JSONL z API) -> silver (oczyszczone) -> gold (model gwiazdy).
# Pliki bronze wgrywamy do Files/bronze/ w Lakehouse albo zapisujemy tu wprost z API.

# MARKDOWN ---------------------------------------------------------------
# # Studenci cudzoziemcy na uczelniach Lublina
# Zrodlo: RAD-on / POL-on (sprawozdanie S-10 dla GUS), stan na 31 grudnia danego roku.
# Jednostka obserwacji: **studiowanie**, nie student.

# CELL -------------------------------------------------------------------
from pyspark.sql import functions as F
from pyspark.sql.types import IntegerType, StringType, StructField, StructType

LAKEHOUSE = "Files"
BRONZE_PATH = f"{LAKEHOUSE}/bronze/studenci_cudzoziemcy"

schemat = StructType([
    StructField("rok", IntegerType(), False),
    StructField("uczelnia_id", IntegerType(), False),
    StructField("uczelnia", StringType(), False),
    StructField("panstwo_iso2", StringType(), False),
    StructField("liczba_studiowan", IntegerType(), False),
])

bronze = spark.read.schema(schemat).json(f"{BRONZE_PATH}/*.jsonl")
bronze.write.mode("overwrite").format("delta").saveAsTable("bronze_studenci_cudzoziemcy")
print("bronze:", bronze.count())

# CELL -------------------------------------------------------------------
# SILVER: odrzucamy zera i braki, normalizujemy kody panstw, dokladamy flage UE.

UE = {"at","be","bg","hr","cy","cz","dk","ee","fi","fr","de","gr","hu","ie","it",
      "lv","lt","lu","mt","nl","pl","pt","ro","sk","si","es","se"}

silver = (
    spark.table("bronze_studenci_cudzoziemcy")
    .filter(F.col("liczba_studiowan") > 0)
    .withColumn("panstwo_iso2", F.lower(F.trim(F.col("panstwo_iso2"))))
    .withColumn("czy_ue", F.col("panstwo_iso2").isin(list(UE)))
    .withColumn("czy_ukraina", F.col("panstwo_iso2") == F.lit("ua"))
    .dropDuplicates(["rok", "uczelnia_id", "panstwo_iso2"])
)
silver.write.mode("overwrite").format("delta").saveAsTable("silver_studiowania")
print("silver:", silver.count())

# CELL -------------------------------------------------------------------
# GOLD: model gwiazdy - fakt + wymiary. Power BI podpina sie do tych tabel.

dim_uczelnia = (
    silver.select("uczelnia_id", "uczelnia").distinct()
    .withColumn(
        "rodzaj",
        F.when(F.col("uczelnia_id").isin(3834, 3854, 3890, 3865), F.lit("publiczna"))
         .when(F.col("uczelnia_id") == 3842, F.lit("koscielna"))
         .otherwise(F.lit("niepubliczna")),
    )
)
dim_uczelnia.write.mode("overwrite").format("delta").saveAsTable("gold_dim_uczelnia")

dim_rok = silver.select("rok").distinct().orderBy("rok")
dim_rok.write.mode("overwrite").format("delta").saveAsTable("gold_dim_rok")

dim_panstwo = (
    silver.select("panstwo_iso2", "czy_ue").distinct()
)
dim_panstwo.write.mode("overwrite").format("delta").saveAsTable("gold_dim_panstwo")

fakt = silver.select("rok", "uczelnia_id", "panstwo_iso2", "liczba_studiowan")
fakt.write.mode("overwrite").format("delta").saveAsTable("gold_fakt_studiowania")

# CELL -------------------------------------------------------------------
# GOLD: tabela wskaznikow - HHI koncentracji panstw pochodzenia.
# HHI = suma kwadratow udzialow procentowych. 10000 = wszyscy z jednego kraju.

okno_suma = F.sum("liczba_studiowan").over(
    __import__("pyspark").sql.Window.partitionBy("rok", "uczelnia_id")
)

wskazniki = (
    silver
    .withColumn("suma_uczelnia_rok", okno_suma)
    .withColumn("udzial_proc", F.col("liczba_studiowan") / F.col("suma_uczelnia_rok") * 100)
    .groupBy("rok", "uczelnia_id")
    .agg(
        F.first("suma_uczelnia_rok").alias("cudzoziemcy_ogolem"),
        F.sum(F.when(F.col("czy_ukraina"), F.col("liczba_studiowan")).otherwise(0)).alias("ukraina"),
        F.countDistinct("panstwo_iso2").alias("liczba_panstw"),
        F.round(F.sum(F.pow(F.col("udzial_proc"), 2))).alias("hhi"),
    )
    .withColumn("udzial_ukrainy_proc", F.round(F.col("ukraina") / F.col("cudzoziemcy_ogolem") * 100, 1))
)
wskazniki.write.mode("overwrite").format("delta").saveAsTable("gold_wskazniki")
display(wskazniki.orderBy("rok", "uczelnia_id"))

# CELL -------------------------------------------------------------------
# Kontrola jakosci: suma studiowan Ukraincow w Lublinie za 2025 ma dac 4280.
kontrola = (
    spark.table("gold_fakt_studiowania")
    .filter((F.col("rok") == 2025) & (F.col("panstwo_iso2") == "ua"))
    .agg(F.sum("liczba_studiowan").alias("ua_2025"))
)
display(kontrola)
assert kontrola.collect()[0]["ua_2025"] == 4280, "Dane nie zgadzaja sie z raportem RAD-on"
