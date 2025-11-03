import dash
from dash import dcc, html, Input, Output, callback, State
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime
import calendar
from scipy import stats
from utils import get_df_from_store, prepare_df
from theme import COLORS

# Create a Month Name lookup for better display
month_names = {1: 'Janvier', 2: 'Février', 3: 'Mars', 4: 'Avril', 5: 'Mai', 6: 'Juin', 
               7: 'Juillet', 8: 'Août', 9: 'Septembre', 10: 'Octobre', 11: 'Novembre', 12: 'Décembre'}

# Define the layout for the Monthly Analysis page
def get_monthly_layout(df):
    # Clean and prepare data 
    df['Date Jour'] = pd.to_datetime(df['Date Jour'], format='%d/%m/%Y %H:%M', errors='coerce')
    df['Mois'] = df['Date Jour'].dt.month
    df['Année'] = df['Date Jour'].dt.year.astype('Int64')
    df['Jour'] = df['Date Jour'].dt.day
    df['Semaine'] = df['Date Jour'].dt.isocalendar().week.astype('Int64')
    df['Nbr Activation'] = pd.to_numeric(df['Nbr Activation'], errors='coerce')
    df['Nbr Activation'] = df['Nbr Activation'].fillna(0)

    df['Mois_Nom'] = df['Mois'].map(month_names).fillna('Non spécifié')

    # Filter out null values from dropdowns
    offer_types = [t for t in df['Type Offre'].unique() if pd.notna(t)]
    if 'MAF' not in offer_types:
        offer_types.append('MAF')
    services = [s for s in df['Prestation Offre'].unique() if pd.notna(s)]
    channels = [c for c in df['Type Canal'].unique() if pd.notna(c)]
    B2B_SEGMENTS = ['Enterprise/SME', 'Entreprise/Soho', 'Enterprise/KeyAccounts', 'Enterprise/Government']
    segments = [s for s in df['Segment Client'].unique() if pd.notna(s)]
    if 'B2B' not in segments:
        segments.append('B2B')
    regions = [r for r in df['Région'].unique() if pd.notna(r)]
    years = [y for y in df['Année'].unique() if pd.notna(y)]

    # Calculate monthly aggregations
    monthly_activations = df.groupby(['Année', 'Mois', 'Mois_Nom'])['Nbr Activation'].sum().reset_index()
    monthly_activations = monthly_activations.sort_values(['Année', 'Mois'])

    # Add sequential month number for better trend analysis
    monthly_activations['Month_Seq'] = monthly_activations['Année']*100 + monthly_activations['Mois']
    monthly_activations = monthly_activations.sort_values('Month_Seq')

    # Calculate monthly activations by offer type
    monthly_by_type = df.groupby(['Année', 'Mois', 'Mois_Nom', 'Type Offre'])['Nbr Activation'].sum().reset_index()
    monthly_by_type = monthly_by_type.sort_values(['Année', 'Mois', 'Nbr Activation'], ascending=[True, True, False])

    # Calculate monthly activations by channel
    monthly_by_channel = df.groupby(['Année', 'Mois', 'Mois_Nom', 'Type Canal'])['Nbr Activation'].sum().reset_index()
    monthly_by_channel = monthly_by_channel.sort_values(['Année', 'Mois', 'Nbr Activation'], ascending=[True, True, False])

    # Calculate monthly activations by region
    monthly_by_region = df.groupby(['Année', 'Mois', 'Mois_Nom', 'Région'])['Nbr Activation'].sum().reset_index()
    monthly_by_region = monthly_by_region.sort_values(['Année', 'Mois', 'Nbr Activation'], ascending=[True, True, False])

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

    layout = dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H3("Analyse Mensuelle et KPIs de Performance", className="mb-4 mt-4 text-primary")
            ])
        ]),
        
        # Dashboard Summary
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H5("Résumé du Dashboard", className="card-title"),
                        html.P(
                            "Ce tableau de bord présente les indicateurs de performance mensuels "
                            "et permet une analyse approfondie des activations par type d'offre, canal, et région.", 
                            className="card-text"
                        ),
                    ])
                ], color="light", className="mb-4")
            ])
        ]),
        
        # Filter Section
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H5("Filtres", className="mb-0 d-inline"),
                        dbc.Button(
                            html.I(className="fas fa-sliders-h"),
                            color="link",
                            id="toggle-filters-btn",
                            className="float-right p-0"
                        )
                    ], className="d-flex justify-content-between align-items-center bg-light"),
                    dbc.Collapse(
                        dbc.CardBody([
                            dbc.Row([
                                dbc.Col([
                                    html.Label("Année", className="font-weight-bold"),
                                    dcc.Dropdown(
                                        id='year-dropdown',
                                        options=[{'label': str(y), 'value': y} for y in sorted(years)],
                                        value=max(years) if years else None,
                                        className="mb-3"
                                    ),
                                ], md=4),
                                dbc.Col([
                                    html.Label("Période", className="font-weight-bold"),
                                    dcc.RangeSlider(
                                        id='month-range-slider',
                                        min=1,
                                        max=12,
                                        step=1,
                                        marks={i: month_names[i][:3] for i in range(1, 13)},
                                        value=[1, 12],
                                        className="mb-3"
                                    ),
                                ], md=8),
                            ]),
                            dbc.Row([
                                dbc.Col([
                                    html.Label("Type d'Offre", className="font-weight-bold"),
                                    dcc.Dropdown(
                                        id='offer-type-dropdown-monthly',
                                        options=[{'label': t if t != 'MAF' else "MAF (Mobile hybride et mobile Postpaye combinés)", 'value': t} for t in offer_types],
                                        multi=True,
                                        placeholder="Tous les types d'offre",
                                        className="mb-3"
                                    ),
                                ], md=4),
                                dbc.Col([
                                    html.Label("Canal", className="font-weight-bold"),
                                    dcc.Dropdown(
                                        id='channel-dropdown-monthly',
                                        options=[{'label': c, 'value': c} for c in channels],
                                        multi=True,
                                        placeholder="Tous les canaux",
                                        className="mb-3"
                                    ),
                                ], md=4),
                                dbc.Col([
                                    html.Label("Région", className="font-weight-bold"),
                                    dcc.Dropdown(
                                        id='region-dropdown-monthly',
                                        options=[{'label': r, 'value': r} for r in regions],
                                        multi=True,
                                        placeholder="Toutes les régions",
                                        className="mb-3"
                                    ),
                                ], md=4),
                            ]),
                            dbc.Row([
                                dbc.Col([
                                    html.Label("Zone de Region"),
                                    dcc.Dropdown(
                                        id='zone-region-dropdown-monthly',
                                        options=zone_region_options,  # type: ignore
                                        multi=True,
                                        placeholder="Sélectionner une zone de région",
                                        className="mb-3"
                                    ),
                                ], md=4),
                            ]),
                            dbc.Row([
                                dbc.Col([
                                    html.Label("Classe Canal", className="font-weight-bold"),
                                    dcc.Dropdown(
                                        id='channel-class-dropdown-monthly',
                                        options=[{'label': cc, 'value': cc} for cc in df['Classe Canal'].dropna().unique()],
                                        multi=True,
                                        placeholder="Sélectionner une classe de canal",
                                        className="mb-3"
                                    ),
                                ], md=12),
                            ]),
                            dbc.Row([
                                dbc.Col([
                                    dbc.Button("Appliquer", color="primary", id="apply-filters-monthly-btn", className="me-2"),
                                    dbc.Button("Réinitialiser", color="secondary", id="reset-filters-monthly-btn"),
                                ], className="d-flex justify-content-end")
                            ]),
                        ]),
                        id="filters-collapse", is_open=True
                    ),
                ], className="mb-4 filter-section"),
            ]),
        ]),
        
        # KPI Cards
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.I(className="fas fa-chart-line stat-icon text-primary"),
                            html.H4(id="total-activations", className="stat-value"),
                            html.Div([
                                html.Span(id="activations-change", className="stat-change"),
                                html.Span(" vs mois précédent", className="stat-period")
                            ]),
                            html.P("Activations Totales", className="stat-label")
                        ], className="text-center")
                    ])
                ], className="stat-card h-100")
            ], md=3),
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.I(className="fas fa-globe-africa stat-icon text-success"),
                            html.H4(id="active-regions", className="stat-value"),
                            html.P("Régions Actives", className="stat-label")
                        ], className="text-center")
                    ])
                ], className="stat-card h-100")
            ], md=3),
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.I(className="fas fa-tags stat-icon text-info"),
                            html.H4(id="active-offer-types", className="stat-value"),
                            html.P("Types d'Offre Actifs", className="stat-label")
                        ], className="text-center")
                    ])
                ], className="stat-card h-100")
            ], md=3),
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.I(className="fas fa-percentage stat-icon text-info"),
                            html.H4(id="growth-rate", className="stat-value"),
                            html.Div([
                                html.Span(id="growth-trend", className="stat-change"),
                                html.Span(" tendance", className="stat-period")
                            ]),
                            html.P("Taux de Croissance", className="stat-label")
                        ], className="text-center")
                    ])
                ], className="stat-card h-100")
            ], md=3),
        ], className="mb-4"),
        
        # Tabs for different visualizations
        dbc.Card([
            dbc.CardHeader([
                dbc.Tabs(
                    [
                        dbc.Tab(label="Tendances", tab_id="trends", className="tab-trends", label_style={"font-weight": "bold", "color": "black"}),
                        dbc.Tab(label="Comparaisons", tab_id="comparisons", className="tab-comparisons", label_style={"font-weight": "bold", "color": "black"}),
                        dbc.Tab(label="Distribution", tab_id="distribution", className="tab-distribution", label_style={"font-weight": "bold", "color": "black"}),
                    ],
                    id="visual-tabs",
                    active_tab="trends",
                    className="card-tabs",
                )
            ], className="bg-light"),
            dbc.CardBody([
                # Trends Tab Content
                html.Div([
                    html.H5("Tendances Mensuelles", className="mb-4"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader("Évolution des Activations", className="bg-light"),
                                dbc.CardBody([
                                    html.Div(
                                        dcc.Graph(id="monthly-trend-chart", config={'displayModeBar': False}, style={'height': '400px'}),
                                                                    style={'overflowX': 'auto', 'overflowY': 'auto'}

                                    )
                                ])
                            ], className="mb-4 h-100")
                        ], md=6),
                    ]),
                    dbc.Row([
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader("Taux de Croissance", className="bg-light"),
                                dbc.CardBody([
                                    html.Div(
                                        dcc.Graph(id="growth-rate-chart", config={'displayModeBar': False}, style={'height': '400px'}),
                                        style={'overflowX': 'auto', 'overflowY': 'auto'}
                                    )
                                ])
                            ], className="mb-4 h-100")
                        ], md=12),
                    ]),
                    dbc.Row([
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader("Insights Business", className="bg-light"),
                                dbc.CardBody(id="business-insights")
                            ], className="mb-4")
                        ], md=12),
                    ]),
                ], id="trends-content"),
                
                # Comparisons Tab Content
                html.Div([
                    html.H5("Comparaisons Mensuelles", className="mb-4"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader("Activations par Type d'Offre", className="bg-light"),
                                dbc.CardBody([
                                    html.Div(
                                        dcc.Graph(id="monthly-by-type-chart", config={'displayModeBar': False}, style={'height': '400px'}),
                                        style={'overflowX': 'auto', 'overflowY': 'auto'}
                                    )
                                ])
                            ], className="mb-4 h-100")
                        ], md=6),
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader("Activations par Canal", className="bg-light"),
                                dbc.CardBody([
                                    html.Div(
                                        dcc.Graph(id="monthly-by-channel-chart", config={'displayModeBar': False}, style={'height': '400px'}),
                                        style={'overflowX': 'auto', 'overflowY': 'auto'}
                                    )
                                ])
                            ], className="mb-4 h-100")
                        ], md=6),
                    ]),
                    dbc.Row([
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader("Activations par Région", className="bg-light"),
                                dbc.CardBody([
                                    html.Div(
                                        dcc.Graph(id="monthly-by-region-chart", config={'displayModeBar': False}, style={'height': '400px'}),
                                        style={'overflowX': 'auto', 'overflowY': 'auto'}
                                    )
                                ])
                            ], className="mb-4 h-100")
                        ], md=6),
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader("Performance des Canaux", className="bg-light"),
                                dbc.CardBody([
                                    html.Div(
                                        dcc.Graph(id="channel-performance-chart", config={'displayModeBar': False}, style={'height': '400px'}),
                                        style={'overflowX': 'auto', 'overflowY': 'auto'}
                                    )
                                ])
                            ], className="mb-4 h-100")
                        ], md=6),
                    ]),
                ], id="comparisons-content", style={"display": "none"}),
                
                # Distribution Tab Content
                html.Div([
                    html.H5("Distribution Mensuelle", className="mb-4"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader("Distribution des Activations", className="bg-light"),
                                dbc.CardBody([
                                    html.Div(
                                        dcc.Graph(id="activation-distribution-chart", config={'displayModeBar': False}, style={'height': '400px'}),
                                        style={'overflowX': 'auto', 'overflowY': 'auto'}
                                    )
                                ])
                            ], className="mb-4 h-100")
                        ], md=6),
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader("Parts de Marché", className="bg-light"),
                                dbc.CardBody([
                                    html.Div(
                                        dcc.Graph(id="market-share-chart", config={'displayModeBar': False}, style={'height': '400px'}),
                                        style={'overflowX': 'auto', 'overflowY': 'auto'}
                                    )
                                ])
                            ], className="mb-4 h-100")
                        ], md=6),
                    ]),
                ], id="distribution-content", style={"display": "none"}),
                
            ]),
        ], className="mb-4"),
        
        # Footer
        dbc.Row([
            dbc.Col([
                html.Hr(),
                html.P("© 2023 Tunisie Telecom - Analyse Mensuelle", className="text-center text-muted")
            ])
        ]),
    ], fluid=True)
    return layout

