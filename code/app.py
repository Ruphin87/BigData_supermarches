import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# -----------------------------------------------------------------------------
# Configuration du projet et chemins
# -----------------------------------------------------------------------------
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "donnees"
CITY_FILE = DATA_DIR / "ventes_par_ville.csv"
CATEGORY_FILE = DATA_DIR / "ventes_par_categorie.csv"
SALES_FILE = DATA_DIR / "supermarket_sales - Sheet1.csv"

# -----------------------------------------------------------------------------
# Chargement des données avec cache Streamlit
# -----------------------------------------------------------------------------
@st.cache_data
def load_global_sales_data(file_path: Path) -> pd.DataFrame:
    """
    Charge le dataset global du supermarché.
    Ce chargement est mis en cache grâce à Streamlit pour éviter
    de relire le CSV à chaque interaction du dashboard.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {file_path}")

    df = pd.read_csv(file_path)

    # Nettoyage et normalisation de base
    df = df.drop_duplicates().dropna(how="all")

    # Conversion des colonnes numériques utiles
    for colname in ["Unit price", "Quantity", "Tax 5%", "Total", "cogs", "gross income", "Rating"]:
        if colname in df.columns:
            df[colname] = pd.to_numeric(df[colname], errors="coerce")

    return df


@st.cache_data
def load_city_sales_data(file_path: Path) -> pd.DataFrame:
    """
    Charge le CSV déjà agrégé des ventes par ville.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {file_path}")

    df = pd.read_csv(file_path)
    df = df.drop_duplicates().dropna(how="all")

    if "City" not in df.columns or "Ventes_Totales" not in df.columns:
        raise ValueError("Le fichier ventes_par_ville.csv doit contenir les colonnes City et Ventes_Totales.")

    df["Ventes_Totales"] = pd.to_numeric(df["Ventes_Totales"], errors="coerce")
    return df


