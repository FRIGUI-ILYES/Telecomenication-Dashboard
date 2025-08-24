import dash
from dash import dcc, html, Input, Output, callback, dash_table, State
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime
import statsmodels.api as sm
from scipy import stats
from scipy.stats import shapiro, anderson
from dash.exceptions import PreventUpdate
from sklearn.preprocessing import PolynomialFeatures

# Load the dataset
df = pd.read_csv('data/data_courante.csv', sep=';')

# Data exploration - Print information about the data
print(f"Original data shape: {df.shape}")
print(f"Columns: {df.columns.tolist()}")
print(f"Sample head data:\n{df.head(2)}")

# Clean and prepare data 
df['Date Jour'] = pd.to_datetime(df['Date Jour'], format='%d/%m/%Y %H:%M', errors='coerce')
df['Mois'] = df['Date Jour'].dt.month
df['Année'] = df['Date Jour'].dt.year.astype('Int64')  
df['Nbr Activation'] = pd.to_numeric(df['Nbr Activation'], errors='coerce')
df['Nbr Activation'] = df['Nbr Activation'].fillna(0)

# Create a Month Name lookup for better display
month_names = {'1': 'Janvier', '2': 'Février', '3': 'Mars', '4': 'Avril', '5': 'Mai', '6': 'Juin', 
               '7': 'Juillet', '8': 'Août', '9': 'Septembre', '10': 'Octobre', '11': 'Novembre', '12': 'Décembre'}
df['Mois_Nom'] = df.Mois.map(month_names).fillna('Non spécifié')

# Create week number for time series analysis
df['Semaine'] = df['Date Jour'].dt.isocalendar().week.astype('Int64')

# Filter out null values from dropdowns
offer_types = [t for t in df['Type Offre'].unique() if pd.notna(t)]
if 'MAF' not in offer_types:
    offer_types.append('MAF')
services = [s for s in df['Prestation Offre'].unique() if pd.notna(s)]
regions = [r for r in df['Région'].unique() if pd.notna(r)]
channels = [c for c in df['Type Canal'].unique() if pd.notna(c)]
B2B_SEGMENTS = ['Enterprise/SME', 'Entreprise/Soho', 'Enterprise/KeyAccounts', 'Enterprise/Government']
segments = [s for s in df['Segment Client'].unique() if pd.notna(s)]
if 'B2B' not in segments:
    segments.append('B2B')
points_of_sale = [p for p in df['Point de Vente'].unique() if pd.notna(p)]
distributors = [d for d in df['Distributeur'].unique() if pd.notna(d)]
offer_groups = [g for g in df['Groupe Offre'].unique() if pd.notna(g)]
plans = [p for p in df['Forfait Offre'].unique() if pd.notna(p)]
years = [y for y in df['Année'].unique() if pd.notna(y)]

# Create formatted plans options
plan_options = []
for p in plans:
    if isinstance(p, str):
        label = p.strip() if p.strip() else 'Non spécifié'
        plan_options.append({'label': label, 'value': p})
    else:
        continue  # Skip non-string values

# Fix DatePickerRange arguments to use scalar datetime values
min_date = df['Date Jour'].min()
max_date = df['Date Jour'].max()
if isinstance(min_date, pd.Series):
    min_date = min_date.iloc[0]
if isinstance(max_date, pd.Series):
    max_date = max_date.iloc[0]
if hasattr(min_date, 'to_pydatetime'):
    min_date = min_date.to_pydatetime()
if hasattr(max_date, 'to_pydatetime'):
    max_date = max_date.to_pydatetime()

# Add Zone de Region filter options
zone_region_options = [
    {'label': 'Grand Tunis', 'value': 'Grand Tunis'},
    {'label': 'Nord', 'value': 'Nord'},
    {'label': 'Sud', 'value': 'Sud'},
    {'label': 'Centre', 'value': 'Centre'},
]  # type: ignore
zone_region_map = {
    'Grand Tunis': ['Tunis', 'Ben Arous', 'Ariana', 'Mannouba'],
    'Nord': ['Benzart', 'Jendouba', 'Beja', 'Zaghouane', 'Nabeul', 'Seliana', 'Kef'],
    'Sud': ['Sfax', 'Mednine', 'Gabes', 'Gbelli', 'Touzer', 'Gafsa', 'Tataouine'],
    'Centre': ['Monastir', 'Sousse', 'Mahdia', 'Kasserine', 'Kairouan', 'Sidi Bouzid'],
}

