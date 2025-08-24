import dash
from dash import dcc, html, Input, Output, State, callback
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import os
import numpy as np
import re
from utils import get_df_from_store
from theme import COLORS

# --- UI LAYOUT ---
def get_reports_layout(df):
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H3("Rapport d'Analyse Business - Dashboard Consolidé", className="mb-4 mt-4")
            ])
        ]),
        # --- KPI & Plots Section ---
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations par Type d'Offre", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='report-activations-by-offer-type')
                    ]),
                ], className="mb-4"),
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations par Région", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='report-activations-by-region')
                    ]),
                ], className="mb-4"),
            ], md=6),
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations par Zone Région", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='report-activations-by-zone-region')
                    ]),
                ], className="mb-4"),
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Répartition par Canal et Région", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='report-canal-region-bar')
                    ]),
                ], className="mb-4"),
            ], md=6),
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Top Distributeurs", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='report-top-distributors')
                    ]),
                ], className="mb-4"),
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Top Points de Vente", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='report-top-pdv')
                    ]),
                ], className="mb-4"),
            ], md=6),
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Répartition par Classe Canal", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='report-activations-by-classe-canal')
                    ]),
                ], className="mb-4"),
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Répartition par Type de Point de Vente", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='report-pdv-type')
                    ]),
                ], className="mb-4"),
            ], md=6),
        ]),
        # --- Monthly Analysis Plots ---
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Tendance Mensuelle des Activations", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='report-monthly-trend')
                    ]),
                ], className="mb-4"),
            ], md=12),
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations Mensuelles par Type d'Offre", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='report-monthly-by-type')
                    ]),
                ], className="mb-4"),
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations Mensuelles par Canal", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='report-monthly-by-channel')
                    ]),
                ], className="mb-4"),
            ], md=6),
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations Mensuelles par Région", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='report-monthly-by-region')
                    ]),
                ], className="mb-4"),
            ], md=12),
        ]),
    ], fluid=True)

# --- CALLBACKS ---