# Callback pour basculer l'affichage des filtres
@callback(
    Output("filters-collapse", "is_open"),
    Input("toggle-filters-btn", "n_clicks"),
    State("filters-collapse", "is_open"),
    prevent_initial_call=True
)
def toggle_filters(n_clicks, is_open):
    if n_clicks:
        return not is_open
    return is_open

@callback(
    [Output("trends-content", "style"),
     Output("comparisons-content", "style"),
     Output("distribution-content", "style")],
    Input("visual-tabs", "active_tab")
)
def switch_tab(active_tab):
    hidden_style = {"display": "none"}
    visible_style = {"display": "block"}
    
    if active_tab == "trends":
        return visible_style, hidden_style, hidden_style
    elif active_tab == "comparisons":
        return hidden_style, visible_style, hidden_style
    elif active_tab == "distribution":
        return hidden_style, hidden_style, visible_style
    
    # Default to trends tab
    return visible_style, hidden_style, hidden_style
@callback(
    [Output('year-dropdown', 'value'),
     Output('month-range-slider', 'value'),
     Output('offer-type-dropdown-monthly', 'value'),
     Output('channel-dropdown-monthly', 'value'),
     Output('region-dropdown-monthly', 'value'),
     Output('zone-region-dropdown-monthly', 'value'),
     Output('channel-class-dropdown-monthly', 'value')],
    Input('reset-filters-monthly-btn', 'n_clicks'),
    Input('data-store', 'data'),
    prevent_initial_call=True
)
def reset_filters(_, data):
    df = prepare_df(get_df_from_store(data))
    years = [y for y in df['Année'].unique() if pd.notna(y)]
    return max(years) if years else None, [1, 12], None, None, None, None, None

