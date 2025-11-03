import dash
from dash import dcc, html, Input, Output, callback, State
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime, timedelta
from utils import get_df_from_store, prepare_df, create_themed_figure
from theme import COLORS, apply_theme_to_figure


# Define the layout for the KPI page
def get_kpi_layout(df):
    total_activations = df['Nbr Activation'].sum()
    total_offers = df['Type Offre'].nunique() if 'Type Offre' in df.columns else 0
    total_regions = df['Région'].nunique() if 'Région' in df.columns else 0
    total_pos = df['Point de Vente'].nunique() if 'Point de Vente' in df.columns else 0
    min_date = df['Date Jour'].min()
    max_date = df['Date Jour'].max()
    offer_types = [t for t in df['Type Offre'].unique() if pd.notna(t)] if 'Type Offre' in df.columns else []
    regions = [r for r in df['Région'].unique() if pd.notna(r)] if 'Région' in df.columns else []
    
    # Create a Month Name lookup for better display
    month_names = {1: 'Janvier', 2: 'Février', 3: 'Mars', 4: 'Avril', 5: 'Mai', 6: 'Juin', 
                   7: 'Juillet', 8: 'Août', 9: 'Septembre', 10: 'Octobre', 11: 'Novembre', 12: 'Décembre'}
    
    # Add Zone de Region filter options
    zone_region_options = [
        {'label': 'Grand Tunis', 'value': 'Grand Tunis'},
        {'label': 'Nord', 'value': 'Nord'},
        {'label': 'Sud', 'value': 'Sud'},
        {'label': 'Centre', 'value': 'Centre'},
    ]
    zone_region_map = {
        'Grand Tunis': ['Tunis', 'Ben Arous', 'Ariana', 'Mannouba'],
        'Nord': ['Benzart', 'Jendouba', 'Beja', 'Zaghouane', 'Nabeul', 'Seliana', 'Kef'],
        'Sud': ['Sfax', 'Mednine', 'Gabes', 'Gbelli', 'Touzer', 'Gafsa', 'Tataouine'],
        'Centre': ['Monastir', 'Sousse', 'Mahdia', 'Kasserine', 'Kairouan', 'Sidi Bouzid'],
    }
    
    # Prepare data for Street vs Franchise comparison
    # Identify points of sale with "Street" in their name
    df['Is_Street_POS'] = df['Point de Vente'].astype(str).str.contains('Street|street', case=False, na=False)
    # Identify points of sale with "Franchise" type
    df['Is_Franchise'] = df['Type Point de Vente'] == 'Franchise'

    # Create comparison data
    street_vs_franchise_data = []

    # Street POS data
    street_pos_activations = df[df['Is_Street_POS']]['Nbr Activation'].sum()
    street_pos_count = df[df['Is_Street_POS']]['Point de Vente'].nunique()
    street_vs_franchise_data.append({
        'Category': 'Points de Vente "Street"',
        'Activations': street_pos_activations,
        'Count': street_pos_count
    })

    # Franchise POS data
    franchise_pos_activations = df[df['Is_Franchise']]['Nbr Activation'].sum()
    franchise_pos_count = df[df['Is_Franchise']]['Point de Vente'].nunique()
    street_vs_franchise_data.append({
        'Category': 'Points de Vente "Franchise"',
        'Activations': franchise_pos_activations,
        'Count': franchise_pos_count
    })

    # Create DataFrame for the comparison
    street_vs_franchise_df = pd.DataFrame(street_vs_franchise_data)

    # Calculate activations by offer type
    activations_by_type = df.groupby('Type Offre')['Nbr Activation'].sum().reset_index() if 'Type Offre' in df.columns else pd.DataFrame()
    # Add MAF row (sum of Mobile Hybride and Mobile Postpayé)
    if not activations_by_type.empty:
        mask_maf = activations_by_type['Type Offre'].str.lower().str.contains('hybride') | activations_by_type['Type Offre'].str.lower().str.contains('postpay')
        maf_value = activations_by_type.loc[mask_maf, 'Nbr Activation'].sum()
        if maf_value > 0:
            activations_by_type = activations_by_type[~mask_maf]
            activations_by_type = pd.concat([activations_by_type, pd.DataFrame({'Type Offre': ['MAF'], 'Nbr Activation': [maf_value]})], ignore_index=True)
    activations_by_type = activations_by_type.sort_values('Nbr Activation', ascending=False)
    # Calculate activations by region
    activations_by_region = df.groupby('Région')['Nbr Activation'].sum().reset_index() if 'Région' in df.columns else pd.DataFrame()
    activations_by_region = activations_by_region.sort_values('Nbr Activation', ascending=False)
    # Calculate activations over time
    if 'Année' in df.columns and 'Mois' in df.columns:
        activations_over_time = df.groupby(['Année', 'Mois'])['Nbr Activation'].sum().reset_index()
        # Only proceed if activations_over_time is not empty and has valid numeric Année and Mois
        if not activations_over_time.empty and activations_over_time['Année'].apply(lambda x: str(x).isdigit()).all() and activations_over_time['Mois'].apply(lambda x: str(x).isdigit()).all():
            activations_over_time['Année'] = activations_over_time['Année'].astype(int)
            activations_over_time['Mois'] = activations_over_time['Mois'].astype(int)
            activations_over_time['Date'] = pd.to_datetime(activations_over_time.apply(
                lambda x: f"{int(x['Année'])}-{int(x['Mois']):02d}-01", axis=1
            ))
            activations_over_time = activations_over_time.sort_values('Date')
        else:
            activations_over_time = pd.DataFrame()
    else:
        activations_over_time = pd.DataFrame()
    # Distributeur analysis
    top_distributors = df.groupby('Distributeur')['Nbr Activation'].sum().reset_index() if 'Distributeur' in df.columns else pd.DataFrame()
    top_distributors = top_distributors.sort_values('Nbr Activation', ascending=False).head(10)
    # Type Point de Vente analysis
    pdv_type_analysis = df.groupby('Type Point de Vente')['Nbr Activation'].sum().reset_index() if 'Type Point de Vente' in df.columns else pd.DataFrame()
    pdv_type_analysis = pdv_type_analysis.sort_values('Nbr Activation', ascending=False)
    # Top Points de Vente
    top_pdv = df.groupby('Point de Vente')['Nbr Activation'].sum().reset_index() if 'Point de Vente' in df.columns else pd.DataFrame()
    top_pdv = top_pdv.sort_values('Nbr Activation', ascending=False).head(10)

    # --- CHART DEFINITIONS (must be before layout) ---
    # Offer type chart
    offer_type_fig = go.Figure()
    if 'Type Offre' in df.columns and 'Nbr Activation' in df.columns:
        offer_type_data = df.groupby('Type Offre')['Nbr Activation'].sum().reset_index()
        offer_type_fig = create_themed_figure(
            px.bar,
            offer_type_data.head(10),
            x='Type Offre',
            y='Nbr Activation',
            title="Top 10 des types d'offre par nombre d'activations",
            color='Nbr Activation',
            color_continuous_scale='reds',
            labels={'Nbr Activation': 'Nombre d\'Activations', 'Type Offre': "Type d'Offre"}
        )
        offer_type_fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), coloraxis_showscale=False)

    # Region pie chart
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

    # Canal/region grouped bar chart
    canal_region_fig = go.Figure()
    if 'Type Canal' in df.columns and 'Région' in df.columns and 'Nbr Activation' in df.columns:
        centre_regions = ['Monastir', 'Sousse', 'Mahdia', 'Kasserine', 'Kairouan', 'Sidi Bouzid']
        canal_region_df = df[df['Région'].isin(centre_regions)]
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
        else:
            canal_region_fig.add_annotation(
                text="Données insuffisantes pour afficher la répartition par canal et région",
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=14, color=COLORS['text'])
            )
            canal_region_fig.update_layout(
                title="Répartition des Activations par Type de Canal et Région",
                margin=dict(l=20, r=20, t=40, b=20)
            )
            canal_region_fig = apply_theme_to_figure(canal_region_fig)

    # --- ZONE REGION BAR CHART (ONLY 4 ZONES, EXCLUDE 'Inconnu') ---
    # Define the mapping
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
        return None  # Exclude from plot if not found
    df['Zone Région'] = df['Région'].apply(get_zone_region) if 'Région' in df.columns else None
    # Group by zone region, exclude None
    zone_region_bar_fig = go.Figure()
    if 'Zone Région' in df.columns and 'Nbr Activation' in df.columns:
        zone_region_data = df[df['Zone Région'].notna() & df['Zone Région'].isin(list(zone_region_map.keys()))]
        zone_region_data = zone_region_data.groupby('Zone Région')['Nbr Activation'].sum().reset_index()
        # Ensure the order is Grand Tunis, Nord, Sud, Centre
        zone_order = ['Grand Tunis', 'Nord', 'Sud', 'Centre']
        zone_region_data['Zone Région'] = pd.Categorical(zone_region_data['Zone Région'], categories=zone_order, ordered=True)
        zone_region_data = zone_region_data.sort_values('Zone Région')
        zone_region_bar_fig = create_themed_figure(
            px.bar,
            zone_region_data,
            x='Zone Région',
            y='Nbr Activation',
            title="Activations par Zone Région (4 zones)",
            labels={'Nbr Activation': 'Nombre d\'Activations', 'Zone Région': 'Zone Région'}
        )
        zone_region_bar_fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
    else:
        zone_region_bar_fig.add_annotation(
            text="Données insuffisantes pour afficher la répartition par zone région",
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=14, color=COLORS['text'])
        )
        zone_region_bar_fig.update_layout(
            title="Activations par Zone Région (4 zones)",
            margin=dict(l=20, r=20, t=40, b=20)
        )
        zone_region_bar_fig = apply_theme_to_figure(zone_region_bar_fig)

    # Return the layout, replacing all static variables with these
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H3("Tableau de Bord - KPIs", className="mb-4 mt-4")
            ])
        ]),
        
        # KPI Cards Row
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    html.Div([
                        html.I(className="fas fa-mobile-alt stat-icon"),
                        html.H4(f"{total_activations:,.0f}", className="stat-value"),
                        html.P("Activations Totales", className="stat-label")
                    ], className="text-center")
                ], className="stat-card")
            ], md=3),
            dbc.Col([
                dbc.Card([
                    html.Div([
                        html.I(className="fas fa-tags stat-icon"),
                        html.H4(f"{total_offers:,.0f}", className="stat-value"),
                        html.P("Offres Distinctes", className="stat-label")
                    ], className="text-center")
                ], className="stat-card")
            ], md=3),
            dbc.Col([
                dbc.Card([
                    html.Div([
                        html.I(className="fas fa-map-marker-alt stat-icon"),
                        html.H4(f"{total_regions:,.0f}", className="stat-value"),
                        html.P("Régions Couvertes", className="stat-label")
                    ], className="text-center")
                ], className="stat-card")
            ], md=3),
            dbc.Col([
                dbc.Card([
                    html.Div([
                        html.I(className="fas fa-money-bill-wave stat-icon"),
                        html.H4(f"{total_pos:,.0f}", className="stat-value"),
                        html.P("Points de Vente", className="stat-label")
                    ], className="text-center")
                ], className="stat-card")
            ], md=3),
        ], className="mb-4"),
        
        # Filter Section
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Filtres", className="bg-light"),
                    dbc.CardBody([
                        dbc.Row([
                            dbc.Col([
                                html.Label("Période"),
                                html.Div([
                                    dcc.DatePickerRange(
                                        id='date-picker-range',
                                        min_date_allowed=min_date,
                                        max_date_allowed=max_date,
                                        start_date=min_date,
                                        end_date=max_date,
                                        className="w-100",
                                        style={'zIndex': 9999},
                                        clearable=True,
                                        updatemode='bothdates',
                                        display_format='DD/MM/YYYY',
                                        with_portal=True
                                    ),
                                ], className="date-picker-container mb-3"),
                            ], md=4),
                            dbc.Col([
                                html.Label("Type d'Offre"),
                                dcc.Dropdown(
                                    id='offer-type-dropdown',
                                    options=[{'label': t if t != 'MAF' else "MAF (Mobile hybride et mobile Postpaye combinés)", 'value': t} for t in offer_types],
                                    multi=True,
                                    placeholder="Sélectionner un type d'offre",
                                    className="mb-3"
                                ),
                            ], md=4),
                            dbc.Col([
                                html.Label("Région"),
                                dcc.Dropdown(
                                    id='region-dropdown',
                                    options=[{'label': r, 'value': r} for r in regions],
                                    multi=True,
                                    placeholder="Sélectionner une région",
                                    className="mb-3"
                                ),
                            ], md=4),
                            dbc.Col([
                                html.Label("Zone de Region"),
                                dcc.Dropdown(
                                    id='zone-region-dropdown-kpi',
                                    options=zone_region_options,
                                    multi=True,
                                    placeholder="Sélectionner une zone de région",
                                    className="mb-3"
                                ),
                            ], md=4),
                        ], className="mb-3"),
                        dbc.Row([
                            dbc.Col([
                                html.Label("Classe Canal"),
                                dcc.Dropdown(
                                    id='channel-class-dropdown',
                                    options=[{'label': cc, 'value': cc} for cc in df['Classe Canal'].dropna().unique()],
                                    multi=True,
                                    placeholder="Sélectionner une classe de canal",
                                    className="mb-3"
                                ),
                            ], md=12),
                        ], className="mb-3"),
                        dbc.Row([
                            dbc.Col([
                                dbc.Button("Appliquer", color="primary", id="apply-filters-btn", className="me-2"),
                                dbc.Button("Réinitialiser", color="secondary", id="reset-filters-btn"),
                            ], className="d-flex justify-content-end mt-2")
                        ]),
                    ], className="filter-card-body"),
                ], className="mb-4 filter-section"),
            ]),
        ]),
        
        # Main KPI Charts Row (callback-driven, no static figure)
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations par Type d'Offre", className="bg-light"),
                    dbc.CardBody([
                        html.Div(
                            dcc.Graph(
                                id='activations-by-offer-type',
                                style={'height': '400px'}
                            ),
                            style={'overflowX': 'auto', 'overflowY': 'auto'}
                        )
                    ])
                ], className="h-100 chart-container"),
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations par Région", className="bg-light"),
                    dbc.CardBody([
                        html.Div(
                            dcc.Graph(
                                id='activations-by-region',
                                style={'height': '400px'}
                            ),
                            style={'overflowX': 'auto', 'overflowY': 'auto'}
                        )
                    ])
                ], className="h-100 chart-container"),
            ], md=6),
        ], className="mb-4"),