# Define the layout for the Filtering page
layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H3("Filtrage Avancé et Analyse Statistique", className="mb-4 mt-4")
        ])
    ]),
    
    # Advanced Filter Section
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Filtres Avancés", className="bg-light"),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.Label("Période"),
                            dcc.DatePickerRange(
                                id='date-picker-range-filtering',
                                min_date_allowed=min_date,
                                max_date_allowed=max_date,
                                start_date=min_date,
                                end_date=max_date,
                                className="w-100 mb-4"
                            ),
                        ], md=6),
                        dbc.Col([
                            html.Label("Type d'Offre"),
                            dcc.Dropdown(
                                id='offer-type-dropdown-filtering',
                                options=[{'label': t if t != 'MAF' else "MAF (Mobile hybride et mobile Postpaye combinés)", 'value': t} for t in offer_types],
                                multi=True,
                                placeholder="Sélectionner un type d'offre",
                                className="mb-4"
                            ),
                        ], md=6),
                    ]),
                    dbc.Row([
                        dbc.Col([
                            html.Label("Région"),
                            dcc.Dropdown(
                                id='region-dropdown-filtering',
                                options=[{'label': r, 'value': r} for r in regions],
                                multi=True,
                                placeholder="Sélectionner une région",
                                className="mb-4"
                            ),
                        ], md=6),
                        dbc.Col([
                            html.Label("Segment Client"),
                            dcc.Dropdown(
                                id='segment-dropdown-filtering',
                                options=[{'label': s if s != 'B2B' else "B2B (Business to Business, regroupe les segments Enterprise/SME, Entreprise/Soho, Enterprise/KeyAccounts, Enterprise/Government)", 'value': s} for s in segments],
                                multi=True,
                                placeholder="Sélectionner un segment client",
                                className="mb-4"
                            ),
                        ], md=6),
                    ]),
                    dbc.Row([
                        dbc.Col([
                            html.Label("Type de Canal", className="d-block"),
                            dcc.Dropdown(
                                id='channel-type-dropdown-filtering',
                                options=[{'label': c, 'value': c} for c in channels],
                                multi=True,
                                placeholder="Sélectionner un type de canal",
                                className="mb-4"
                            ),
                        ], md=6),
                        dbc.Col([
                            html.Label("Classe Canal", className="d-block"),
                            dcc.Dropdown(
                                id='channel-class-dropdown-filtering',
                                options=[{'label': cc, 'value': cc} for cc in df['Classe Canal'].dropna().unique()],
                                multi=True,
                                placeholder="Sélectionner une classe de canal",
                                className="mb-4"
                            ),
                        ], md=6),
                    ], className="mb-3"),
                    dbc.Row([
                        dbc.Col([
                            html.Label("Groupe Offre", className="d-block"),
                            dcc.Dropdown(
                                id='offer-group-dropdown-filtering',
                                options=[{'label': g, 'value': g} for g in offer_groups],
                                multi=True,
                                placeholder="Sélectionner un groupe d'offre",
                                className="mb-4"
                            ),
                        ], md=12),
                    ], className="mb-3"),
                    dbc.Row([
                        dbc.Col([
                            html.Label("Zone de Region"),
                            dcc.Dropdown(
                                id='zone-region-dropdown-filtering',
                                options=zone_region_options,  # type: ignore
                                multi=True,
                                placeholder="Sélectionner une zone de région",
                                className="mb-4"
                            ),
                        ], md=6),
                    ], className="mb-3"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Button("Appliquer les Filtres", color="primary", id="apply-advanced-filters-btn", className="me-2"),
                            dbc.Button("Réinitialiser", color="secondary", id="reset-advanced-filters-btn"),
                        ], className="d-flex justify-content-end")
                    ], className="mt-2"),
                ]),
            ], className="mb-4 filter-section"),
        ]),
    ]),
    
    # Create a store for the filtered data
    dcc.Store(id="filtered-data-store"),
    
    # Results Section
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Résultats du Filtrage", className="bg-light"),
                dbc.CardBody([
                    html.Div(id="filtered-results-stats", className="mb-3"),
                    html.Div(
                        dash_table.DataTable(
                            id='filtered-data-table',
                            columns=[
                                {"name": i, "id": i} for i in df.columns if i not in ['Date Jour', 'Mois_Nom', 'Semaine']
                            ],
                            data=[],  # Will be populated by callback
                            page_size=10,
                            style_table={'overflowX': 'auto'},
                            style_as_list_view=True,
                            style_header={
                                'backgroundColor': '#0B4563',
                                'color': 'white',
                                'fontWeight': 'bold'
                            },
                            style_cell={
                                'padding': '10px',
                                'textAlign': 'left'
                            },
                            sort_action='native',
                            filter_action='native',
                            export_format='csv',
                        ),
                        id="table-container",
                        className="mb-4"
                    ),
                    dbc.Row([
                        dbc.Col([
                            dbc.Button([html.I(className="fas fa-download me-2"), "Exporter CSV"], 
                                      id="export-filtered-csv-btn", 
                                      color="secondary", 
                                      className="me-2"),
                            dbc.Button([html.I(className="fas fa-chart-pie me-2"), "Visualiser"], 
                                      id="visualize-filtered-data-btn", 
                                      color="primary"),
                        ], className="d-flex justify-content-end")
                    ]),
                ]),
            ], className="chart-container"),
        ]),
    ], className="mb-4"),
    
    # Business Insights Section
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Tableau de Bord Business", className="bg-light"),
                dbc.CardBody([
                    dbc.Row([
                        # KPI Cards
                        dbc.Col([
                            dbc.Card([
                                dbc.CardBody([
                                    html.H4("Activations", className="card-title text-center"),
                                    html.H2(id="kpi-total-activations", className="text-center text-primary mb-0"),
                                    html.P(id="kpi-activations-change", className="text-center small mb-0 mt-2")
                                ])
                            ], className="mb-3 h-100 shadow-sm")
                        ], md=3),
                        
                    ]),
                    
                    # Chart Tabs
                    dbc.Tabs([
                        dbc.Tab(label="Tendances", tab_id="trends-tab", children=[
                            dbc.Row([
                                dbc.Col([
                                    dbc.Card([
                                        dbc.CardHeader("Évolution Temporelle", className="bg-light"),
                                        dbc.CardBody([
                                            dcc.Graph(id='business-trend-chart', config={'displayModeBar': False})
                                        ])
                                    ], className="mb-3 h-100")
                                ], md=12),
                            ]),
                            dbc.Row([
                                dbc.Col([
                                    dbc.Card([
                                        dbc.CardHeader("Répartition par Région", className="bg-light"),
                                        dbc.CardBody([
                                            dcc.Graph(id='business-region-chart', config={'displayModeBar': False})
                                        ])
                                    ], className="mb-3 h-100")
                                ], md=6),
                                dbc.Col([
                                    dbc.Card([
                                        dbc.CardHeader("Répartition par Type d'Offre", className="bg-light"),
                                        dbc.CardBody([
                                            dcc.Graph(id='business-offer-chart', config={'displayModeBar': False})
                                        ])
                                    ], className="mb-3 h-100")
                                ], md=6),
                            ]),
                        ]),
                        dbc.Tab(label="Performance des Canaux", tab_id="channels-tab", children=[
                            dbc.Row([
                                dbc.Col([
                                    dbc.Card([
                                        dbc.CardHeader("Performance par Type de Canal", className="bg-light"),
                                        dbc.CardBody([
                                            dcc.Graph(id='business-channel-type-chart', config={'displayModeBar': False})
                                        ])
                                    ], className="mb-3 h-100")
                                ], md=6),
                                dbc.Col([
                                    dbc.Card([
                                        dbc.CardHeader("Performance par Classe de Canal", className="bg-light"),
                                        dbc.CardBody([
                                            dcc.Graph(id='business-channel-class-chart', config={'displayModeBar': False})
                                        ])
                                    ], className="mb-3 h-100")
                                ], md=6),
                            ]),
                            dbc.Row([
                                dbc.Col([
                                    dbc.Card([
                                        dbc.CardHeader("Évolution des Canaux dans le Temps", className="bg-light"),
                                        dbc.CardBody([
                                            dcc.Graph(id='business-channel-trend-chart', config={'displayModeBar': False})
                                        ])
                                    ], className="mb-3 h-100")
                                ], md=12),
                            ]),
                        ]),
                        dbc.Tab(label="Segmentation Client", tab_id="segments-tab", children=[
                            dbc.Row([
                                dbc.Col([
                                    dbc.Card([
                                        dbc.CardHeader("Répartition par Segment Client", className="bg-light"),
                                        dbc.CardBody([
                                            dcc.Graph(id='business-segment-chart', config={'displayModeBar': False})
                                        ])
                                    ], className="mb-3 h-100")
                                ], md=6),

                            ]),
                            dbc.Row([
                                dbc.Col([
                                    dbc.Card([
                                        dbc.CardHeader("Analyse des Segments par Canal", className="bg-light"),
                                        dbc.CardBody([
                                            dcc.Graph(id='business-segment-channel-chart', config={'displayModeBar': False})
                                        ])
                                    ], className="mb-3 h-100")
                                ], md=12),
                            ]),
                        ]),
                        dbc.Tab(label="Recommandations", tab_id="recommendations-tab", children=[
                            dbc.Row([
                                dbc.Col([
                                    dbc.Card([
                                        dbc.CardHeader("Insights Business", className="bg-light"),
                                        dbc.CardBody([
                                            html.Div(id="business-insights")
                                        ])
                                    ], className="mb-3 h-100")
                                ], md=12),
                            ]),
                            dbc.Row([
                                dbc.Col([
                                    dbc.Card([
                                        dbc.CardHeader("Opportunités d'Amélioration", className="bg-light"),
                                        dbc.CardBody([
                                            html.Div(id="business-opportunities")
                                        ])
                                    ], className="mb-3 h-100")
                                ], md=6),
                                dbc.Col([
                                    dbc.Card([
                                        dbc.CardHeader("Actions Recommandées", className="bg-light"),
                                        dbc.CardBody([
                                            html.Div(id="business-actions")
                                        ])
                                    ], className="mb-3 h-100")
                                ], md=6),
                            ]),
                        ]),
                    ], id="business-tabs", active_tab="trends-tab"),
                ]),
            ], className="mb-4"),
        ]),
    ]),
    
    # Visualization Section
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Visualisation des Données Filtrées", className="bg-light"),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.Label("Type de Visualisation"),
                            dcc.Dropdown(
                                id='visualization-type-dropdown',
                                options=[
                                    {'label': 'Diagramme à Barres', 'value': 'bar'},
                                    {'label': 'Diagramme Circulaire', 'value': 'pie'},
                                    {'label': 'Courbe d\'Evolution', 'value': 'line'},
                                    {'label': 'Boîte à Moustaches', 'value': 'box'},
                                    {'label': 'Carte de Chaleur', 'value': 'heatmap'},
                                    {'label': 'Nuage de Points', 'value': 'scatter'},
                                ],
                                value='bar',
                                className="mb-3"
                            ),
                        ], md=4),
                        dbc.Col([
                            html.Label("Axe X (Groupement)"),
                            dcc.Dropdown(
                                id='x-axis-dropdown',
                                options=[
                                    {'label': 'Type d\'Offre', 'value': 'Type Offre'},
                                    {'label': 'Région', 'value': 'Région'},
                                    {'label': 'Type Canal', 'value': 'Type Canal'},
                                    {'label': 'Segment Client', 'value': 'Segment Client'},
                                    {'label': 'Groupe Offre', 'value': 'Groupe Offre'},
                                    {'label': 'Mois', 'value': 'Mois'},
                                    {'label': 'Année', 'value': 'Année'},
                                    {'label': 'Semaine', 'value': 'Semaine'},
                                ],
                                value='Type Offre',
                                className="mb-3"
                            ),
                        ], md=4),
                        dbc.Col([
                            html.Label("Axe Y (Métrique)"),
                            dcc.Dropdown(
                                id='y-axis-dropdown',
                                options=[
                                    {'label': 'Nombre d\'Activations', 'value': 'Nbr Activation'},
                                    {'label': 'Nombre d\'Offres', 'value': 'count'},
                                ],
                                value='Nbr Activation',
                                className="mb-3"
                            ),
                        ], md=4),
                    ]),
                    dcc.Graph(
                        id='filtered-data-visualization',
                        figure=go.Figure(),
                        config={'displayModeBar': False}
                    ),
                ]),
            ], className="chart-container mb-4", id="visualization-card"),
        ]),
    ]),
    
    # Footer
    dbc.Row([
        dbc.Col([
            html.Hr(),
            html.P("© 2023 Tunisie Telecom - Analyse Statistique et Filtrage", className="text-center text-muted")
        ])
    ])
], fluid=True)