# Callback pour mettre à jour les KPI
@callback(
    [Output('total-activations', 'children'),
     Output('activations-change', 'children'),
     Output('activations-change', 'className'),
     Output('growth-rate', 'children'),
     Output('growth-trend', 'children'),
     Output('growth-trend', 'className'),
     Output('active-regions', 'children'),
     Output('active-offer-types', 'children')],
    [Input('year-dropdown', 'value'),
     Input('month-range-slider', 'value'),
     Input('offer-type-dropdown-monthly', 'value'),
     Input('channel-dropdown-monthly', 'value'),
     Input('region-dropdown-monthly', 'value'),
     Input('zone-region-dropdown-monthly', 'value'),
     Input('channel-class-dropdown-monthly', 'value'),
     Input('apply-filters-monthly-btn', 'n_clicks'),
     Input('data-store', 'data')],
    prevent_initial_call=False
)
def update_kpis(selected_year, month_range, selected_offer_types, selected_channels, selected_regions, selected_zone_regions, selected_channel_classes, _, data):
    df = prepare_df(get_df_from_store(data))
    # Ensure selected_* variables are lists for pandas compatibility
    selected_offer_types = ensure_list(selected_offer_types)
    selected_channels = ensure_list(selected_channels)
    selected_channel_classes = ensure_list(selected_channel_classes)
    selected_regions = ensure_list(selected_regions)
    selected_zone_regions = ensure_list(selected_zone_regions)
    
    # Définir les filtres par défaut
    if not selected_year:
        selected_year = df['Année'].max()
    
    # Filtrer le dataframe en fonction des sélections
    filtered_df = df[df['Année'] == selected_year]
    
    # Ensure min_month and max_month are integers, not tuples
    if isinstance(month_range, (list, tuple)) and len(month_range) == 2:
        min_month, max_month = int(month_range[0]), int(month_range[1])
    else:
        min_month = max_month = int(month_range) if isinstance(month_range, int) else 1
    
    filtered_df = filtered_df[(filtered_df['Mois'] >= min_month) & (filtered_df['Mois'] <= max_month)]
    
    if selected_offer_types and len(selected_offer_types) > 0:
        filtered_df = pd.DataFrame(filtered_df)
        filtered_df = filtered_df[filtered_df['Type Offre'].isin(selected_offer_types)]
    
    if selected_channels and len(selected_channels) > 0:
        filtered_df = pd.DataFrame(filtered_df)
        filtered_df = filtered_df[filtered_df['Type Canal'].isin(selected_channels)]
    
    if selected_channel_classes and len(selected_channel_classes) > 0:
        filtered_df = pd.DataFrame(filtered_df)
        filtered_df = filtered_df[filtered_df['Classe Canal'].isin(selected_channel_classes)]
    
    if selected_regions and len(selected_regions) > 0:
        filtered_df = pd.DataFrame(filtered_df)
        filtered_df = filtered_df[filtered_df['Région'].isin(selected_regions)]
    
    if selected_zone_regions and len(selected_zone_regions) > 0:
        expanded_regions = []
        for zone in selected_zone_regions:
            expanded_regions.extend(zone_region_map.get(zone, []))
        filtered_df = pd.DataFrame(filtered_df)
        filtered_df = filtered_df[filtered_df['Région'].isin(expanded_regions)]
    
    # After each filter, ensure filtered_df is a DataFrame
    if not isinstance(filtered_df, pd.DataFrame):
        filtered_df = pd.DataFrame(filtered_df, columns=df.columns)
    
    # Calculer les KPI
    total_activations = filtered_df['Nbr Activation'].sum()
    
    # Calculer le taux de croissance moyen mensuel pour l'année en cours
    monthly_data = filtered_df.groupby('Mois')['Nbr Activation'].sum().reset_index()
    growth_rates = []
    
    for i in range(1, len(monthly_data)):
        if monthly_data['Nbr Activation'].iloc[i-1] > 0:
            growth = (monthly_data['Nbr Activation'].iloc[i] - monthly_data['Nbr Activation'].iloc[i-1]) / monthly_data['Nbr Activation'].iloc[i-1] * 100
            growth_rates.append(growth)
    
    avg_growth_rate = np.mean(growth_rates) if growth_rates else None
    
    # Tendance du taux de croissance (en hausse, stable ou en baisse)
    if len(growth_rates) >= 2:
        slope, _, _, p_value, _ = stats.linregress(range(len(growth_rates)), growth_rates)
        
        if p_value < 0.05:  # Statistiquement significatif
            if slope > 0.5:
                growth_trend = html.Span([
                    html.I(className="fas fa-chart-line", style={"marginRight": "5px"}),
                    "Tendance à la hausse"
                ])
                growth_trend_class = "text-center small text-success"
            elif slope < -0.5:
                growth_trend = html.Span([
                    html.I(className="fas fa-chart-line", style={"marginRight": "5px"}),
                    "Tendance à la baisse"
                ])
                growth_trend_class = "text-center small text-danger"
            else:
                growth_trend = html.Span([
                    html.I(className="fas fa-grip-lines", style={"marginRight": "5px"}),
                    "Tendance stable"
                ])
                growth_trend_class = "text-center small text-warning"
        else:
            growth_trend = html.Span([
                html.I(className="fas fa-random", style={"marginRight": "5px"}),
                "Pas de tendance claire"
            ])
            growth_trend_class = "text-center small text-muted"
    else:
        growth_trend = html.Span(["Données insuffisantes pour l'analyse de tendance"])
        growth_trend_class = "text-center small text-muted"
    
    # Formater les valeurs pour l'affichage
    formatted_activations = f"{int(total_activations):,}".replace(",", " ")
    
    # Formater le taux de croissance moyen
    if avg_growth_rate is not None:
        formatted_growth_rate = f"{avg_growth_rate:.1f}%"
    else:
        formatted_growth_rate = "N/A"
        growth_trend = html.Span(["Données insuffisantes pour calculer le taux de croissance"])
        growth_trend_class = "text-center small text-muted"
    
    # Calculate active regions and offer types from filtered data
    active_regions = filtered_df['Région'].nunique()
    active_offer_types = filtered_df['Type Offre'].nunique()
    
    return (formatted_activations, html.Span(["Pas de données pour l'année précédente"]), "text-center small text-muted",
            formatted_growth_rate, growth_trend, growth_trend_class,
            f"{active_regions} régions", f"{active_offer_types} types d'offre")