# Canal Region Bar
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Canal par Région", className="bg-light"),
                    dbc.CardBody([
                        html.Div(
                            dcc.Graph(
                                id='canal-region-bar',
                                figure=canal_region_fig,
                                style={'height': '400px'}
                            ),
                            style={'overflowX': 'auto', 'overflowY': 'auto'}
                        )
                    ])
                ], className="h-100 chart-container"),
            ], md=12),
        ], className="mb-4"),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div(
                            dcc.Graph(
                                id='zone-region-bar',
                                figure=zone_region_bar_fig,
                                style={'height': '400px'}
                            ),
                            style={'overflowX': 'auto', 'overflowY': 'auto'}
                        )
                    ])
                ], className="h-100 chart-container"),
            ], md=12),
        ], className="mb-4"),


        
        # Performance Gauge
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Performance Globale", className="bg-light"),
                    dbc.CardBody([
                                                html.Div(

                        dcc.Graph(
                            id='activations-gauge',
                            figure=go.Figure(go.Indicator(
                                mode="gauge+number",
                                value=total_activations,
                                title={'text': "Total des Activations"},
                                gauge={
                                    'axis': {'range': [None, total_activations * 1.5]},
                                    'bar': {'color': "#00B8A9"},
                                    'steps': [
                                        {'range': [0, total_activations * 0.6], 'color': "#E6F7F6"},
                                        {'range': [total_activations * 0.6, total_activations * 0.8], 'color': "#CCF0ED"},
                                        {'range': [total_activations * 0.8, total_activations * 1.0], 'color': "#99E0DA"},
                                    ],
                                    'threshold': {
                                        'line': {'color': "green", 'width': 4},
                                        'thickness': 0.75,
                                        'value': total_activations
                                    }
                                }
                            )).update_layout(
                                template='plotly_white',
                                plot_bgcolor='rgba(0, 0, 0, 0)',
                                paper_bgcolor='rgba(0, 0, 0, 0)',
                                margin=dict(l=20, r=20, t=40, b=20),
                                height=300
                            ),
                            config={'displayModeBar': False}
                        ),
                                                    style={'overflowX': 'auto', 'overflowY': 'auto'}

                                                )
                    ]),
                ], className="h-100 chart-container"),
            ], md=12),
        ], className="mb-4"),
        
        
        # Region Bar Chart
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations par Région (Barres)", className="bg-light"),
                    dbc.CardBody([
                        html.Div(
                            dcc.Graph(
                                id='bar-activations-by-region',
                                style={'height': '400px'}
                            ),
                            style={'overflowX': 'auto', 'overflowY': 'auto'}
                        )
                    ])
                ], className="h-100 chart-container"),
            ], md=12),
        ], className="mb-4"),


        # PDV and Canal Charts
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations par Type de Point de Vente", className="bg-light"),
                    dbc.CardBody([
                        html.Div(
                            dcc.Graph(
                                id='pdv-type-chart',
                                style={'height': '400px'}
                            ),
                            style={'overflowX': 'auto', 'overflowY': 'auto'}
                        )
                    ])
                ], className="h-100 chart-container"),
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Répartition par Classe Canal", className="bg-light"),
                    dbc.CardBody([
                        html.Div(
                            dcc.Graph(
                                id='activations-by-classe-canal',
                                style={'height': '400px'}
                            ),
                            style={'overflowX': 'auto', 'overflowY': 'auto'}
                        )
                    ])
                ], className="h-100 chart-container"),
            ], md=6),
        ], className="mb-4"),

        # Top 10 PDV Chart
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Top 10 Points de Vente", className="bg-light"),
                    dbc.CardBody([
                        html.Div(
                            dcc.Graph(
                                id='top-pdv-chart',
                                style={'height': '400px'}
                            ),
                            style={'overflowX': 'auto', 'overflowY': 'auto'}
                        )
                    ])
                ], className="h-100 chart-container"),
            ], md=12),
        ], className="mb-4"),
      # Street vs Franchise Comparison
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Comparaison: Points de Vente 'Street' vs 'Franchise'", className="bg-light"),
                    dbc.CardBody([
                        html.Div(
                            dcc.Graph(
                                id='street-vs-franchise-comparison',
                                figure=px.bar(
                                    street_vs_franchise_df,
                                    x='Category',
                                    y=['Activations', 'Count'],
                                    barmode='group',
                                ).update_layout(
                                    template='plotly_white',
                                    plot_bgcolor='rgba(0, 0, 0, 0)',
                                    paper_bgcolor='rgba(0, 0, 0, 0)',
                                    margin=dict(l=20, r=20, t=40, b=20)
                                ),
                                style={'height': '400px'}
                            ),
                            style={'overflowX': 'auto', 'overflowY': 'auto'}
                        )
                    ])
                ], className="h-100 chart-container"),
            ], md=12),
        ], className="mb-4"),

        # Top 10 Distributeurs
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Top 10 Distributeurs par Activations", className="bg-light"),
                    dbc.CardBody([
                        html.Div(
                            dcc.Graph(
                                id='top-distributors-chart',
                                style={'height': '400px'}
                            ),
                            style={'overflowX': 'auto', 'overflowY': 'auto'}
                        )
                    ])
                ], className="h-100 chart-container"),
            ], md=12),
        ], className="mb-4"),

        # Footer
        dbc.Row([
            dbc.Col([
                html.Hr(),
                html.P("© 2023 Tunisie Telecom - Dashboard KPIs", className="text-center text-muted")
            ])
        ])
    ], fluid=True)