# Initial setup for distribution plots
@callback(
    Output("distribution-plots", "children"),
    Input("apply-advanced-filters-btn", "n_clicks")
)
def update_distribution_plots(n_clicks):
    # Create improved distribution plots with better scaling
    
    # Distribution of Nbr Activation with better binning and scaling
    fig_activations = px.histogram(
        df[df['Nbr Activation'] <= 50],  # Filter extreme values for better visualization
        x="Nbr Activation",
        title="Distribution du Nombre d'Activations",
        labels={"Nbr Activation": "Nombre d'Activations"},
        opacity=0.7,
        nbins=50  # Better binning
    )
    fig_activations.update_layout(
        bargap=0.1,
        height=400,  # Fixed height
        xaxis_title_font={"size": 14},
        yaxis_title_font={"size": 14},
        margin={"l": 60, "r": 30, "t": 50, "b": 50}
    )

    # Return only the activation distribution plot
    return dbc.Row([
        dbc.Col([
            dcc.Graph(figure=fig_activations, className="distribution-plot")
        ], md=12, lg=6, className="mb-4"),
    ])

# Callback to handle filtering
@callback(
    Output("filtered-data-store", "data"),
    Output("filtered-results-stats", "children"),
    [
        Input("apply-advanced-filters-btn", "n_clicks"),
        Input("reset-advanced-filters-btn", "n_clicks"),
    ],
    [
        State("date-picker-range-filtering", "start_date"),
        State("date-picker-range-filtering", "end_date"),
        State("offer-type-dropdown-filtering", "value"),
        State("region-dropdown-filtering", "value"),
        State("segment-dropdown-filtering", "value"),
        State("channel-type-dropdown-filtering", "value"),
        State("channel-class-dropdown-filtering", "value"),
        State("offer-group-dropdown-filtering", "value"),
        State("zone-region-dropdown-filtering", "value"),
    ],
    prevent_initial_call=True
)
def filter_data(n_clicks_apply, n_clicks_reset, start_date, end_date, offer_types, regions, segments, channels, channel_classes, offer_groups, zone_regions):
    ctx = dash.callback_context
    button_id = ctx.triggered[0]['prop_id'].split('.')[0] if ctx.triggered else None
    
    if button_id == "reset-advanced-filters-btn":
        # Return entire dataset on reset
        return df.to_dict('records'), html.Div([
            html.H5(f"Données complètes: {len(df)} enregistrements"),
            html.P(f"Période: {df['Date Jour'].min().strftime('%d/%m/%Y')} - {df['Date Jour'].max().strftime('%d/%m/%Y')}")
        ])
    
    # Filter data based on user selections
    filtered_df = df.copy()
    
    if start_date and end_date:
        start_date = pd.to_datetime(start_date)
        end_date = pd.to_datetime(end_date)
        filtered_df = filtered_df[(filtered_df['Date Jour'] >= start_date) & (filtered_df['Date Jour'] <= end_date)]
        filtered_df = pd.DataFrame(filtered_df)  # Ensure it's a DataFrame
    
    # --- MAF LOGIC ---
    if offer_types and len(offer_types) > 0:
        offer_types_expanded = []
        for t in offer_types:
            if t == 'MAF':
                offer_types_expanded.extend([
                    ot for ot in df['Type Offre'].unique()
                    if isinstance(ot, str) and (
                        'hybride' in ot.lower() or 'postpay' in ot.lower()
                    )
                ])
            else:
                offer_types_expanded.append(t)
        filtered_df = filtered_df[filtered_df['Type Offre'].isin(offer_types_expanded)]  # type: ignore
        # --- Group as MAF for visualization ---
        if 'MAF' in offer_types:
            filtered_df.loc[  # type: ignore
                filtered_df['Type Offre'].str.lower().str.contains('hybride') |  # type: ignore
                filtered_df['Type Offre'].str.lower().str.contains('postpay'),  # type: ignore
                'Type Offre'] = 'MAF'
    
    if regions and len(regions) > 0:
        filtered_df = filtered_df[filtered_df['Région'].isin(regions)]  # type: ignore
        
    if segments and len(segments) > 0:
        segments_expanded = []
        for s in segments:
            if s == 'B2B':
                segments_expanded.extend(B2B_SEGMENTS)
            else:
                segments_expanded.append(s)
        filtered_df = filtered_df[filtered_df['Segment Client'].isin(segments_expanded)]  # type: ignore
        # --- Group as B2B for visualization ---
        if 'B2B' in segments:
            filtered_df.loc[  # type: ignore
                filtered_df['Segment Client'].isin(B2B_SEGMENTS),  # type: ignore
                'Segment Client'] = 'B2B'
    
    if channels and len(channels) > 0:
        filtered_df = filtered_df[filtered_df['Type Canal'].isin(channels)]  # type: ignore
        
    if channel_classes and len(channel_classes) > 0:
        filtered_df = filtered_df[filtered_df['Classe Canal'].isin(channel_classes)]  # type: ignore
        
    if offer_groups and len(offer_groups) > 0:
        filtered_df = filtered_df[filtered_df['Groupe Offre'].isin(offer_groups)]  # type: ignore
    
    if zone_regions and len(zone_regions) > 0:
        expanded_regions = []
        for zone in zone_regions:
            expanded_regions.extend(zone_region_map.get(zone, []))
        filtered_df = filtered_df[filtered_df['Région'].isin(expanded_regions)]  # type: ignore
    
    # Create a summary of filtered data
    stats_summary = html.Div([
        html.H5(f"Résultats filtrés: {len(filtered_df)} enregistrements"),
        html.P(f"Période sélectionnée: {start_date.strftime('%d/%m/%Y') if start_date else ''} - {end_date.strftime('%d/%m/%Y') if end_date else ''}"),
        dbc.Alert([
            html.H6("Résumé Statistique"),
            html.P(f"Nombre total d'activations: {filtered_df['Nbr Activation'].sum():,.0f}"),
        ], color="info", className="mt-3")
    ])
    
    # Ensure filtered_df is a DataFrame before calling to_dict
    filtered_df = pd.DataFrame(filtered_df)
    return filtered_df.to_dict('records'), stats_summary

# Callback for filtered data table
@callback(
    Output("filtered-data-table", "data"),
    Input("filtered-data-store", "data")
)
def update_filtered_table(data):
    if data:
        return data[:1000]  # Limit to 1000 rows for performance
    # Return the full dataset if no filtered data
    return df.head(1000).to_dict('records')