@callback(
    [Output('monthly-trend-chart', 'figure'),
     Output('growth-rate-chart', 'figure')],
    [Input('year-dropdown', 'value'),
     Input('month-range-slider', 'value'),
     Input('offer-type-dropdown-monthly', 'value'),
     Input('channel-dropdown-monthly', 'value'),
     Input('region-dropdown-monthly', 'value'),
     Input('zone-region-dropdown-monthly', 'value'),
     Input('channel-class-dropdown-monthly', 'value'),
     Input('apply-filters-monthly-btn', 'n_clicks'),
     Input('data-store', 'data')],
    prevent_initial_call=False
)
def update_trend_charts(selected_year, month_range, selected_offer_types, selected_channels, selected_regions, selected_zone_regions, selected_channel_classes, _, data):
    df = prepare_df(get_df_from_store(data))
    # Set default filters
    if not selected_year:
        selected_year = df['Année'].max()
    
    # Filter dataframe based on selections
    filtered_df = df[df['Année'] == selected_year]
    
    # Ensure min_month and max_month are integers, not tuples
    if isinstance(month_range, (list, tuple)) and len(month_range) == 2:
        min_month, max_month = int(month_range[0]), int(month_range[1])
    else:
        min_month = max_month = int(month_range) if isinstance(month_range, int) else 1
    
    filtered_df = filtered_df[(filtered_df['Mois'] >= min_month) & (filtered_df['Mois'] <= max_month)]
    
    if selected_offer_types and len(selected_offer_types) > 0:
        filtered_df = filtered_df[filtered_df['Type Offre'].isin(selected_offer_types)]
    
    if selected_channels and len(selected_channels) > 0:
        filtered_df = filtered_df[filtered_df['Type Canal'].isin(selected_channels)]
        
    if selected_channel_classes and len(selected_channel_classes) > 0:
        filtered_df = filtered_df[filtered_df['Classe Canal'].isin(selected_channel_classes)]
        
    if selected_regions and len(selected_regions) > 0:
        filtered_df = filtered_df[filtered_df['Région'].isin(selected_regions)]
    
    if selected_zone_regions and len(selected_zone_regions) > 0:
        expanded_regions = []
        for zone in selected_zone_regions:
            expanded_regions.extend(zone_region_map.get(zone, []))
        filtered_df = filtered_df[filtered_df['Région'].isin(expanded_regions)]
    
    # Calculate aggregations with filtered data
    monthly_data = filtered_df.groupby(['Mois', 'Mois_Nom'])['Nbr Activation'].sum().reset_index()
    monthly_data = monthly_data.sort_values('Mois')
    
    # Create trend charts
    trend_fig = px.line(
        monthly_data, 
        x='Mois_Nom', 
        y='Nbr Activation',
        markers=True,
        line_shape="spline",
        title=f"Évolution mensuelle des activations {selected_year}",
        color_discrete_sequence=['#00B8A9'],
        labels={'Nbr Activation': 'Nombre Activations', 'Mois_Nom': "Mois"}
    ).update_layout(
        template='plotly_white',
        plot_bgcolor='rgba(0, 0, 0, 0)',
        paper_bgcolor='rgba(0, 0, 0, 0)',
        margin=dict(l=20, r=20, t=40, b=40),
        xaxis_title="Mois",
        yaxis_title="Nombre d'Activations",
        xaxis=dict(
            categoryorder='array',
            categoryarray=[month_names[i] for i in range(min_month, max_month + 1)]
        )
    ).update_traces(
        line=dict(width=3)
    )
    
    # Add 3-month moving average if enough data
    if len(monthly_data) >= 3:
        monthly_data['Rolling_Avg'] = monthly_data['Nbr Activation'].rolling(window=3, min_periods=1).mean()
        trend_fig.add_trace(go.Scatter(
            x=monthly_data['Mois_Nom'],
            y=monthly_data['Rolling_Avg'],
            mode='lines',
            name='Moyenne mobile (3 mois)',
            line=dict(color='rgba(44, 160, 44, 0.7)', width=2, dash='dash')
        ))
    
    return trend_fig, px.line(monthly_data, x='Mois_Nom', y='Nbr Activation', title=f"Évolution mensuelle des activations {selected_year}")