# Callbacks for filter handling
@callback(
    [Output('activations-by-offer-type', 'figure'),
     Output('activations-by-region', 'figure'),
     Output('activations-gauge', 'figure'),
     Output('bar-activations-by-region', 'figure'),
     Output('activations-by-classe-canal', 'figure'),
     Output('street-vs-franchise-comparison', 'figure'),
     Output('top-distributors-chart', 'figure'),
     Output('pdv-type-chart', 'figure'),
     Output('top-pdv-chart', 'figure')],
    [Input('date-picker-range', 'start_date'),
     Input('date-picker-range', 'end_date'),
     Input('offer-type-dropdown', 'value'),
     Input('region-dropdown', 'value'),
     Input('channel-class-dropdown', 'value'),
     Input('zone-region-dropdown-kpi', 'value'),
     Input('apply-filters-btn', 'n_clicks'),    
     Input('data-store', 'data')],
    prevent_initial_call=True
)
def update_kpi_charts(start_date, end_date, selected_offer_types, selected_regions, selected_channel_classes, selected_zone_regions, _, data):
    # Filter the dataframe based on selections
    df = prepare_df(get_df_from_store(data))
    filtered_df = df.copy()
    
    # Define zone_region_map here to avoid reference error
    zone_region_map = {
        'Grand Tunis': ['Tunis', 'Ben Arous', 'Ariana', 'Mannouba'],
        'Nord': ['Benzart', 'Jendouba', 'Beja', 'Zaghouane', 'Nabeul', 'Seliana', 'Kef'],
        'Sud': ['Sfax', 'Mednine', 'Gabes', 'Gbelli', 'Touzer', 'Gafsa', 'Tataouine'],
        'Centre': ['Monastir', 'Sousse', 'Mahdia', 'Kasserine', 'Kairouan', 'Sidi Bouzid'],
    }
    
    if start_date and end_date:
        filtered_df = filtered_df[(filtered_df['Date Jour'] >= start_date) & (filtered_df['Date Jour'] <= end_date)]
    
    if selected_offer_types and len(selected_offer_types) > 0:
        offer_types_expanded = []
        for t in selected_offer_types:
            if t == 'MAF':
                offer_types_expanded.extend([
                    ot for ot in df['Type Offre'].unique()
                    if isinstance(ot, str) and (
                        'hybride' in ot.lower() or 'postpay' in ot.lower()
                    )
                ])
            else:
                offer_types_expanded.append(t)
        filtered_df = filtered_df[filtered_df['Type Offre'].isin(offer_types_expanded)]
        filtered_df = pd.DataFrame(filtered_df)  # Ensure DataFrame
        # --- Group as MAF for visualization ---
        if 'MAF' in selected_offer_types:
            filtered_df.loc[
                filtered_df['Type Offre'].str.lower().str.contains('hybride') |
                filtered_df['Type Offre'].str.lower().str.contains('postpay'),
                'Type Offre'] = 'MAF'
    if selected_regions and len(selected_regions) > 0:
        filtered_df = filtered_df[filtered_df['Région'].isin(selected_regions)]
        filtered_df = pd.DataFrame(filtered_df)
    if selected_channel_classes and len(selected_channel_classes) > 0:
        filtered_df = filtered_df[filtered_df['Classe Canal'].isin(selected_channel_classes)]
        filtered_df = pd.DataFrame(filtered_df)
    if selected_zone_regions and len(selected_zone_regions) > 0:
        zone_regions = zone_region_map[selected_zone_regions[0]]
        filtered_df = filtered_df[filtered_df['Région'].isin(zone_regions)]
        filtered_df = pd.DataFrame(filtered_df)
    
    # Recalculate KPIs based on filtered data
    filtered_total_activations = filtered_df['Nbr Activation'].sum()

    # --- FIX: Always define offer_type_fig and region_fig for the two main plots ---
    # Activations by offer type (bar chart)
    if 'Type Offre' in filtered_df.columns and 'Nbr Activation' in filtered_df.columns:
        filtered_by_type = filtered_df.groupby('Type Offre')['Nbr Activation'].sum().reset_index()
        # Add MAF row (sum of Mobile Hybride and Mobile Postpayé)
        if not filtered_by_type.empty:
            mask_maf = filtered_by_type['Type Offre'].str.lower().str.contains('hybride') | filtered_by_type['Type Offre'].str.lower().str.contains('postpay')
            maf_value = filtered_by_type.loc[mask_maf, 'Nbr Activation'].sum()
            if maf_value > 0:
                filtered_by_type = filtered_by_type[~mask_maf]
                filtered_by_type = pd.concat([filtered_by_type, pd.DataFrame({'Type Offre': ['MAF'], 'Nbr Activation': [maf_value]})], ignore_index=True)
        filtered_by_type = filtered_by_type.sort_values('Nbr Activation', ascending=False)
        offer_type_fig = create_themed_figure(
            px.bar,
            filtered_by_type.head(10),
            x='Type Offre',
            y='Nbr Activation',
            title="Top 10 des types d'offre par nombre d'activations",
            color='Nbr Activation',
            color_continuous_scale='reds',
            labels={'Nbr Activation': "Nombre d'Activations", 'Type Offre': "Type d'Offre"}
        )
        offer_type_fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), coloraxis_showscale=False)
    else:
        offer_type_fig = go.Figure()

    # Activations by region (pie chart)
    if 'Région' in filtered_df.columns and 'Nbr Activation' in filtered_df.columns:
        filtered_by_region = filtered_df.groupby('Région')['Nbr Activation'].sum().reset_index()
        filtered_by_region = filtered_by_region.sort_values('Nbr Activation', ascending=False).head(10)
        region_fig = create_themed_figure(
            px.pie,
            filtered_by_region,
            values='Nbr Activation',
            names='Région',
            title="Top 10 des régions par nombre d'activations",
            color_discrete_sequence=px.colors.sequential.Reds,
            hole=0.4
        )
        region_fig.update_layout(margin=dict(l=20, r=20, t=40, b=60), legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5))
    else:
        region_fig = go.Figure()

    # Recalculate activations by offer type (for other uses)
    filtered_by_type = filtered_df.groupby('Type Offre')['Nbr Activation'].sum().reset_index()
    filtered_by_type = filtered_by_type.sort_values('Nbr Activation', ascending=False)

    # Recalculate activations by region (only regions with activations > 0)
    filtered_by_region = filtered_df.groupby('Région')['Nbr Activation'].sum().reset_index()
    filtered_by_region = filtered_by_region[filtered_by_region['Nbr Activation'] > 0]
    filtered_by_region = filtered_by_region.sort_values('Nbr Activation', ascending=False)
    top_regions = filtered_by_region.head(10)['Région'].tolist()
    filtered_by_region_top = filtered_by_region[filtered_by_region['Région'].isin(top_regions)]
    
    # Recalculate activations over time
    # First try to use existing Année and Mois columns if they exist and contain valid data
    if 'Année' in filtered_df.columns and 'Mois' in filtered_df.columns:
        # Check if we have enough valid data in these columns
        valid_year = filtered_df['Année'].notna().sum() > len(filtered_df) * 0.5
        valid_month = filtered_df['Mois'].notna().sum() > len(filtered_df) * 0.5
        
        if valid_year and valid_month:
            # Group by existing Année and Mois columns
            filtered_over_time = filtered_df.groupby(['Année', 'Mois'])['Nbr Activation'].sum().reset_index()
        else:
            # Extract from Date Jour if available
            filtered_over_time = filtered_df[filtered_df['Date Jour'].notna()].copy()
            if not filtered_over_time.empty:
                filtered_over_time['Année'] = filtered_over_time['Date Jour'].dt.year
                filtered_over_time['Mois'] = filtered_over_time['Date Jour'].dt.month
                filtered_over_time = filtered_over_time.groupby(['Année', 'Mois'])['Nbr Activation'].sum().reset_index()
            else:
                filtered_over_time = pd.DataFrame()
    else:
        # Extract from Date Jour if available
        filtered_over_time = filtered_df[filtered_df['Date Jour'].notna()].copy()
        if not filtered_over_time.empty:
            filtered_over_time['Année'] = filtered_over_time['Date Jour'].dt.year
            filtered_over_time['Mois'] = filtered_over_time['Date Jour'].dt.month
            filtered_over_time = filtered_over_time.groupby(['Année', 'Mois'])['Nbr Activation'].sum().reset_index()
        else:
            filtered_over_time = pd.DataFrame()
    
    # Create proper date objects for the trend chart
    if not filtered_over_time.empty:
        # Create 'Date' column if missing, using Année and Mois
        if 'Année' in filtered_over_time.columns and 'Mois' in filtered_over_time.columns:
            filtered_over_time['Date'] = pd.to_datetime(filtered_over_time.apply(
                lambda x: f"{int(x['Année'])}-{int(x['Mois']):02d}-01", axis=1
            ))
        # Sort by date to ensure proper line display
        filtered_over_time = filtered_over_time.sort_values('Date')
        # Add month name for better display
        month_names = {
            1: 'Jan', 2: 'Fév', 3: 'Mar', 4: 'Avr', 5: 'Mai', 6: 'Juin', 
            7: 'Juil', 8: 'Août', 9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Déc'
        }
        filtered_over_time['Month_Name'] = filtered_over_time['Mois'].map(month_names)
        filtered_over_time['Period'] = filtered_over_time.apply(
            lambda x: f"{x['Month_Name']} {x['Année']}", axis=1
        )
        # Create the trend figure
        trend_fig = create_themed_figure(
            px.line,
            filtered_over_time, 
            x='Date', 
            y='Nbr Activation',
            title="Tendance des Activations",
            labels={'Nbr Activation': 'Nombre Activations', 'Date': "Période"},
            markers=True  # Add markers to make the line more visible
        )
        
        # Improve the appearance
        trend_fig.update_traces(
            line=dict(width=3),
            marker=dict(size=8)
        )
        
        # Format the x-axis to show month and year
        trend_fig.update_layout(
            margin=dict(l=20, r=20, t=40, b=20),
            xaxis=dict(
                tickformat="%b %Y",
                tickangle=-45,
                tickmode='array',
                tickvals=filtered_over_time['Date'],
                ticktext=filtered_over_time['Period']
            ),
            hovermode='x unified'
        )
        
        # Add data labels
        trend_fig.update_traces(
            texttemplate='%{y:.0f}',
            textposition='top center'
        )
    else:
        # Create an empty figure with a message if no valid data
        trend_fig = go.Figure()
        trend_fig.add_annotation(
            text="Données insuffisantes pour afficher la tendance",
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=14, color=COLORS['text'])
        )
        trend_fig.update_layout(
            title="Tendance des Activations",
            margin=dict(l=20, r=20, t=40, b=20)
        )
        trend_fig = apply_theme_to_figure(trend_fig)
    
    gauge_max = max(filtered_total_activations * 1.2, filtered_total_activations + 100)
    gauge_fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=filtered_total_activations,
        title={'text': "Total des Activations", 'font': {'color': COLORS['text']}},
        number={'font': {'color': COLORS['text']}},
        gauge={
            'axis': {'range': [None, gauge_max], 'tickfont': {'color': COLORS['text']}},
            'bar': {'color': "#00B8A9"},
            'steps': [
                {'range': [0, gauge_max * 0.6], 'color': "#E6F7F6"},
                {'range': [gauge_max * 0.6, gauge_max * 0.8], 'color': "#CCF0ED"},
                {'range': [gauge_max * 0.8, gauge_max], 'color': "#99E0DA"},
            ],
            'threshold': {
                'line': {'color': "green", 'width': 4},
                'thickness': 0.75,
                'value': filtered_total_activations
            }
        }
    ))
    gauge_fig = apply_theme_to_figure(gauge_fig)
    gauge_fig.update_layout(
        margin=dict(l=20, r=20, t=40, b=20),
        height=300
    )
    
    # Bar chart for all 24 regions (show all, even with 0 activations)
    all_regions = sorted([r for r in df['Région'].unique() if pd.notna(r)])
    filtered_by_region_all = filtered_df.groupby('Région')['Nbr Activation'].sum().reindex(all_regions, fill_value=0).reset_index()
    bar_activations_fig = create_themed_figure(
        px.bar,
        filtered_by_region_all,
        x='Région',
        y='Nbr Activation',
        title="Activations par région",
        color='Nbr Activation',
        color_continuous_scale='blues',
        labels={'Nbr Activation': 'Nombre Activations', 'Région': "Région"}
    )
    bar_activations_fig.update_layout(
        margin=dict(l=20, r=20, t=40, b=20),
        xaxis={'tickangle': 45},
        coloraxis_showscale=False
    )
    
    # Activations by Classe Canal
    filtered_by_classe_canal = filtered_df.groupby('Classe Canal')['Nbr Activation'].sum().reset_index()
    filtered_by_classe_canal = filtered_by_classe_canal.sort_values('Nbr Activation', ascending=False)
    
    classe_canal_fig = create_themed_figure(
        px.pie,
        filtered_by_classe_canal,
        values='Nbr Activation',
        names='Classe Canal',
        title="Répartition des activations par classe de canal",
        color_discrete_sequence=['#3498DB', '#2ECC71', '#F39C12', '#9B59B6', '#1ABC9C', '#E74C3C', '#34495E', '#F1C40F', '#16A085', '#D35400'],
        hole=0.4
    )
    classe_canal_fig.update_layout(
        margin=dict(l=20, r=20, t=40, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5)
    )
    
    # Street vs Franchise comparison
    # Identify points of sale with "Street" in their name
    filtered_df['Is_Street_POS'] = filtered_df['Point de Vente'].astype(str).str.contains('Street|street', case=False, na=False)
    # Identify points of sale with "Franchise" type
    filtered_df['Is_Franchise'] = filtered_df['Type Point de Vente'] == 'Franchise'

    # Create comparison data
    street_vs_franchise_data = []

    # Street POS data
    street_pos_activations = filtered_df[filtered_df['Is_Street_POS']]['Nbr Activation'].sum()
    street_pos_count = filtered_df[filtered_df['Is_Street_POS']]['Point de Vente'].nunique()
    street_vs_franchise_data.append({
        'Category': 'Points de Vente "Street"',
        'Activations': street_pos_activations,
        'Count': street_pos_count
    })

    # Franchise POS data
    franchise_pos_activations = filtered_df[filtered_df['Is_Franchise']]['Nbr Activation'].sum()
    franchise_pos_count = filtered_df[filtered_df['Is_Franchise']]['Point de Vente'].nunique()
    street_vs_franchise_data.append({
        'Category': 'Points de Vente "Franchise"',
        'Activations': franchise_pos_activations,
        'Count': franchise_pos_count
    })

    # Create DataFrame for the comparison
    street_vs_franchise_df = pd.DataFrame(street_vs_franchise_data)
    
    street_franchise_fig = create_themed_figure(
        px.bar,
        street_vs_franchise_df,
        x='Category',
        y=['Activations', 'Count'],
        title="Comparaison Street vs Franchise",
        barmode='group',
        labels={'value': 'Valeur', 'variable': 'Métrique', 'Category': 'Catégorie'}
    )
    street_franchise_fig.update_layout(
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    # Prepare data for Distributeur analysis
    top_distributors = filtered_df.groupby('Distributeur')['Nbr Activation'].sum().reset_index()
    top_distributors = top_distributors.sort_values('Nbr Activation', ascending=False).head(10)
    
    top_distributors_fig = create_themed_figure(
        px.bar,
        top_distributors,
        x='Distributeur',
        y='Nbr Activation',
        title="Top 10 Distributeurs",
        color='Nbr Activation',
        color_continuous_scale='purples',
        labels={'Nbr Activation': "Nombre d'Activations", 'Distributeur': "Distributeur"}
    )
    top_distributors_fig.update_layout(
        margin=dict(l=20, r=20, t=40, b=20),
        xaxis={'tickangle': 45},
        coloraxis_showscale=False
    )
    
    # Prepare data for Type Point de Vente analysis
    pdv_type_analysis = filtered_df.groupby('Type Point de Vente')['Nbr Activation'].sum().reset_index()
    pdv_type_analysis = pdv_type_analysis.sort_values('Nbr Activation', ascending=False)
    
    pdv_type_fig = create_themed_figure(
        px.pie,
        pdv_type_analysis,
        values='Nbr Activation',
        names='Type Point de Vente',
        title="Répartition par Type de Point de Vente",
        color_discrete_sequence=['#FF6B6B', '#4ECDC4', '#FFD166', '#06D6A0', '#118AB2', '#EF476F', '#83D0C9', '#FFC857', '#A5C882', '#C38D9E'],
        hole=0.4
    )
    pdv_type_fig.update_layout(
        margin=dict(l=20, r=20, t=40, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5)
    )
    
    # Prepare data for Point de Vente analysis (top 10)
    top_pdv = filtered_df.groupby('Point de Vente')['Nbr Activation'].sum().reset_index()
    top_pdv = top_pdv.sort_values('Nbr Activation', ascending=False).head(10)
    
    top_pdv_fig = create_themed_figure(
        px.bar,
        top_pdv,
        x='Nbr Activation',
        y='Point de Vente',
        title="Top 10 Points de Vente par Nombre d'Activations",
        orientation='h',
        color='Nbr Activation',
        color_continuous_scale='greens',
        labels={'Nbr Activation': "Nombre d'Activations", 'Point de Vente': "Point de Vente"}
    )
    top_pdv_fig.update_layout(
        margin=dict(l=20, r=20, t=40, b=20),
        yaxis_title="",
        coloraxis_showscale=False
    )
    
    # At the end of update_kpi_charts, before the return statement, ensure all figures are defined
    # If any are missing, define them as empty go.Figure()
    if 'offer_type_fig' not in locals():
        offer_type_fig = go.Figure()
    if 'region_fig' not in locals():
        region_fig = go.Figure()
    if 'gauge_fig' not in locals():
        gauge_fig = go.Figure()
    if 'bar_activations_fig' not in locals():
        bar_activations_fig = go.Figure()
    if 'classe_canal_fig' not in locals():
        classe_canal_fig = go.Figure()
    if 'street_franchise_fig' not in locals():
        street_franchise_fig = go.Figure()
    if 'top_distributors_fig' not in locals():
        top_distributors_fig = go.Figure()
    if 'pdv_type_fig' not in locals():
        pdv_type_fig = go.Figure()
    if 'top_pdv_fig' not in locals():
        top_pdv_fig = go.Figure()

    return [offer_type_fig, region_fig, gauge_fig, bar_activations_fig, 
            classe_canal_fig, street_franchise_fig, 
            top_distributors_fig, pdv_type_fig, top_pdv_fig]

@callback(
    [Output('date-picker-range', 'start_date'),
     Output('date-picker-range', 'end_date'),
     Output('offer-type-dropdown', 'value'),
     Output('region-dropdown', 'value'),
     Output('channel-class-dropdown', 'value'),
     Output('zone-region-dropdown-kpi', 'value')],
    [Input('reset-filters-btn', 'n_clicks'),
     Input('data-store', 'data')],
    prevent_initial_call=True
)
def reset_filters(_, data):
    df = prepare_df(get_df_from_store(data))
    return df['Date Jour'].min(), df['Date Jour'].max(), None, None, None, None

# Example of using create_themed_figure to create a new chart
def create_offer_type_chart(df):
    """Create a chart showing activations by offer type with improved text readability"""
    # Use create_themed_figure to create and theme the chart in one step
    return create_themed_figure(
        px.bar,
        df.groupby('Type Offre').agg({'Nbr Activation': 'sum'}).reset_index().sort_values('Nbr Activation', ascending=False).head(10),
        x='Type Offre',
        y='Nbr Activation',
        title="Top 10 Types d'Offres par Activations",
        labels={'Type Offre': "Type d'Offre", 'Nbr Activation': "Nombre d'Activations"},
        color='Nbr Activation',
        color_continuous_scale=[[0, "#102542"], [0.5, "#1C2A3A"], [1, "#F87060"]],
        text='Nbr Activation'
    ).update_traces(
        texttemplate='%{text:,.0f}',
        textposition='outside',
        textfont=dict(color='white')
    )