# Callback to show visualization card when clicked
@callback(
    Output("visualization-card", "style"),
    Input("visualize-filtered-data-btn", "n_clicks")
)
def show_visualization_card(n_clicks):
    # Always display the visualization card
    return {"display": "block"}

# Callback for visualization
@callback(
    Output("filtered-data-visualization", "figure"),
    [
        Input("visualization-type-dropdown", "value"),
        Input("x-axis-dropdown", "value"),
        Input("y-axis-dropdown", "value"),
        Input("filtered-data-store", "data"),
    ]
)
def update_visualization(viz_type, x_axis, y_axis, filtered_data):
    if not filtered_data:
        # Use full dataset if no filtered data
        data_to_use = df
    else:
        data_to_use = pd.DataFrame(filtered_data)
    
    if len(data_to_use) == 0:
        return go.Figure()
    
    # Prepare data for visualization
    if y_axis == "count":
        if viz_type == 'pie':
            agg_data = data_to_use[x_axis].value_counts().reset_index()
            agg_data.columns = [x_axis, 'Count']
            fig = px.pie(agg_data, values='Count', names=x_axis, title=f"Répartition par {x_axis}")
        elif viz_type == 'bar':
            fig = px.histogram(data_to_use, x=x_axis, title=f"Nombre d'offres par {x_axis}")
        elif viz_type == 'line':
            if x_axis in ['Mois', 'Année', 'Semaine']:
                agg_data = data_to_use.groupby(x_axis).size().reset_index(name='Count')
                fig = px.line(agg_data, x=x_axis, y='Count', markers=True, title=f"Évolution du nombre d'offres par {x_axis}")
            else:
                return go.Figure()
        elif viz_type == 'heatmap':
            # For heatmap, we need another dimension - use Type Offre if not already selected
            other_axis = 'Type Offre' if x_axis != 'Type Offre' else 'Région'
            heatmap_data = pd.crosstab(data_to_use[x_axis], data_to_use[other_axis])
            fig = px.imshow(heatmap_data, title=f"Heatmap: {x_axis} vs {other_axis}")
        elif viz_type == 'box':
            fig = px.box(data_to_use, x=x_axis, title=f"Distribution par {x_axis}")
        else:
            return go.Figure()
    else:
        if viz_type == 'pie':
            agg_data = data_to_use.groupby(x_axis)[y_axis].sum().reset_index()
            fig = px.pie(agg_data, values=y_axis, names=x_axis, title=f"{y_axis} par {x_axis}")
        elif viz_type == 'bar':
            agg_data = data_to_use.groupby(x_axis)[y_axis].sum().reset_index()
            fig = px.bar(agg_data, x=x_axis, y=y_axis, title=f"{y_axis} par {x_axis}")
        elif viz_type == 'line':
            if x_axis in ['Mois', 'Année', 'Semaine']:
                agg_data = data_to_use.groupby(x_axis)[y_axis].sum().reset_index()
                fig = px.line(agg_data, x=x_axis, y=y_axis, markers=True, title=f"Évolution de {y_axis} par {x_axis}")
            else:
                return go.Figure()
        elif viz_type == 'heatmap':
            # For heatmap, we need another dimension - use Type Offre if not already selected
            other_axis = 'Type Offre' if x_axis != 'Type Offre' else 'Région'
            heatmap_data = pd.pivot_table(
                data_to_use, 
                values=y_axis, 
                index=x_axis,
                columns=other_axis, 
                aggfunc='sum',
                fill_value=0
            )
            fig = px.imshow(heatmap_data, title=f"Heatmap: {y_axis} par {x_axis} vs {other_axis}")
        elif viz_type == 'box':
            fig = px.box(data_to_use, x=x_axis, y=y_axis, title=f"Distribution de {y_axis} par {x_axis}")
        else:
            return go.Figure()
    
    return fig

# Callback for correlation heatmap
@callback(
    Output("correlation-heatmap", "figure"),
    Input("filtered-data-store", "data")
)
def update_correlation(filtered_data):
    if not filtered_data:
        # Use full dataset if no filtered data
        numeric_data = df[['Nbr Activation', 'Mois', 'Semaine']].copy()
        df_corr = numeric_data.corr()
    else:
        filtered_df = pd.DataFrame(filtered_data)
        if len(filtered_df) < 2:
            # Use full dataset if filtered data is insufficient
            numeric_data = df[['Nbr Activation', 'Mois', 'Semaine']].copy()
            df_corr = numeric_data.corr()
        else:
            # Create a copy with just the numeric columns we need, excluding 'Année' since it's a date variable
            numeric_data = filtered_df[['Nbr Activation', 'Mois', 'Semaine']].copy()
            # Calculate correlation matrix
            df_corr = numeric_data.corr()
    
    fig = px.imshow(
        df_corr, 
        text_auto=True, 
        aspect="auto",
        title="Matrice de Corrélation des Variables Numériques",
        color_continuous_scale="RdBu_r",
        zmin=-1, zmax=1
    )
    
    # Improve the layout
    fig.update_layout(
        height=600,
        margin=dict(l=60, r=60, t=70, b=60),
    )
    
    return fig

