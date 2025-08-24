import pandas as pd
import calendar

# Charger les données
df = pd.read_csv('data/data_courante.csv', sep=';')

# Convertir la colonne de date
df['Date Jour'] = pd.to_datetime(df['Date Jour'], format='%d/%m/%Y %H:%M', errors='coerce')

# Extraire le mois et l'année
df['Mois'] = df['Date Jour'].dt.month
df['Année'] = df['Date Jour'].dt.year

# Afficher les mois présents
print("\n===== ANALYSE DES MOIS PRÉSENTS DANS LES DONNÉES =====\n")
mois_uniques = sorted(df['Mois'].dropna().unique())
print(f"Mois présents dans les données: {mois_uniques}")

# Afficher les noms des mois en français
noms_mois = {
    1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril", 5: "Mai", 6: "Juin",
    7: "Juillet", 8: "Août", 9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
}

print("\nMois présents par nom:")
for m in mois_uniques:
    print(f"- {noms_mois[m]}")

# Afficher le nombre de lignes par mois
print("\nNombre d'enregistrements par mois:")
mois_counts = df.groupby('Mois').size().sort_index()
for m in mois_counts.index:
    if not pd.isna(m):
        print(f"{noms_mois[m]}: {mois_counts[m]} enregistrements")

# Vérifier s'il y a des années différentes
print("\nAnnées présentes dans les données:")
annees_uniques = sorted(df['Année'].dropna().unique())
for annee in annees_uniques:
    count = df[df['Année'] == annee].shape[0]
    print(f"- {int(annee)}: {count} enregistrements")

# Vérifier s'il y a des valeurs manquantes dans les dates
valeurs_manquantes = df['Date Jour'].isna().sum()
print(f"\nNombre d'enregistrements avec date manquante: {valeurs_manquantes}")

# Afficher les plages de dates
if not df['Date Jour'].isna().all():
    date_min = df['Date Jour'].min()
    date_max = df['Date Jour'].max()
    print(f"\nPériode couverte: du {date_min.strftime('%d/%m/%Y')} au {date_max.strftime('%d/%m/%Y')}")

print("\n========================================================") 