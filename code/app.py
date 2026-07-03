import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

DOSSIER_DONNEES = "/mnt/92A816A5A81687BD/D_Objet Connecté et Cyb_Sec/BIG_DATA/trav_bigData/donnees"

st.set_page_config(page_title="Dashboard Supermarché", layout="wide")
st.title("📊 Tableau de Bord Big Data - Ventes du Supermarché")

# Chargement des fichiers calculés par Spark
df_ville = pd.read_csv(os.path.join(DOSSIER_DONNEES, "ventes_par_ville.csv"))
df_cat = pd.read_csv(os.path.join(DOSSIER_DONNEES, "ventes_par_categorie.csv"))

# Séparation de la page en deux colonnes visuelles
col1, col2 = st.columns(2)

with col1:
    st.subheader("🏢 Chiffre d'affaires par Ville")
    fig1, ax1 = plt.subplots()
    ax1.bar(df_ville['City'], df_ville['Ventes_Totales'], color='teal')
    plt.xticks(rotation=15)
    st.pyplot(fig1)

with col2:
    st.subheader("🛍️ Chiffre d'affaires par Catégorie de Produit")
    fig2, ax2 = plt.subplots()
    ax2.barh(df_cat['Product line'], df_cat['Ventes_Totales'], color='coral')
    st.pyplot(fig2)