# Callback for regression analysis
@callback(
    [
        Output("regression-plot", "figure"),
        Output("regression-stats", "children")
    ],
    [
        Input("dependent-var-dropdown", "value"),
        Input("independent-var-dropdown", "value"),
        Input("regression-type-dropdown", "value"),
        Input("polynomial-degree-slider", "value"),
        Input("regression-options-checklist", "value"),
        Input("filtered-data-store", "data")
    ]
)
def update_regression(dependent_var, independent_var, regression_type, polynomial_degree, regression_options, filtered_data):
    if not filtered_data:
        # Use full dataset if no filtered data
        data_df = df
    else:
        data_df = pd.DataFrame(filtered_data)
        if len(data_df) < 10:  # Need minimum data points
            return go.Figure(), "Pas assez de données pour l'analyse de régression"
    
    # Remove any NA values
    data_df = data_df[[dependent_var, independent_var]].dropna()
    
    # Check if we have enough data
    if len(data_df) < 10:
        return go.Figure(), "Pas assez de données pour l'analyse de régression (minimum 10 points)"
    
    # Set options
    show_confidence_interval = 1 in regression_options
    detect_outliers = 2 in regression_options
    
    # Create figure
    fig = px.scatter(data_df, x=independent_var, y=dependent_var, 
                    title=f"Régression: {dependent_var} vs {independent_var}",
                    labels={dependent_var: dependent_var, independent_var: independent_var})
    
    # Extract X and y for modeling
    X_orig = data_df[independent_var].values
    y = data_df[dependent_var].values
    
    # Sort X for proper line plotting
    sort_idx = np.argsort(X_orig)
    X_sorted = X_orig[sort_idx]
    y_sorted = y[sort_idx]
    
    # Improve marker appearance for better visibility 
    fig.update_traces(marker=dict(
        size=10,
        color='rgba(255, 217, 47, 0.8)',  # Yellow with transparency
        line=dict(width=1, color='black')
    ))

    try:
        # Fit regression model based on type
        if regression_type == 'linear':
            # Create design matrix for linear regression
            X_design = sm.add_constant(X_orig.reshape(-1, 1))
            X_sorted_design = sm.add_constant(X_sorted.reshape(-1, 1))
            
            # Fit model
            model = sm.OLS(y, X_design).fit()
            
            # Generate predictions
            y_pred = model.predict(X_sorted_design)
            
            # Get equation
            if model.params[0] >= 0:
                equation = f"y = {model.params[1]:.4f}x + {model.params[0]:.4f}"
            else:
                equation = f"y = {model.params[1]:.4f}x - {abs(model.params[0]):.4f}"
            
            # Add regression line
            fig.add_trace(go.Scatter(
                x=X_sorted, 
                y=y_pred, 
                mode='lines', 
                name='Régression Linéaire',
                line=dict(color='red', width=3)
            ))
            
            # Add confidence intervals if requested
            if show_confidence_interval:
                # Get prediction intervals
                predictions = model.get_prediction(X_sorted_design)
                conf_int = predictions.conf_int(alpha=0.05)  # 95% confidence interval
                lower = conf_int[:, 0]
                upper = conf_int[:, 1]
                
                # Add confidence intervals
                fig.add_trace(go.Scatter(
                    x=np.concatenate([X_sorted, X_sorted[::-1]]),
                    y=np.concatenate([upper, lower[::-1]]),
                    fill='toself',
                    fillcolor='rgba(255,0,0,0.2)',
                    line=dict(color='rgba(255,0,0,0)'),
                    name="Intervalle de Confiance (95%)",
                    showlegend=True
                ))
            
            # Detect outliers if requested
            outlier_info = ""
            if detect_outliers:
                # Studentized residuals for better outlier detection
                influence = model.get_influence()
                studentized_residuals = influence.resid_studentized_internal
                
                # Mark points with absolute studentized residuals > 2 as outliers
                is_outlier = abs(studentized_residuals) > 2
                
                if np.any(is_outlier):
                    # Create a new trace for outliers
                    fig.add_trace(go.Scatter(
                        x=X_orig[is_outlier],
                        y=y[is_outlier],
                        mode='markers',
                        marker=dict(
                            size=12,
                            color='yellow',
                            line=dict(width=2, color='black'),
                            symbol='circle-open'
                        ),
                        name='Valeurs Aberrantes',
                    ))
                    
                    # Count outliers for info
                    n_outliers = np.sum(is_outlier)
                    outlier_info = f"{n_outliers} valeurs aberrantes détectées ({n_outliers/len(y)*100:.1f}% des données)"
                else:
                    outlier_info = "Aucune valeur aberrante détectée"
            
            # Get model metrics
            r_squared = model.rsquared
            adj_r_squared = model.rsquared_adj
            p_value = model.f_pvalue
            
            # Analyze data appropriateness for linear regression
            is_linear, appropriateness_message, _, r_squared_log = analyze_regression_appropriateness(X_orig, y)
            
            # Add model recommendation based on data analysis
            model_recommendation = ""
            if not is_linear:
                if r_squared_log > r_squared + 0.1:
                    model_recommendation = "La transformation logarithmique améliore significativement le modèle (R² log: {:.2f} vs R² linéaire: {:.2f})".format(r_squared_log, r_squared)
                elif polynomial_degree >= 2:
                    # Fit a polynomial model to check if it's better
                    poly = PolynomialFeatures(degree=2, include_bias=False)
                    X_poly = poly.fit_transform(X_orig.reshape(-1, 1))
                    X_poly_design = sm.add_constant(X_poly)
                    poly_model = sm.OLS(y, X_poly_design).fit()
                    
                    if poly_model.rsquared > r_squared + 0.1:
                        model_recommendation = "Un modèle polynomial de degré 2 améliore significativement l'ajustement (R² poly: {:.2f} vs R² linéaire: {:.2f})".format(poly_model.rsquared, r_squared)
            
            stats_summary = html.Div([
                html.H6("Résultats de la Régression Linéaire", className="mt-3"),
                dbc.Row([
                    dbc.Col([
                        html.Div([
                            html.P(f"Équation: {equation}", className="mb-2"),
                            html.P([
                                html.Strong("R²: "), 
                                f"{r_squared:.4f} ", 
                                html.Span(f"({r_squared * 100:.1f}%)", className="text-muted")
                            ], className="mb-2"),
                            html.P([
                                html.Strong("R² ajusté: "), 
                                f"{adj_r_squared:.4f}"
                            ], className="mb-2"),
                            html.P([
                                html.Strong("Valeur p: "), 
                                html.Span(f"{p_value:.4f}", 
                                         style={'color': 'green' if p_value < 0.05 else 'orange'})
                            ], className="mb-2"),
                            html.P([
                                html.Strong("Erreur standard: "), 
                                f"{np.sqrt(model.scale):.4f}"
                            ], className="mb-2"),
                        ])
                    ], md=6),
                    dbc.Col([
                        html.Div([
                            html.P(html.Strong("Interprétation:"), className="mb-2"),
                            html.Ul([
                                html.Li(f"Le modèle explique {r_squared * 100:.1f}% de la variance de {dependent_var}"),
                                html.Li(
                                    f"La relation est statistiquement significative (p < 0.05)" if p_value < 0.05 
                                    else f"La relation n'est pas statistiquement significative (p > 0.05)"
                                ),
                                html.Li(f"Pour chaque unité de {independent_var}, {dependent_var} change de {model.params[1]:.2f} unités"),
                                html.Li(outlier_info) if detect_outliers else None,
                                html.Li(appropriateness_message, style={'color': 'orange', 'fontWeight': 'bold'}) if appropriateness_message else None,
                                html.Li(model_recommendation, style={'color': 'blue', 'fontWeight': 'bold'}) if model_recommendation else None
                            ]),
                        ])
                    ], md=6)
                ]),
                html.Hr(),
                html.Div([
                    html.H6("Coefficients du Modèle", className="mt-3"),
                    html.Table(
                        # Header
                        [html.Tr([html.Th(col) for col in ['Variable', 'Coefficient', 'Erreur Std', 'Valeur t', 'Valeur p']])] +
                        # Intercept row
                        [html.Tr([
                            html.Td('Constante'),
                            html.Td(f"{model.params[0]:.4f}"),
                            html.Td(f"{model.bse[0]:.4f}"),
                            html.Td(f"{model.tvalues[0]:.4f}"),
                            html.Td(f"{model.pvalues[0]:.4f}", style={'color': 'green' if model.pvalues[0] < 0.05 else 'orange'})
                        ])] +
                        # Coefficient row
                        [html.Tr([
                            html.Td(independent_var),
                            html.Td(f"{model.params[1]:.4f}"),
                            html.Td(f"{model.bse[1]:.4f}"),
                            html.Td(f"{model.tvalues[1]:.4f}"),
                            html.Td(f"{model.pvalues[1]:.4f}", style={'color': 'green' if model.pvalues[1] < 0.05 else 'orange'})
                        ])],
                        className="table table-striped table-sm"
                    )
                ])
            ])
            
        elif regression_type == 'polynomial':
            # Create polynomial features
            from sklearn.preprocessing import PolynomialFeatures
            poly = PolynomialFeatures(degree=polynomial_degree, include_bias=False)
            
            # Transform features
            X_poly = poly.fit_transform(X_orig.reshape(-1, 1))
            X_sorted_poly = poly.transform(X_sorted.reshape(-1, 1))
            
            # Add constant
            X_poly_design = sm.add_constant(X_poly)
            X_sorted_poly_design = sm.add_constant(X_sorted_poly)
            
            # Fit model
            model = sm.OLS(y, X_poly_design).fit()
            
            # Generate predictions
            y_pred = model.predict(X_sorted_poly_design)
            
            # Get equation (simplified for display)
            equation = f"y = {model.params[0]:.4f}"
            for i in range(1, polynomial_degree + 1):
                if model.params[i] >= 0:
                    equation += f" + {model.params[i]:.4f}x^{i}"
                else:
                    equation += f" - {abs(model.params[i]):.4f}x^{i}"
            
            # Add regression line
            fig.add_trace(go.Scatter(
                x=X_sorted, 
                y=y_pred, 
                mode='lines', 
                name=f'Régression Polynomiale (degré {polynomial_degree})',
                line=dict(color='red', width=3)
            ))
            
            # Add confidence intervals if requested
            if show_confidence_interval:
                # Get prediction intervals
                predictions = model.get_prediction(X_sorted_poly_design)
                conf_int = predictions.conf_int(alpha=0.05)  # 95% confidence interval
                lower = conf_int[:, 0]
                upper = conf_int[:, 1]
                
                # Add confidence intervals
                fig.add_trace(go.Scatter(
                    x=np.concatenate([X_sorted, X_sorted[::-1]]),
                    y=np.concatenate([upper, lower[::-1]]),
                    fill='toself',
                    fillcolor='rgba(255,0,0,0.2)',
                    line=dict(color='rgba(255,0,0,0)'),
                    name="Intervalle de Confiance (95%)",
                    showlegend=True
                ))
            
            # Detect outliers if requested
            outlier_info = ""
            if detect_outliers:
                # Get influence statistics
                influence = model.get_influence()
                studentized_residuals = influence.resid_studentized_internal
                
                # Mark points with absolute studentized residuals > 2 as outliers
                is_outlier = abs(studentized_residuals) > 2
                
                if np.any(is_outlier):
                    # Create a new trace for outliers
                    fig.add_trace(go.Scatter(
                        x=X_orig[is_outlier],
                        y=y[is_outlier],
                        mode='markers',
                        marker=dict(
                            size=12,
                            color='yellow',
                            line=dict(width=2, color='black'),
                            symbol='circle-open'
                        ),
                        name='Valeurs Aberrantes',
                    ))
                    
                    # Count outliers for info
                    n_outliers = np.sum(is_outlier)
                    outlier_info = f"{n_outliers} valeurs aberrantes détectées ({n_outliers/len(y)*100:.1f}% des données)"
                else:
                    outlier_info = "Aucune valeur aberrante détectée"
            
            # Create regression statistics summary
            r_squared = model.rsquared
            adj_r_squared = model.rsquared_adj
            p_value = model.f_pvalue
            
            stats_summary = html.Div([
                html.H6(f"Résultats de la Régression Polynomiale (degré {polynomial_degree})", className="mt-3"),
                dbc.Row([
                    dbc.Col([
                        html.Div([
                            html.P(f"Équation: {equation}", className="mb-2"),
                            html.P([
                                html.Strong("R²: "), 
                                f"{r_squared:.4f} ", 
                                html.Span(f"({r_squared * 100:.1f}%)", className="text-muted")
                            ], className="mb-2"),
                            html.P([
                                html.Strong("R² ajusté: "), 
                                f"{adj_r_squared:.4f}"
                            ], className="mb-2"),
                            html.P([
                                html.Strong("Valeur p: "), 
                                html.Span(f"{p_value:.4f}", 
                                         style={'color': 'green' if p_value < 0.05 else 'orange'})
                            ], className="mb-2"),
                            html.P([
                                html.Strong("Erreur standard: "), 
                                f"{np.sqrt(model.scale):.4f}"
                            ], className="mb-2"),
                        ])
                    ], md=6),
                    dbc.Col([
                        html.Div([
                            html.P(html.Strong("Interprétation:"), className="mb-2"),
                            html.Ul([
                                html.Li(f"Le modèle polynomial explique {r_squared * 100:.1f}% de la variance de {dependent_var}"),
                                html.Li(
                                    f"La relation est statistiquement significative (p < 0.05)" if p_value < 0.05 
                                    else f"La relation n'est pas statistiquement significative (p > 0.05)"
                                ),
                                html.Li(f"La relation entre {dependent_var} et {independent_var} est non-linéaire"),
                                html.Li(outlier_info) if detect_outliers else None
                            ]),
                        ])
                    ], md=6)
                ]),
                html.Hr(),
                html.Div([
                    html.H6("Coefficients du Modèle", className="mt-3"),
                    html.Table(
                        # Header
                        [html.Tr([html.Th(col) for col in ['Terme', 'Coefficient', 'Erreur Std', 'Valeur t', 'Valeur p']])] +
                        # Intercept row
                        [html.Tr([
                            html.Td('Constante'),
                            html.Td(f"{model.params[0]:.4f}"),
                            html.Td(f"{model.bse[0]:.4f}"),
                            html.Td(f"{model.tvalues[0]:.4f}"),
                            html.Td(f"{model.pvalues[0]:.4f}", style={'color': 'green' if model.pvalues[0] < 0.05 else 'orange'})
                        ])] +
                        # Coefficient rows
                        [html.Tr([
                            html.Td(f"{independent_var}^{i}"),
                            html.Td(f"{model.params[i]:.4f}"),
                            html.Td(f"{model.bse[i]:.4f}"),
                            html.Td(f"{model.tvalues[i]:.4f}"),
                            html.Td(f"{model.pvalues[i]:.4f}", style={'color': 'green' if model.pvalues[i] < 0.05 else 'orange'})
                        ]) for i in range(1, polynomial_degree + 1)],
                        className="table table-striped table-sm"
                    )
                ])
            ])
        else:
            return go.Figure(), "Type de régression non supporté"
        
        # Improve figure layout
        fig.update_layout(
            height=500,
            template="plotly_white",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            ),
            margin=dict(l=40, r=40, t=60, b=40)
        )
        
        # Improve axes for better visualization
        fig.update_xaxes(
            showgrid=True, 
            gridwidth=0.5, 
            gridcolor='rgba(0,0,0,0.1)'
        )
        
        fig.update_yaxes(
            showgrid=True, 
            gridwidth=0.5, 
            gridcolor='rgba(0,0,0,0.1)'
        )
        
        # Check if we need log scaling on y-axis (if there's high variance in y values)
        y_range = np.max(y) - np.min(y)
        y_std = np.std(y)
        if y_range > 10 * y_std:
            # Use log scaling for y-axis when there's high variance
            fig.update_yaxes(type="log", title=f"{dependent_var} (échelle logarithmique)")
        
        # Return the figure and statistics summary
        return fig, stats_summary
        
    except Exception as e:
        return go.Figure(), f"Erreur dans l'analyse de régression: {str(e)}"