# Callback for business insights
@callback(
    Output("business-insights", "children"),
    [Input('year-dropdown', 'value'),
     Input('month-range-slider', 'value'),
     Input('offer-type-dropdown-monthly', 'value'),
     Input('channel-dropdown-monthly', 'value'),
     Input('region-dropdown-monthly', 'value'),
     Input('zone-region-dropdown-monthly', 'value'),
     Input('channel-class-dropdown-monthly', 'value'),
     Input('apply-filters-monthly-btn', 'n_clicks'),
     Input('data-store', 'data')],
    prevent_initial_call=False
)
def generate_business_insights(selected_year, month_range, selected_offer_types, selected_channels, selected_regions, selected_zone_regions, selected_channel_classes, _, data):
    df = prepare_df(get_df_from_store(data))
    # Set default filters
    if not selected_year:
        selected_year = df['Année'].max()
    
    # Filter dataframe based on selections
    filtered_df = df[df['Année'] == selected_year]
    
    # Ensure min_month and max_month are integers, not tuples
    if isinstance(month_range, (list, tuple)) and len(month_range) == 2:
        min_month, max_month = int(month_range[0]), int(month_range[1])
    else:
        min_month = max_month = int(month_range) if isinstance(month_range, int) else 1
    
    filtered_df = filtered_df[(filtered_df['Mois'] >= min_month) & (filtered_df['Mois'] <= max_month)]
    
    if selected_offer_types and len(selected_offer_types) > 0:
        filtered_df = filtered_df[filtered_df['Type Offre'].isin(selected_offer_types)]
    
    if selected_channels and len(selected_channels) > 0:
        filtered_df = filtered_df[filtered_df['Type Canal'].isin(selected_channels)]
        
    if selected_channel_classes and len(selected_channel_classes) > 0:
        filtered_df = filtered_df[filtered_df['Classe Canal'].isin(selected_channel_classes)]
        
    if selected_regions and len(selected_regions) > 0:
        filtered_df = filtered_df[filtered_df['Région'].isin(selected_regions)]
    
    if selected_zone_regions and len(selected_zone_regions) > 0:
        expanded_regions = []
        for zone in selected_zone_regions:
            expanded_regions.extend(zone_region_map.get(zone, []))
        filtered_df = filtered_df[filtered_df['Région'].isin(expanded_regions)]
    
    insights = []
    
    # Monthly trend analysis
    monthly_data = filtered_df.groupby(['Mois', 'Mois_Nom'])['Nbr Activation'].sum().reset_index()
    monthly_data = monthly_data.sort_values('Mois')
    
    if len(monthly_data) > 0:
        best_month_idx = monthly_data['Nbr Activation'].idxmax()
        best_month = monthly_data.loc[best_month_idx, 'Mois_Nom']
        best_month_activations = monthly_data.loc[best_month_idx, 'Nbr Activation']
        
        worst_month_idx = monthly_data['Nbr Activation'].idxmin()
        worst_month = monthly_data.loc[worst_month_idx, 'Mois_Nom']
        worst_month_activations = monthly_data.loc[worst_month_idx, 'Nbr Activation']
        
        insights.append(html.Div([
            html.H6("Tendances Mensuelles:", className="mt-3"),
            html.Ul([
                html.Li([
                    f"Meilleur mois: ", 
                    html.Strong(f"{best_month} avec {int(best_month_activations):,} activations".replace(",", " "))
                ]),
                html.Li([
                    f"Mois le plus faible: ", 
                    html.Strong(f"{worst_month} avec {int(worst_month_activations):,} activations".replace(",", " "))
                ])
            ])
        ]))
    
    # Offer type analysis
    if len(filtered_df) > 0:
        offer_data = filtered_df.groupby('Type Offre')['Nbr Activation'].sum().reset_index().sort_values('Nbr Activation', ascending=False)
        
        top_offer_types = offer_data.head(3)
        offer_insights = []
        
        for idx, row in top_offer_types.iterrows():
            offer_type = row['Type Offre']
            activations = row['Nbr Activation']
            percentage = activations / offer_data['Nbr Activation'].sum() * 100
            offer_insights.append(html.Li([
                f"{offer_type}: ",
                html.Strong(f"{int(activations):,} activations".replace(",", " ")),
                f" ({percentage:.1f}%)"
            ]))
        
        insights.append(html.Div([
            html.H6("Performance par Type d'Offre:", className="mt-3"),
            html.Ul(offer_insights)
        ]))
    
    # Sales channel analysis
    if len(filtered_df) > 0:
        channel_data = filtered_df.groupby('Type Canal')['Nbr Activation'].sum().reset_index().sort_values('Nbr Activation', ascending=False)
        
        top_channels = channel_data.head(3)
        channel_insights = []
        
        for idx, row in top_channels.iterrows():
            channel = row['Type Canal']
            activations = row['Nbr Activation']
            percentage = activations / channel_data['Nbr Activation'].sum() * 100
            channel_insights.append(html.Li([
                f"{channel}: ",
                html.Strong(f"{int(activations):,} activations".replace(",", " ")),
                f" ({percentage:.1f}%)"
            ]))
        
        insights.append(html.Div([
            html.H6("Performance par Canal:", className="mt-3"),
            html.Ul(channel_insights)
        ]))
    
    # Recommendations
    insights.append(html.Div([
        html.H6("Recommandations:", className="mt-3"),
        html.Ul([
            html.Li("Optimiser les campagnes marketing pendant les mois de faible performance"),
            html.Li("Concentrer les efforts sur les types d'offres les plus performants"),
            html.Li("Renforcer les canaux de vente les plus efficaces"),
            html.Li("Analyser les facteurs saisonniers impactant les ventes")
        ])
    ]))
    
    return insights

