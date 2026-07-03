import os
import findspark
findspark.init()

from pyspark.sql import SparkSession
from pyspark.sql.functions import col

# 1. INITIALISATION DU MOTEUR BIG DATA (SPARK & HADOOP LOCAL)
DOSSIER_PROJET = "/mnt/92A816A5A81687BD/D_Objet Connecté et Cyb_Sec/BIG_DATA/trav_bigData"
DOSSIER_DONNEES = os.path.join(DOSSIER_PROJET, "donnees")
CHEMIN_FICHIER = os.path.join(DOSSIER_DONNEES, "supermarket_sales - Sheet1.csv")

spark = SparkSession.builder \
    .appName("AnalyseVentesSupermarche") \
    .config("spark.sql.warehouse.dir", "/tmp/spark-warehouse") \
    .getOrCreate()

print("🚀 Étape 1 : Moteur Apache Spark et stockage Hadoop initialisés !")

# 2. CHARGEMENT DU FICHIER
if not os.path.exists(CHEMIN_FICHIER):
    print(f"❌ Erreur : Le fichier est introuvable au chemin : {CHEMIN_FICHIER}")
    spark.stop()
    exit()

df = spark.read.csv(CHEMIN_FICHIER, header=True, inferSchema=True)
print("📋 Étape 2 : Fichier chargé avec succès.")

# 3. NETTOYAGE DES DONNÉES (DATA CLEANING)
# Suppression des doublons et des lignes vides
df_nettoye = df.dropDuplicates().dropna()
print(f"🧹 Étape 3 : Nettoyage achevé. Lignes valides : {df_nettoye.count()}")

# 4. CALCULS BIG DATA (AGRÉGATIONS SPARK)
print("\n📊 Étape 4 : Calculs statistiques en cours...")

# Calcul A : Ventes totales par Ville (City)
ventes_par_ville = df_nettoye.groupBy("City").sum("Total").withColumnRenamed("sum(Total)", "Ventes_Totales")

# Calcul B : Ventes totales par Catégorie de produit (Product line)
ventes_par_categorie = df_nettoye.groupBy("Product line").sum("Total").withColumnRenamed("sum(Total)", "Ventes_Totales")

# 5. EXPORT VERS PANDAS POUR LES GRAPHIQUES
df_ville_pandas = ventes_par_ville.toPandas()
df_cat_pandas = ventes_par_categorie.toPandas()

# Sauvegarde des résultats propres
df_ville_pandas.to_csv(os.path.join(DOSSIER_DONNEES, "ventes_par_ville.csv"), index=False)
df_cat_pandas.to_csv(os.path.join(DOSSIER_DONNEES, "ventes_par_categorie.csv"), index=False)
print("💾 Étape 5 : Résultats consolidés sauvegardés sous format CSV léger.")

spark.stop()