# Callback for time series analysis
@callback(
    [
        Output("timeseries-plot", "figure"),
        Output("timeseries-stats", "children")
    ],
    [
        Input("time-aggregation-dropdown", "value"),
        Input("timeseries-var-dropdown", "value"),
        Input("filtered-data-store", "data")
    ]
)
def update_timeseries(time_agg, var_name, filtered_data):
    if not filtered_data:
        # Use full dataset if no filtered data
        data_df = df
    else:
        data_df = pd.DataFrame(filtered_data)
        if len(data_df) < 10:  # Need minimum data points
            return go.Figure(), "Pas assez de données pour l'analyse de séries temporelles"
    
    # Ensure date is datetime
    data_df['Date Jour'] = pd.to_datetime(data_df['Date Jour'])
    
    # Create time aggregation
    if time_agg == 'daily':
        ts_data = data_df.groupby('Date Jour')[var_name].sum().reset_index()
        x_col = 'Date Jour'
    elif time_agg == 'weekly':
        # Create week start date
        data_df['Week_Start'] = data_df['Date Jour'] - pd.to_timedelta(data_df['Date Jour'].dt.dayofweek, unit='d')
        ts_data = data_df.groupby('Week_Start')[var_name].sum().reset_index()
        x_col = 'Week_Start'
    else:  # monthly
        data_df['Month_Start'] = pd.to_datetime(data_df['Date Jour'].dt.strftime('%Y-%m-01'))
        ts_data = data_df.groupby('Month_Start')[var_name].sum().reset_index()
        x_col = 'Month_Start'
    
    # Sort by date
    ts_data = ts_data.sort_values(by=x_col)
    
    # Calculate moving average
    ts_data['MA_3'] = ts_data[var_name].rolling(window=3, min_periods=1).mean()
    
    # Create the time series plot
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=ts_data[x_col], 
        y=ts_data[var_name],
        mode='lines+markers',
        name=var_name
    ))
    fig.add_trace(go.Scatter(
        x=ts_data[x_col], 
        y=ts_data['MA_3'],
        mode='lines',
        name='Moyenne Mobile (3 périodes)',
        line=dict(color='red', dash='dot')
    ))
    fig.update_layout(
        title=f"Analyse de Séries Temporelles: {var_name} ({time_agg})",
        xaxis_title="Date",
        yaxis_title=var_name
    )
    
    # Calculate trend
    try:
        X = np.arange(len(ts_data)).reshape(-1, 1)
        y = ts_data[var_name].values
        model = sm.OLS(y, sm.add_constant(X)).fit()
        
        slope = model.params[1]
        trend_direction = "à la hausse" if slope > 0 else "à la baisse" if slope < 0 else "stable"
        
        # Calculate seasonality (simple method)
        if time_agg == 'monthly' and len(ts_data) >= 12:
            # Extract month from date and calculate average by month
            ts_data['Month'] = ts_data[x_col].dt.month
            monthly_avg = ts_data.groupby('Month')[var_name].mean()
            top_month = monthly_avg.idxmax()
            bottom_month = monthly_avg.idxmin()
            
            seasonality_info = html.Div([
                html.P("Analyse de la Saisonnalité:"),
                html.Ul([
                    html.Li(f"Mois le plus élevé: {month_names.get(top_month, top_month)} ({monthly_avg[top_month]:.2f})"),
                    html.Li(f"Mois le plus bas: {month_names.get(bottom_month, bottom_month)} ({monthly_avg[bottom_month]:.2f})")
                ])
            ])
        else:
            seasonality_info = html.P("Pas assez de données pour l'analyse de saisonnalité")
        
        stats_summary = html.Div([
            html.H6("Analyse des Tendances"),
            html.P(f"Tendance générale: {trend_direction}"),
            html.P(f"Pente de la tendance: {slope:.4f} par période"),
            html.P(f"Valeur moyenne: {ts_data[var_name].mean():.2f}"),
            html.P(f"Changement total sur la période: {ts_data[var_name].iloc[-1] - ts_data[var_name].iloc[0]:.2f}"),
            html.Hr(),
            seasonality_info
        ])
        
        return fig, stats_summary
    except Exception as e:
        return fig, f"Erreur dans l'analyse des séries temporelles: {str(e)}"