# Callbacks for comparison charts
@callback(
    [Output('monthly-by-type-chart', 'figure'),
     Output('monthly-by-channel-chart', 'figure'),
     Output('monthly-by-region-chart', 'figure'),
     Output('channel-performance-chart', 'figure')],
    [Input('year-dropdown', 'value'),
     Input('month-range-slider', 'value'),
     Input('offer-type-dropdown-monthly', 'value'),
     Input('channel-dropdown-monthly', 'value'),
     Input('region-dropdown-monthly', 'value'),
     Input('zone-region-dropdown-monthly', 'value'),
     Input('channel-class-dropdown-monthly', 'value'),
     Input('apply-filters-monthly-btn', 'n_clicks'),
     Input('data-store', 'data')],
    prevent_initial_call=False
)
def update_comparison_charts(selected_year, month_range, selected_offer_types, selected_channels, selected_regions, selected_zone_regions, selected_channel_classes, _, data):
    df = prepare_df(get_df_from_store(data))
    # Set default filters
    if not selected_year:
        selected_year = df['Année'].max()
    
    # Filter dataframe based on selections
    filtered_df = df[df['Année'] == selected_year]
    
    # Ensure min_month and max_month are integers, not tuples
    if isinstance(month_range, (list, tuple)) and len(month_range) == 2:
        min_month, max_month = int(month_range[0]), int(month_range[1])
    else:
        min_month = max_month = int(month_range) if isinstance(month_range, int) else 1
    
    filtered_df = filtered_df[(filtered_df['Mois'] >= min_month) & (filtered_df['Mois'] <= max_month)]
    
    if selected_offer_types and len(selected_offer_types) > 0:
        filtered_df = pd.DataFrame(filtered_df)
        filtered_df = filtered_df[filtered_df['Type Offre'].isin(selected_offer_types)]
    
    if selected_channels and len(selected_channels) > 0:
        filtered_df = pd.DataFrame(filtered_df)
        filtered_df = filtered_df[filtered_df['Type Canal'].isin(selected_channels)]
        
    if selected_channel_classes and len(selected_channel_classes) > 0:
        filtered_df = pd.DataFrame(filtered_df)
        filtered_df = filtered_df[filtered_df['Classe Canal'].isin(selected_channel_classes)]
        
    if selected_regions and len(selected_regions) > 0:
        filtered_df = pd.DataFrame(filtered_df)
        filtered_df = filtered_df[filtered_df['Région'].isin(selected_regions)]
    
    if selected_zone_regions and len(selected_zone_regions) > 0:
        expanded_regions = []
        for zone in selected_zone_regions:
            expanded_regions.extend(zone_region_map.get(zone, []))
        filtered_df = pd.DataFrame(filtered_df)
        filtered_df = filtered_df[filtered_df['Région'].isin(expanded_regions)]
    
    # Recalculate data by offer type
    by_type_data = filtered_df.groupby(['Mois', 'Mois_Nom', 'Type Offre'])['Nbr Activation'].sum().reset_index()
    # Add MAF row for each month (sum of Mobile Hybride and Mobile Postpayé)
    if not by_type_data.empty:
        all_months = by_type_data['Mois'].unique()
        maf_rows = []
        for m in all_months:
            mask_maf = (by_type_data['Mois'] == m) & (by_type_data['Type Offre'].str.lower().str.contains('hybride') | by_type_data['Type Offre'].str.lower().str.contains('postpay'))
            maf_value = by_type_data.loc[mask_maf, 'Nbr Activation'].sum()
            mois_nom = by_type_data.loc[by_type_data['Mois'] == m, 'Mois_Nom'].iloc[0] if not by_type_data.loc[by_type_data['Mois'] == m, 'Mois_Nom'].empty else ''
            if maf_value > 0:
                maf_rows.append({'Mois': m, 'Mois_Nom': mois_nom, 'Type Offre': 'MAF', 'Nbr Activation': maf_value})
        # Remove original hybride/postpay rows for those months
        mask_remove = by_type_data['Type Offre'].str.lower().str.contains('hybride') | by_type_data['Type Offre'].str.lower().str.contains('postpay')
        by_type_data = by_type_data[~mask_remove]
        if maf_rows:
            by_type_data = pd.concat([by_type_data, pd.DataFrame(maf_rows)], ignore_index=True)
    by_type_data = by_type_data.sort_values(['Mois', 'Nbr Activation'], ascending=[True, False])
    
    # Recalculate data by channel
    all_channels = sorted([c for c in df['Type Canal'].unique() if pd.notna(c)])
    by_channel_data = filtered_df.groupby(['Mois', 'Mois_Nom', 'Type Canal'])['Nbr Activation'].sum().reset_index()
    # Ensure all channels are present for each month
    months = by_channel_data['Mois_Nom'].unique().tolist()
    full_index = pd.MultiIndex.from_product([months, all_channels], names=['Mois_Nom', 'Type Canal'])
    by_channel_data = by_channel_data.set_index(['Mois_Nom', 'Type Canal']).reindex(full_index, fill_value=0).reset_index()
    by_channel_fig = px.bar(
        by_channel_data,
        x='Mois_Nom',
        y='Nbr Activation',
        color='Type Canal',
        title=f"Répartition mensuelle des activations par canal",
        barmode='group',
        color_discrete_sequence=[COLORS['primary'], COLORS['secondary'], COLORS['accent'], COLORS['success'], COLORS['info']],
        labels={'Nbr Activation': "Nombre d'Activations", 'Mois_Nom': "Mois", 'Type Canal': "Canal"}
    ).update_layout(
        template='plotly_white',
        plot_bgcolor=COLORS['background'],
        paper_bgcolor=COLORS['background'],
        margin=dict(l=20, r=20, t=40, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5),
        xaxis_title="Mois",
        yaxis_title="Nombre d'Activations",
        xaxis=dict(categoryorder='array', categoryarray=[month_names[i] for i in range(min_month, max_month + 1)])
    )
    
    # Recalculate data by region
    by_region_data = filtered_df.groupby(['Mois', 'Mois_Nom', 'Région'])['Nbr Activation'].sum().reset_index()
    by_region_data = by_region_data.sort_values(['Mois', 'Nbr Activation'], ascending=[True, False])
    
    # Limit to top 5 regions for readability
    top_regions = by_region_data.groupby('Région')['Nbr Activation'].sum().nlargest(5).index.tolist()
    by_region_data = by_region_data[by_region_data['Région'].isin(top_regions)]
    
    # Create charts
    by_type_fig = px.bar(
        by_type_data, 
        x='Mois_Nom', 
        y='Nbr Activation',
        color='Type Offre',
        title=f"Répartition mensuelle des activations par type d'offre",
        barmode='group',
        color_discrete_sequence=[COLORS['danger'], COLORS['warning'], COLORS['primary'], COLORS['secondary'], COLORS['accent']],
        labels={'Nbr Activation': "Nombre d'Activations", 'Mois_Nom': "Mois", 'Type Offre': "Type d'Offre"}
    ).update_layout(
        template='plotly_white',
        plot_bgcolor=COLORS['background'],
        paper_bgcolor=COLORS['background'],
        margin=dict(l=20, r=20, t=40, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5),
        xaxis_title="Mois",
        yaxis_title="Nombre d'Activations",
        xaxis=dict(
            categoryorder='array',
            categoryarray=[month_names[i] for i in range(min_month, max_month + 1)]
        )
    )
    
    by_region_fig = px.bar(
        by_region_data, 
        x='Mois_Nom', 
        y='Nbr Activation',
        color='Région',
        title=f"Répartition mensuelle des activations par région (Top 5)",
        barmode='group',
        color_discrete_sequence=[COLORS['accent'], COLORS['primary'], COLORS['secondary'], COLORS['success'], COLORS['info']],
        labels={'Nbr Activation': "Nombre d'Activations", 'Mois_Nom': "Mois", 'Région': "Région"}
    ).update_layout(
        template='plotly_white',
        plot_bgcolor=COLORS['background'],
        paper_bgcolor=COLORS['background'],
        margin=dict(l=20, r=20, t=40, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5),
        xaxis_title="Mois",
        yaxis_title="Nombre d'Activations",
        xaxis=dict(
            categoryorder='array',
            categoryarray=[month_names[i] for i in range(min_month, max_month + 1)]
        )
    )
    
    # Create channel performance chart
    # Calculate the total activations by channel
    channel_performance = filtered_df.groupby('Type Canal')['Nbr Activation'].sum().reset_index()
    channel_performance = channel_performance.sort_values('Nbr Activation', ascending=False)
    
    # Filter out "Inconnu" channel
    channel_performance = channel_performance[channel_performance['Type Canal'] != "Inconnu"]
    
    # Create a horizontal bar chart for channel performance
    channel_performance_fig = px.bar(
        channel_performance,
        y='Type Canal',
        x='Nbr Activation',
        orientation='h',
        title="Performance des Canaux",
        color='Nbr Activation',
        color_continuous_scale=px.colors.sequential.Viridis,
        labels={'Nbr Activation': "Nombre d'Activations", 'Type Canal': "Canal"}
    ).update_layout(
        template='plotly_white',
        plot_bgcolor='rgba(0, 0, 0, 0)',
        paper_bgcolor='rgba(0, 0, 0, 0)',
        margin=dict(l=20, r=20, t=40, b=40),
        yaxis=dict(categoryorder='total ascending'),
        xaxis_title="Nombre d'Activations",
        yaxis_title="Canal"
    )
    
    return by_type_fig, by_channel_fig, by_region_fig, channel_performance_fig