# --- Consolidated Dashboard Callbacks ---
from dash.dependencies import ALL
@callback(
    Output('report-activations-by-offer-type', 'figure'),
    Output('report-activations-by-region', 'figure'),
    Output('report-activations-by-zone-region', 'figure'),
    Output('report-canal-region-bar', 'figure'),
    Output('report-top-distributors', 'figure'),
    Output('report-top-pdv', 'figure'),
    Output('report-activations-by-classe-canal', 'figure'),
    Output('report-pdv-type', 'figure'),
    Output('report-monthly-trend', 'figure'),
    Output('report-monthly-by-type', 'figure'),
    Output('report-monthly-by-channel', 'figure'),
    Output('report-monthly-by-region', 'figure'),
    Input('data-store', 'data'),
    prevent_initial_call=False
)
def update_report_dashboard(data):
    import plotly.express as px
    import plotly.graph_objects as go
    from utils import get_df_from_store, create_themed_figure
    df = get_df_from_store(data)
    if df is None or df.empty:
        empty_fig = go.Figure()
        return (empty_fig,) * 12

    # --- Ensure required columns exist or are derived ---
    # Nbr Activation: if missing, set to 1 per row
    if 'Nbr Activation' not in df.columns:
        df['Nbr Activation'] = 1
    # Date Jour: parse to datetime and derive Mois and Mois_Nom robustly
    mois_noms = ['Janvier', 'Février', 'Mars', 'Avril', 'Mai', 'Juin', 'Juillet', 'Août', 'Septembre', 'Octobre', 'Novembre', 'Décembre']
    if 'Date Jour' in df.columns:
        # Clean up empty/invalid dates
        df['Date Jour'] = pd.to_datetime(df['Date Jour'], errors='coerce', dayfirst=True)
        # Mois: month number
        df['Mois'] = df['Date Jour'].dt.month
        # Mois_Nom: month name in French
        df['Mois_Nom'] = df['Mois'].apply(lambda x: mois_noms[int(x)-1] if pd.notnull(x) and isinstance(x, (int, float, np.integer)) and 1 <= int(x) <= 12 else 'N/A')
    else:
        df['Mois'] = 'N/A'
        df['Mois_Nom'] = 'N/A'
    # If all Mois are NaN, set Mois_Nom to 'N/A'
    if df['Mois'].isnull().all():
        df['Mois_Nom'] = 'N/A'

    # --- Activations by Offer Type ---
    offer_type_fig = go.Figure()
    if 'Type Offre' in df.columns and 'Nbr Activation' in df.columns:
        offer_type_data = df.groupby('Type Offre')['Nbr Activation'].sum().reset_index()
        # Add MAF row (sum of Mobile Hybride and Mobile Postpayé)
        if not offer_type_data.empty:
            mask_maf = offer_type_data['Type Offre'].str.lower().str.contains('hybride') | offer_type_data['Type Offre'].str.lower().str.contains('postpay')
            maf_value = offer_type_data.loc[mask_maf, 'Nbr Activation'].sum()
            if maf_value > 0:
                offer_type_data = offer_type_data[~mask_maf]
                offer_type_data = pd.concat([offer_type_data, pd.DataFrame({'Type Offre': ['MAF'], 'Nbr Activation': [maf_value]})], ignore_index=True)
        offer_type_fig = create_themed_figure(
            px.bar,
            offer_type_data.head(10),
            x='Type Offre',
            y='Nbr Activation',
            title="Top 10 des types d'offre par nombre d'activations",
            color='Nbr Activation',
            color_continuous_scale=[COLORS['danger'], COLORS['warning'], COLORS['primary'], COLORS['secondary'], COLORS['accent']],
            labels={'Nbr Activation': 'Nombre d\'Activations', 'Type Offre': "Type d'Offre"}
        )
        offer_type_fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), coloraxis_showscale=False)

    # --- Activations by Region ---
    region_fig = go.Figure()
    if 'Région' in df.columns and 'Nbr Activation' in df.columns:
        region_data = df.groupby('Région')['Nbr Activation'].sum().reset_index()
        region_data = region_data.sort_values('Nbr Activation', ascending=False).head(10)
        region_fig = create_themed_figure(
            px.pie,
            region_data,
            values='Nbr Activation',
            names='Région',
            title="Top 10 des régions par nombre d'activations",
            color_discrete_sequence=[COLORS['danger'], COLORS['warning'], COLORS['primary'], COLORS['secondary'], COLORS['accent']],
            hole=0.4
        )
        region_fig.update_layout(margin=dict(l=20, r=20, t=40, b=60), legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5))

    # --- Activations by Zone Region ---
    zone_region_map = {
        'Grand Tunis': ['Tunis', 'Ben Arous', 'Ariana', 'Mannouba'],
        'Nord': ['Benzart', 'Jendouba', 'Beja', 'Zaghouane', 'Nabeul', 'Seliana', 'Kef'],
        'Sud': ['Sfax', 'Mednine', 'Gabes', 'Gbelli', 'Touzer', 'Gafsa', 'Tataouine'],
        'Centre': ['Monastir', 'Sousse', 'Mahdia', 'Kasserine', 'Kairouan', 'Sidi Bouzid']
    }
    def normalize_region(region):
        if isinstance(region, str):
            return region.strip().lower()
        return region
    normalized_zone_region_map = {
        zone: [r.strip().lower() for r in region_list]
        for zone, region_list in zone_region_map.items()
    }
    def get_zone_region(region):
        norm_region = normalize_region(region)
        for zone, region_list in normalized_zone_region_map.items():
            if norm_region in region_list:
                return zone
        return None
    df['Zone Région'] = df['Région'].apply(get_zone_region) if 'Région' in df.columns else None
    zone_region_fig = go.Figure()
    if 'Zone Région' in df.columns and 'Nbr Activation' in df.columns:
        zone_region_data = df[df['Zone Région'].notna() & df['Zone Région'].isin(list(zone_region_map.keys()))]
        zone_region_data = zone_region_data.groupby('Zone Région')['Nbr Activation'].sum().reset_index()
        zone_order = ['Grand Tunis', 'Nord', 'Sud', 'Centre']
        zone_region_data['Zone Région'] = pd.Categorical(zone_region_data['Zone Région'], categories=zone_order, ordered=True)
        zone_region_data = zone_region_data.sort_values('Zone Région')
        zone_region_fig = create_themed_figure(
            px.bar,
            zone_region_data,
            x='Zone Région',
            y='Nbr Activation',
            title="Activations par Zone Région (4 zones)",
            labels={'Nbr Activation': 'Nombre d\'Activations', 'Zone Région': 'Zone Région'}
        )
        zone_region_fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))

    # --- Canal/Region Grouped Bar ---
    canal_region_fig = go.Figure()
    if 'Type Canal' in df.columns and 'Région' in df.columns and 'Nbr Activation' in df.columns:
        top_regions = df.groupby('Région')['Nbr Activation'].sum().sort_values(ascending=False).head(5).index.tolist()
        canal_region_df = df[df['Région'].isin(top_regions)]
        if not canal_region_df.empty:
            canal_region_grouped = canal_region_df.groupby(['Région', 'Type Canal'])['Nbr Activation'].sum().reset_index()
            canal_region_fig = create_themed_figure(
                px.bar,
                canal_region_grouped,
                x='Région',
                y='Nbr Activation',
                color='Type Canal',
                barmode='group',
                title="Répartition des Activations par Type de Canal et Région",
                labels={'Nbr Activation': 'Nombre d\'Activations', 'Région': 'Région', 'Type Canal': 'Type de Canal'}
            )
            canal_region_fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))

    # --- Top Distributeurs ---
    top_distributors_fig = go.Figure()
    if 'Distributeur' in df.columns and 'Nbr Activation' in df.columns:
        top_distributors = df.groupby('Distributeur')['Nbr Activation'].sum().reset_index()
        top_distributors = top_distributors.sort_values('Nbr Activation', ascending=False).head(10)
        top_distributors_fig = create_themed_figure(
            px.bar,
            top_distributors,
            x='Distributeur',
            y='Nbr Activation',
            title="Top 10 Distributeurs par Activations",
            color='Nbr Activation',
            color_continuous_scale='reds',
            labels={'Nbr Activation': 'Nombre d\'Activations', 'Distributeur': 'Distributeur'}
        )
        top_distributors_fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), coloraxis_showscale=False)

    # --- Top Points de Vente ---
    top_pdv_fig = go.Figure()
    if 'Point de Vente' in df.columns and 'Nbr Activation' in df.columns:
        top_pdv = df.groupby('Point de Vente')['Nbr Activation'].sum().reset_index()
        top_pdv = top_pdv.sort_values('Nbr Activation', ascending=False).head(10)
        top_pdv_fig = create_themed_figure(
            px.bar,
            top_pdv,
            x='Point de Vente',
            y='Nbr Activation',
            title="Top 10 Points de Vente par Activations",
            color='Nbr Activation',
            color_continuous_scale='reds',
            labels={'Nbr Activation': 'Nombre d\'Activations', 'Point de Vente': 'Point de Vente'}
        )
        top_pdv_fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), coloraxis_showscale=False)

    # --- Activations by Classe Canal ---
    classe_canal_fig = go.Figure()
    if 'Classe Canal' in df.columns and 'Nbr Activation' in df.columns:
        classe_canal_data = df.groupby('Classe Canal')['Nbr Activation'].sum().reset_index()
        classe_canal_data = classe_canal_data.sort_values('Nbr Activation', ascending=False)
        classe_canal_fig = create_themed_figure(
            px.bar,
            classe_canal_data,
            x='Classe Canal',
            y='Nbr Activation',
            title="Répartition par Classe Canal",
            color='Nbr Activation',
            color_continuous_scale='reds',
            labels={'Nbr Activation': 'Nombre d\'Activations', 'Classe Canal': 'Classe Canal'}
        )
        classe_canal_fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), coloraxis_showscale=False)

    # --- Type de Point de Vente ---
    pdv_type_fig = go.Figure()
    if 'Type Point de Vente' in df.columns and 'Nbr Activation' in df.columns:
        pdv_type_data = df.groupby('Type Point de Vente')['Nbr Activation'].sum().reset_index()
        pdv_type_data = pdv_type_data.sort_values('Nbr Activation', ascending=False)
        pdv_type_fig = create_themed_figure(
            px.bar,
            pdv_type_data,
            x='Type Point de Vente',
            y='Nbr Activation',
            title="Répartition par Type de Point de Vente",
            color='Nbr Activation',
            color_continuous_scale='reds',
            labels={'Nbr Activation': 'Nombre d\'Activations', 'Type Point de Vente': 'Type Point de Vente'}
        )
        pdv_type_fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), coloraxis_showscale=False)

    # --- Monthly Trend (use Mois_Nom for x-axis, as in monthly_analysis) ---
    monthly_trend_fig = go.Figure()
    monthly_by_type_fig = go.Figure()
    monthly_by_channel_fig = go.Figure()
    monthly_by_region_fig = go.Figure()
    # Only plot if Mois, Mois_Nom, Nbr Activation exist and are valid
    if all(col in df.columns for col in ['Mois', 'Mois_Nom', 'Nbr Activation']):
        # Filter out invalid months and month names
        def is_valid_month(x):
            try:
                return pd.notnull(x) and int(x) == x and 1 <= int(x) <= 12
            except:
                return False
        valid_months = df['Mois'].apply(is_valid_month)
        valid_month_names = ~df['Mois_Nom'].isin(['N/A', 'Non spécifié', None, pd.NA, float('nan')])
        monthly_df = df[valid_months & valid_month_names].copy()
        # Tendance Mensuelle des Activations
        if not monthly_df.empty:
            monthly_data = monthly_df.groupby(['Mois', 'Mois_Nom'])['Nbr Activation'].sum().reset_index()
            monthly_data = monthly_data.sort_values('Mois')
            monthly_trend_fig = create_themed_figure(
                px.line,
                monthly_data,
                x='Mois_Nom',
                y='Nbr Activation',
                markers=True,
                line_shape="spline",
                title="Tendance Mensuelle des Activations",
                color_discrete_sequence=['#00B8A9'],
                labels={'Nbr Activation': 'Nombre d\'Activations', 'Mois_Nom': "Mois"}
            )
            monthly_trend_fig.update_layout(
                xaxis_title="Mois",
                yaxis_title="Nombre d'Activations",
                xaxis=dict(categoryorder='array', categoryarray=monthly_data['Mois_Nom'].tolist())
            )
            # Activations Mensuelles par Type d'Offre
            if 'Type Offre' in monthly_df.columns:
                monthly_by_type = monthly_df.groupby(['Mois', 'Mois_Nom', 'Type Offre'])['Nbr Activation'].sum().reset_index()
                monthly_by_type = monthly_by_type.sort_values(['Mois', 'Type Offre'])
                monthly_by_type_fig = create_themed_figure(
                    px.bar,
                    monthly_by_type,
                    x='Mois_Nom',
                    y='Nbr Activation',
                    color='Type Offre',
                    barmode='group',
                    title="Activations Mensuelles par Type d'Offre",
                    labels={'Nbr Activation': 'Nombre d\'Activations', 'Mois_Nom': 'Mois', 'Type Offre': "Type d'Offre"}
                )
                monthly_by_type_fig.update_layout(xaxis=dict(categoryorder='array', categoryarray=monthly_data['Mois_Nom'].tolist()))
            # Activations Mensuelles par Canal
            if 'Type Canal' in monthly_df.columns:
                monthly_by_channel = monthly_df.groupby(['Mois', 'Mois_Nom', 'Type Canal'])['Nbr Activation'].sum().reset_index()
                monthly_by_channel = monthly_by_channel.sort_values(['Mois', 'Type Canal'])
                monthly_by_channel_fig = create_themed_figure(
                    px.bar,
                    monthly_by_channel,
                    x='Mois_Nom',
                    y='Nbr Activation',
                    color='Type Canal',
                    barmode='group',
                    title="Activations Mensuelles par Canal",
                    labels={'Nbr Activation': 'Nombre d\'Activations', 'Mois_Nom': 'Mois', 'Type Canal': 'Type Canal'}
                )
                monthly_by_channel_fig.update_layout(xaxis=dict(categoryorder='array', categoryarray=monthly_data['Mois_Nom'].tolist()))
            # Activations Mensuelles par Région
            if 'Région' in monthly_df.columns:
                monthly_by_region = monthly_df.groupby(['Mois', 'Mois_Nom', 'Région'])['Nbr Activation'].sum().reset_index()
                monthly_by_region = monthly_by_region.sort_values(['Mois', 'Région'])
                monthly_by_region_fig = create_themed_figure(
                    px.bar,
                    monthly_by_region,
                    x='Mois_Nom',
                    y='Nbr Activation',
                    color='Région',
                    barmode='group',
                    title="Activations Mensuelles par Région",
                    labels={'Nbr Activation': 'Nombre d\'Activations', 'Mois_Nom': 'Mois', 'Région': 'Région'}
                )
                monthly_by_region_fig.update_layout(xaxis=dict(categoryorder='array', categoryarray=monthly_data['Mois_Nom'].tolist()))

    return (
        offer_type_fig,
        region_fig,
        zone_region_fig,
        canal_region_fig,
        top_distributors_fig,
        top_pdv_fig,
        classe_canal_fig,
        pdv_type_fig,
        monthly_trend_fig,
        monthly_by_type_fig,
        monthly_by_channel_fig,
        monthly_by_region_fig
    )