# Callback for statistical tests
@callback(
    Output("stat-test-results", "children"),
    [
        Input("run-stat-test-btn", "n_clicks"),
        Input("stat-test-dropdown", "value"),
        Input("test-var-dropdown", "value"),
        Input("group-by-dropdown", "value"),
        Input("filtered-data-store", "data")
    ]
)
def run_statistical_test(n_clicks, test_type, test_var, group_by, filtered_data):
    if n_clicks is None:
        return html.Div([
            html.P("Utilisez les options ci-dessus pour configurer votre test statistique, puis cliquez sur 'Exécuter le Test'.", className="text-muted"),
            html.P("Les tests disponibles incluent:", className="mb-2"),
            html.Ul([
                html.Li("Test de Normalité: Vérifie si les données suivent une distribution normale"),
                html.Li("ANOVA: Compare les moyennes entre différents groupes"),
                html.Li("T-Test: Compare les moyennes entre deux groupes")
            ], className="mb-3"),
            html.P("Cliquez sur 'Exécuter le Test' quand vous êtes prêt.", className="font-italic")
        ])
    
    if not filtered_data:
        # Use full dataset if no filtered data
        data_df = df
    else:
        data_df = pd.DataFrame(filtered_data)
    
    if test_type == 'normality':
        # Run Shapiro-Wilk test for normality
        try:
            # Use a sample if data is large
            sample = data_df[test_var].dropna()
            if len(sample) > 5000:
                sample = sample.sample(5000)
            
            if len(sample) < 3:
                return "Pas assez de données pour le test de normalité"
                
            statistic, p_value = stats.shapiro(sample)
            
            return html.Div([
                html.H6("Test de Normalité (Shapiro-Wilk)"),
                html.P(f"Variable testée: {test_var}"),
                html.P(f"Statistique W: {statistic:.4f}"),
                html.P(f"Valeur p: {p_value:.6f}", style={"color": "green" if p_value > 0.05 else "red"}),
                html.P("Interprétation:", className="mt-2"),
                html.P(
                    "La distribution est probablement normale (p > 0.05)." if p_value > 0.05 
                    else "La distribution n'est probablement pas normale (p < 0.05)."
                ),
                dbc.Alert(
                    "Pour l'analyse statistique paramétrique, une distribution normale est préférable. "
                    "Si ce n'est pas le cas, considérez des méthodes non paramétriques ou une transformation des données.",
                    color="info"
                )
            ])
        except Exception as e:
            return f"Erreur lors du test de normalité: {str(e)}"
    
    elif test_type == 'anova':
        # Run one-way ANOVA
        try:
            # Create groups
            groups = {}
            for name, group_df in data_df.groupby(group_by):
                if len(group_df) > 0:
                    groups[name] = group_df[test_var].dropna()
            
            if len(groups) < 2:
                return "Au moins deux groupes sont nécessaires pour ANOVA"
            
            # Run ANOVA
            group_values = list(groups.values())
            f_val, p_val = stats.f_oneway(*group_values)
            
            # Create group statistics
            group_stats = []
            for name, values in groups.items():
                group_stats.append(html.Tr([
                    html.Td(name),
                    html.Td(f"{len(values)}"),
                    html.Td(f"{values.mean():.2f}"),
                    html.Td(f"{values.std():.2f}")
                ]))
            
            return html.Div([
                html.H6(f"Analyse de Variance (ANOVA) - {test_var} par {group_by}"),
                html.Table([
                    html.Thead(html.Tr([
                        html.Th("Groupe"), 
                        html.Th("N"), 
                        html.Th("Moyenne"), 
                        html.Th("Écart Type")
                    ])),
                    html.Tbody(group_stats)
                ], className="table table-striped table-bordered"),
                html.P(f"Statistique F: {f_val:.4f}"),
                html.P(f"Valeur p: {p_val:.6f}", style={"color": "green" if p_val < 0.05 else "red"}),
                html.P("Interprétation:", className="mt-2"),
                html.P(
                    "Il existe une différence significative entre les groupes (p < 0.05)." if p_val < 0.05 
                    else "Il n'y a pas de différence significative entre les groupes (p > 0.05)."
                )
            ])
        except Exception as e:
            return f"Erreur lors de l'ANOVA: {str(e)}"
    
    elif test_type == 't-test':
        # Run t-test for two independent samples
        try:
            # Get unique groups
            unique_groups = data_df[group_by].dropna().unique()
            
            if len(unique_groups) < 2:
                return "Au moins deux groupes sont nécessaires pour le T-test"
            
            # Use the first two groups
            group1 = data_df[data_df[group_by] == unique_groups[0]][test_var].dropna()
            group2 = data_df[data_df[group_by] == unique_groups[1]][test_var].dropna()
            
            if len(group1) < 2 or len(group2) < 2:
                return "Chaque groupe doit avoir au moins deux observations"
            
            # Run t-test
            t_stat, p_val = stats.ttest_ind(group1, group2, equal_var=False)
            
            return html.Div([
                html.H6(f"Test T pour Échantillons Indépendants - {test_var}"),
                html.P(f"Comparaison: {unique_groups[0]} vs {unique_groups[1]}"),
                html.Div([
                    html.Div([
                        html.P(f"Groupe 1: {unique_groups[0]}"),
                        html.P(f"N = {len(group1)}"),
                        html.P(f"Moyenne = {group1.mean():.2f}"),
                        html.P(f"Écart Type = {group1.std():.2f}")
                    ], className="col-md-6"),
                    html.Div([
                        html.P(f"Groupe 2: {unique_groups[1]}"),
                        html.P(f"N = {len(group2)}"),
                        html.P(f"Moyenne = {group2.mean():.2f}"),
                        html.P(f"Écart Type = {group2.std():.2f}")
                    ], className="col-md-6")
                ], className="row"),
                html.P(f"Statistique t: {t_stat:.4f}"),
                html.P(f"Valeur p: {p_val:.6f}", style={"color": "green" if p_val < 0.05 else "red"}),
                html.P("Interprétation:", className="mt-2"),
                html.P(
                    "Il existe une différence significative entre les deux groupes (p < 0.05)." if p_val < 0.05 
                    else "Il n'y a pas de différence significative entre les deux groupes (p > 0.05)."
                )
            ])
        except Exception as e:
            return f"Erreur lors du T-test: {str(e)}"
    
    return "Type de test non supporté"