@st.cache_data
def load_category_sales_data(file_path: Path) -> pd.DataFrame:
    """
    Charge le CSV déjà agrégé des ventes par catégorie de produit.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {file_path}")

    df = pd.read_csv(file_path)
    df = df.drop_duplicates().dropna(how="all")

    if "Product line" not in df.columns or "Ventes_Totales" not in df.columns:
        raise ValueError("Le fichier ventes_par_categorie.csv doit contenir les colonnes Product line et Ventes_Totales.")

    df["Ventes_Totales"] = pd.to_numeric(df["Ventes_Totales"], errors="coerce")
    return df


# -----------------------------------------------------------------------------
# Thème visuel du dashboard
# -----------------------------------------------------------------------------
st.set_page_config(page_title="Dashboard Supermarché", page_icon="🛒", layout="wide")

st.markdown(
    """
    <style>
    .main {
        background-color: #f8f9fb;
    }
    .block-container {
        padding-top: 1.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title(" Dashboard d'analyse des ventes - BigData Supermarché")
st.caption("Visualisation interactive des performances commerciales par ville et par catégorie")

# -----------------------------------------------------------------------------
# Chargement des fichiers agrégés
# -----------------------------------------------------------------------------
try:
    df_ville = load_city_sales_data(CITY_FILE)
    df_categorie = load_category_sales_data(CATEGORY_FILE)
except FileNotFoundError as exc:
    st.error(f"Erreur de chargement des données agrégées : {exc}")
    st.stop()
except Exception as exc:
    st.error(f"Erreur lors de la lecture des fichiers agrégés : {exc}")
    st.stop()

# -----------------------------------------------------------------------------
# Chargement du dataset global si présent, pour le filtrage utilisateur
# -----------------------------------------------------------------------------
df_global = None
try:
    if SALES_FILE.exists():
        df_global = load_global_sales_data(SALES_FILE)
except Exception as exc:
    st.warning(f"Le dataset global n'a pas pu être chargé : {exc}")
    df_global = None

# -----------------------------------------------------------------------------
# Filtres dans la sidebar (si le dataset global est disponible)
# -----------------------------------------------------------------------------
filtered_df = df_global
if df_global is not None:
    st.sidebar.header("Filtres")

    city_options = sorted(df_global["City"].dropna().astype(str).unique().tolist())
    customer_types = sorted(df_global["Customer type"].dropna().astype(str).unique().tolist())

    selected_cities = st.sidebar.multiselect("Ville", city_options, default=city_options)
    selected_customer_types = st.sidebar.multiselect("Type de client", customer_types, default=customer_types)

    filtered_df = df_global[
        df_global["City"].astype(str).isin(selected_cities)
    ]
    filtered_df = filtered_df[
        filtered_df["Customer type"].astype(str).isin(selected_customer_types)
    ]

# -----------------------------------------------------------------------------
# Préparation des agrégats visibles sur le dashboard
# -----------------------------------------------------------------------------
if filtered_df is not None and not filtered_df.empty:
    df_ville_filtered = (
        filtered_df.groupby("City", as_index=False)["Total"].sum().rename(columns={"Total": "Ventes_Totales"})
    )
    df_categorie_filtered = (
        filtered_df.groupby("Product line", as_index=False)["Total"].sum().rename(columns={"Total": "Ventes_Totales"})
    )
else:
    df_ville_filtered = df_ville.copy()
    df_categorie_filtered = df_categorie.copy()

# -----------------------------------------------------------------------------
# Calcul des KPIs
# -----------------------------------------------------------------------------
total_global = df_ville_filtered["Ventes_Totales"].sum()
if df_ville_filtered.empty:
    best_city = "Aucune donnée"
    best_city_sales = 0
else:
    best_city = df_ville_filtered.sort_values("Ventes_Totales", ascending=False).iloc[0]["City"]
    best_city_sales = float(df_ville_filtered.sort_values("Ventes_Totales", ascending=False).iloc[0]["Ventes_Totales"])

if df_categorie_filtered.empty:
    best_category = "Aucune donnée"
else:
    best_category = df_categorie_filtered.sort_values("Ventes_Totales", ascending=False).iloc[0]["Product line"]

# -----------------------------------------------------------------------------
# Affichage des KPI
# -----------------------------------------------------------------------------
kpi1, kpi2, kpi3 = st.columns(3)

with kpi1:
    st.metric(" Ventes Totales", f"{total_global:,.0f} FCFA")

with kpi2:
    st.metric(" Ville la plus performante", best_city)

with kpi3:
    st.metric(" Catégorie la plus vendue", best_category)

# -----------------------------------------------------------------------------
# Graphiques Plotly
# -----------------------------------------------------------------------------
col_gauche, col_droite = st.columns(2)

with col_gauche:
    st.subheader("Ventes par ville")
    fig_ville = px.bar(
        df_ville_filtered,
        x="City",
        y="Ventes_Totales",
        color="Ventes_Totales",
        color_continuous_scale="Viridis",
        labels={"City": "Ville", "Ventes_Totales": "Ventes totales"},
        title="Ventes totales par ville"
    )
    fig_ville.update_layout(template="plotly_white", height=420)
    fig_ville.update_traces(marker_line_color="#1f3b4d", marker_line_width=1)
    st.plotly_chart(fig_ville, use_container_width=True)

with col_droite:
    st.subheader("Ventes par catégorie")
    fig_categorie = px.bar(
        df_categorie_filtered,
        x="Ventes_Totales",
        y="Product line",
        color="Ventes_Totales",
        color_continuous_scale="Cividis",
        orientation="h",
        labels={"Product line": "Catégorie", "Ventes_Totales": "Ventes totales"},
        title="Ventes totales par catégorie"
    )
    fig_categorie.update_layout(template="plotly_white", height=420)
    fig_categorie.update_traces(marker_line_color="#34495e", marker_line_width=1)
    st.plotly_chart(fig_categorie, use_container_width=True)

# -----------------------------------------------------------------------------
# Tableau des résultats détaillés
# -----------------------------------------------------------------------------
if df_global is not None:
    st.subheader("Données détaillées filtrées")
    st.dataframe(filtered_df, use_container_width=True)

# -----------------------------------------------------------------------------
# Footer ou gestion des erreurs de visualisation
# -----------------------------------------------------------------------------
if df_ville.empty or df_categorie.empty:
    st.warning("Une des données agrégées est vide. Vérifiez le fichier CSV généré par analyse.py.")