# Callback pour mettre à jour les graphiques de distribution
@callback(
    [Output('activation-distribution-chart', 'figure'),
     Output('market-share-chart', 'figure')],
    [Input('year-dropdown', 'value'),
     Input('month-range-slider', 'value'),
     Input('offer-type-dropdown-monthly', 'value'),
     Input('channel-dropdown-monthly', 'value'),
     Input('region-dropdown-monthly', 'value'),
     Input('zone-region-dropdown-monthly', 'value'),
     Input('channel-class-dropdown-monthly', 'value'),
     Input('apply-filters-monthly-btn', 'n_clicks'),
     Input('data-store', 'data')],
    prevent_initial_call=False
)
def update_distribution_charts(selected_year, month_range, selected_offer_types, selected_channels, selected_regions, selected_zone_regions, selected_channel_classes, _, data):
    df = prepare_df(get_df_from_store(data))
    # Set default filters
    if not selected_year:
        selected_year = df['Année'].max()
    
    # Filter dataframe based on selections
    filtered_df = df[df['Année'] == selected_year]
    
    # Ensure min_month and max_month are integers, not tuples
    if isinstance(month_range, (list, tuple)) and len(month_range) == 2:
        min_month, max_month = int(month_range[0]), int(month_range[1])
    else:
        min_month = max_month = int(month_range) if isinstance(month_range, int) else 1
    
    filtered_df = filtered_df[(filtered_df['Mois'] >= min_month) & (filtered_df['Mois'] <= max_month)]
    
    if selected_offer_types and len(selected_offer_types) > 0:
        filtered_df = pd.DataFrame(filtered_df)
        filtered_df = filtered_df[filtered_df['Type Offre'].isin(selected_offer_types)]
    
    if selected_channels and len(selected_channels) > 0:
        filtered_df = pd.DataFrame(filtered_df)
        filtered_df = filtered_df[filtered_df['Type Canal'].isin(selected_channels)]
    
    if selected_channel_classes and len(selected_channel_classes) > 0:
        filtered_df = pd.DataFrame(filtered_df)
        filtered_df = filtered_df[filtered_df['Classe Canal'].isin(selected_channel_classes)]
        
    if selected_regions and len(selected_regions) > 0:
        filtered_df = pd.DataFrame(filtered_df)
        filtered_df = filtered_df[filtered_df['Région'].isin(selected_regions)]
    
    if selected_zone_regions and len(selected_zone_regions) > 0:
        expanded_regions = []
        for zone in selected_zone_regions:
            expanded_regions.extend(zone_region_map.get(zone, []))
        filtered_df = pd.DataFrame(filtered_df)
        filtered_df = filtered_df[filtered_df['Région'].isin(expanded_regions)]
    
    # 1. Distribution des activations par type d'offre (Pie chart)
    type_distribution = filtered_df.groupby('Type Offre')['Nbr Activation'].sum().reset_index()
    type_distribution = type_distribution.sort_values('Nbr Activation', ascending=False)
    fig_distribution = px.pie(
        type_distribution, 
        values='Nbr Activation', 
        names='Type Offre',
        title="Distribution des Activations par Type d'Offre",
        color_discrete_sequence=px.colors.qualitative.Set3,
        hole=0.4
    )
    fig_distribution.update_layout(
        template='plotly_white',
        plot_bgcolor='rgba(0, 0, 0, 0)',
        paper_bgcolor='rgba(0, 0, 0, 0)',
        margin=dict(l=20, r=20, t=40, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
    )
    
    # 2. Market Share (Treemap)
    market_share = filtered_df.groupby(['Type Offre', 'Prestation Offre'])['Nbr Activation'].sum().reset_index()
    if market_share.empty or market_share['Nbr Activation'].sum() == 0:
        fig_market = go.Figure()
    else:
        market_share['Pourcentage'] = market_share['Nbr Activation'] / market_share['Nbr Activation'].sum() * 100
        fig_market = px.treemap(
            market_share,
            path=['Type Offre', 'Prestation Offre'],
            values='Nbr Activation',
            color='Pourcentage',
            color_continuous_scale='RdBu',
            title="Part de Marché par Type d'Offre et Prestation"
        )
    return fig_distribution, fig_market

def ensure_list(x):
    if x is not None and not isinstance(x, list):
        if isinstance(x, (np.ndarray, tuple)):
            return list(x)
        return [x]
    return x