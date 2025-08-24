# Tunisie Telecom Dashboard

Ce projet est un tableau de bord analytique interactif pour Tunisie Telecom, permettant de visualiser et d'analyser les données d'activations des offres.

## Fonctionnalités

- **Tableau de Bord KPIs** : Visualisation des indicateurs clés de performance
- **Analyse Mensuelle** : Évolution et tendances mensuelles des activations
- **Comparaison Annuelle** : Comparaison des performances entre différentes années
<!-- Removed: Suivi des Objectifs : Suivi des objectifs commerciaux et taux de réalisation -->
- **Filtrage Avancé** : Interface de filtrage multi-critères des données
- **Rapports & Exports** : Génération et planification de rapports exportables

## Prérequis

- Python 3.8 ou supérieur
- Pip (gestionnaire de paquets Python)

## Installation

1. Cloner le dépôt (ou télécharger le code source)

```bash
git clone <repository-url>
cd tunisie-telecom-dashboard
```

2. Installer les dépendances

```bash
pip install -r requirements.txt
```

## Structure du Projet

```
tunisie-telecom-dashboard/
│
├── app.py                  # Application principale Dash
├── requirements.txt        # Dépendances du projet
├── README.md               # Documentation
│
├── assets/                 # Ressources statiques
│   ├── styles.css          # Styles CSS personnalisés
│   ├── custom.js           # JavaScript personnalisé
│   └── logo.png            # Logo Tunisie Telecom
│
├── data/                   # Données
│   └── data_courante.csv   # Données d'activations
│
└── pages/                  # Pages du dashboard
    ├── __init__.py
    ├── kpi_page.py         # Page des KPIs
    ├── monthly_analysis.py # Page d'analyse mensuelle
    ├── yearly_comparison.py # Page de comparaison annuelle
    <!-- ├── objectives.py       # Page de suivi des objectifs -->
    ├── filtering.py        # Page de filtrage avancé
    └── reports.py          # Page de rapports et exports
```

## Exécution de l'Application

Pour lancer l'application, exécutez la commande suivante à la racine du projet :

```bash
python app.py
```

L'application sera accessible à l'adresse : http://localhost:8050

## Configuration pour la Production

Pour déployer l'application en production, vous pouvez utiliser Gunicorn :

```bash
gunicorn app:server -b 0.0.0.0:8050
```

## Personnalisation

- Les couleurs et le thème peuvent être modifiés dans le fichier `assets/styles.css`
- Les animations et interactions sont définies dans `assets/custom.js`
- La structure de navigation est définie dans `app.py`

## Auteurs

- [Votre Nom] - Développement initial

## Licence

Ce projet est sous licence [Spécifier la licence] 