# Callback to enable/disable polynomial degree slider
@callback(
    Output("polynomial-degree-slider", "disabled"),
    Input("regression-type-dropdown", "value")
)
def toggle_polynomial_slider(regression_type):
    return regression_type != 'polynomial'

# Helper function to analyze data and suggest appropriate model
def analyze_regression_appropriateness(X, y):
    """
    Analyze the data to determine if linear regression is appropriate
    Returns a tuple with (is_linear, message, r_squared_linear, r_squared_log)
    """
    
    # Check sample size
    if len(X) < 30:
        return False, "Échantillon trop petit pour analyse concluante, interpréter avec prudence.", 0, 0
    
    # Check for linearity by comparing linear model vs polynomial model
    X_design = sm.add_constant(X.reshape(-1, 1))
    
    # Fit linear model
    linear_model = sm.OLS(y, X_design).fit()
    r_squared_linear = linear_model.rsquared
    
    # Try log transformation for high variability data
    try:
        # Add small constant to avoid log(0)
        min_y = np.min(y)
        y_adj = y + 1 if min_y <= 0 else y
        
        # Fit linear model on log-transformed data
        log_model = sm.OLS(np.log(y_adj), X_design).fit()
        r_squared_log = log_model.rsquared
        
        # Check residuals for normality
        linear_residuals = linear_model.resid
        _, p_val = shapiro(linear_residuals)
        residuals_normal = p_val > 0.05
        
        message = ""
        if r_squared_linear < 0.2:
            message = "La relation linéaire est très faible. Envisagez un modèle non-linéaire."
        elif not residuals_normal:
            # Check if log model is better when residuals aren't normal
            if r_squared_log > r_squared_linear + 0.1:
                message = "Une transformation logarithmique pourrait améliorer le modèle."
            else:
                message = "Les résidus ne sont pas normalement distribués. Interprétez avec prudence."
        
        is_linear = r_squared_linear > 0.3 and residuals_normal
        return is_linear, message, r_squared_linear, r_squared_log
        
    except Exception as e:
        # If log transform fails, just return linear results
        return r_squared_linear > 0.3, f"Analyse limitée aux modèles linéaires. (Erreur: {str(e)})", r_squared_linear, 0 

# Callback for Tableau de Bord Business KPIs and plots
@callback(
    [
        Output('kpi-total-activations', 'children'),
        Output('kpi-activations-change', 'children'),
        Output('business-trend-chart', 'figure'),
        Output('business-region-chart', 'figure'),
        Output('business-offer-chart', 'figure'),
        Output('business-channel-type-chart', 'figure'),
        Output('business-channel-class-chart', 'figure'),
        Output('business-channel-trend-chart', 'figure'),
        Output('business-segment-chart', 'figure'),
        Output('business-segment-channel-chart', 'figure'),
    ],
    [Input('filtered-data-store', 'data')]
)
def update_business_dashboard(filtered_data):
    if not filtered_data or len(filtered_data) == 0:
        # Empty state for all outputs
        empty_fig = go.Figure()
        empty_fig.update_layout(template='plotly_white', height=300)
        return (
            "0", "",
            empty_fig, empty_fig, empty_fig, empty_fig, empty_fig, empty_fig, empty_fig, empty_fig
        )
    df = pd.DataFrame(filtered_data)
    # KPIs
    total_activations = int(df['Nbr Activation'].sum())
    # Changes: not available without previous period, so show empty
    # Trend chart
    if 'Date Jour' in df:
        df['Date Jour'] = pd.to_datetime(df['Date Jour'], errors='coerce')
        trend = df.groupby(df['Date Jour'].dt.to_period('M'))['Nbr Activation'].sum().reset_index()
        trend['Date'] = trend['Date Jour'].dt.to_timestamp()
        trend_fig = px.line(trend, x='Date', y='Nbr Activation', title="Évolution des Activations", markers=True)
        trend_fig.update_layout(template='plotly_white', height=300)
    else:
        trend_fig = go.Figure()
    # Region chart
    if 'Région' in df:
        region_data = df.groupby('Région')['Nbr Activation'].sum().reset_index().sort_values('Nbr Activation', ascending=False)
        region_fig = px.bar(region_data, x='Région', y='Nbr Activation', title="Activations par Région")
        region_fig.update_layout(template='plotly_white', height=300)
    else:
        region_fig = go.Figure()
    # Offer chart
    if 'Type Offre' in df:
        offer_data = df.groupby('Type Offre')['Nbr Activation'].sum().reset_index().sort_values('Nbr Activation', ascending=False)
        offer_fig = px.bar(offer_data, x='Type Offre', y='Nbr Activation', title="Activations par Type d'Offre")
        offer_fig.update_layout(template='plotly_white', height=300)
    else:
        offer_fig = go.Figure()
    # Channel type chart
    if 'Type Canal' in df:
        channel_type_data = df.groupby('Type Canal')['Nbr Activation'].sum().reset_index().sort_values('Nbr Activation', ascending=False)
        channel_type_fig = px.bar(channel_type_data, x='Type Canal', y='Nbr Activation', title="Performance par Type de Canal")
        channel_type_fig.update_layout(template='plotly_white', height=300)
    else:
        channel_type_fig = go.Figure()
    # Channel class chart
    if 'Classe Canal' in df:
        channel_class_data = df.groupby('Classe Canal')['Nbr Activation'].sum().reset_index().sort_values('Nbr Activation', ascending=False)
        channel_class_fig = px.bar(channel_class_data, x='Classe Canal', y='Nbr Activation', title="Performance par Classe de Canal")
        channel_class_fig.update_layout(template='plotly_white', height=300)
    else:
        channel_class_fig = go.Figure()
    # Channel trend chart
    if 'Date Jour' in df and 'Type Canal' in df:
        df['Date Jour'] = pd.to_datetime(df['Date Jour'], errors='coerce')
        channel_trend = df.groupby([df['Date Jour'].dt.to_period('M'), 'Type Canal'])['Nbr Activation'].sum().reset_index()
        channel_trend['Date'] = channel_trend['Date Jour'].dt.to_timestamp()
        channel_trend_fig = px.line(channel_trend, x='Date', y='Nbr Activation', color='Type Canal', title="Évolution des Canaux dans le Temps")
        channel_trend_fig.update_layout(template='plotly_white', height=300)
    else:
        channel_trend_fig = go.Figure()
    # Segment chart
    if 'Segment Client' in df:
        segment_data = df.groupby('Segment Client')['Nbr Activation'].sum().reset_index().sort_values('Nbr Activation', ascending=False)
        segment_fig = px.bar(segment_data, x='Segment Client', y='Nbr Activation', title="Répartition par Segment Client")
        segment_fig.update_layout(template='plotly_white', height=300)
       # Segment by channel
        if 'Type Canal' in df:
            seg_chan = df.groupby(['Segment Client', 'Type Canal'])['Nbr Activation'].sum().reset_index()
            seg_chan_fig = px.bar(seg_chan, x='Segment Client', y='Nbr Activation', color='Type Canal', barmode='group', title="Analyse des Segments par Canal")
            seg_chan_fig.update_layout(template='plotly_white', height=300)
        else:
            seg_chan_fig = go.Figure()
    else:
        segment_fig = go.Figure()
        seg_chan_fig = go.Figure()
    # Format KPIs
    return (
        f"{total_activations:,}".replace(",", " ") if total_activations else "0",
        "",
        trend_fig,
        region_fig,
        offer_fig,
        channel_type_fig,
        channel_class_fig,
        channel_trend_fig,
        segment_fig,
        seg_chan_fig
    ) 