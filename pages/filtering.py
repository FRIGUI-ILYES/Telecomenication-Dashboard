import dash
from dash import dcc, html, Input, Output, callback, dash_table, State
import dash_bootstrap_components as dbc
import pandas as pd
from utils import get_df_from_store
from theme import COLORS

# Helper to prepare/clean data from a DataFrame
def prepare_filtering_data(df):
    df['Date Jour'] = pd.to_datetime(df['Date Jour'], format='%d/%m/%Y %H:%M', errors='coerce')
    df['Mois'] = df['Date Jour'].dt.month
    df['Année'] = df['Date Jour'].dt.year.astype('Int64')
    df['Nbr Activation'] = pd.to_numeric(df['Nbr Activation'], errors='coerce').fillna(0)
    return df

# Layout function, expects data from dcc.Store (like in kpi_page)
def get_filtering_layout(df):
    regions = [r for r in df['Région'].unique() if pd.notna(r)] if 'Région' in df.columns else []
    offer_types = [t for t in df['Type Offre'].unique() if pd.notna(t)] if 'Type Offre' in df.columns else []
    if 'MAF' not in offer_types:
        offer_types.append('MAF')
    min_date = df['Date Jour'].min() if 'Date Jour' in df.columns else None
    max_date = df['Date Jour'].max() if 'Date Jour' in df.columns else None
    channel_classes = df['Classe Canal'].dropna().unique() if 'Classe Canal' in df.columns else []
    B2B_SEGMENTS = ['Enterprise/SME', 'Entreprise/Soho', 'Enterprise/KeyAccounts', 'Enterprise/Government']
    segments = [s for s in df['Segment Client'].unique() if pd.notna(s)] if 'Segment Client' in df.columns else []
    if 'B2B' not in segments:
        segments.append('B2B')
    channels = [c for c in df['Type Canal'].unique() if pd.notna(c)] if 'Type Canal' in df.columns else []
    offer_groups = [g for g in df['Groupe Offre'].unique() if pd.notna(g)] if 'Groupe Offre' in df.columns else []
    zone_region_options = [
        {'label': 'Grand Tunis', 'value': 'Grand Tunis'},
        {'label': 'Nord', 'value': 'Nord'},
        {'label': 'Sud', 'value': 'Sud'},
        {'label': 'Centre', 'value': 'Centre'},
    ]
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H3("Filtrage Dynamique des Données", className="mb-4 mt-4")
            ])
        ]),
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
                                        id='date-picker-range-filtering',
                                        min_date_allowed=min_date,
                                        max_date_allowed=max_date,
                                        start_date=min_date,
                                        end_date=max_date,
                                        className="w-100 mb-3",
                                        display_format='DD/MM/YYYY',
                                        with_portal=True
                                    ),
                                ], className="date-picker-container"),
                            ], md=4),
                            dbc.Col([
                                html.Label("Type d'Offre"),
                                dcc.Dropdown(
                                    id='offer-type-dropdown-filtering',
                                    options=[{'label': t if t != 'MAF' else "MAF", 'value': t} for t in offer_types],
                                    multi=True,
                                    placeholder="Sélectionner un type d'offre",
                                    className="mb-3 scrollable-dropdown"
                                ),
                            ], md=4),
                            dbc.Col([
                                html.Label("Classe Canal"),
                                dcc.Dropdown(
                                    id='channel-class-dropdown-filtering',
                                    options=[{'label': cc, 'value': cc} for cc in channel_classes],
                                    multi=True,
                                    placeholder="Sélectionner une classe de canal",
                                    className="mb-3 scrollable-dropdown"
                                ),
                            ], md=4),
                        ], className="mb-3"),
                        dbc.Row([
                            dbc.Col([
                                html.Label("Région"),
                                dcc.Dropdown(
                                    id='region-dropdown-filtering',
                                    options=[{'label': r, 'value': r} for r in regions],
                                    multi=True,
                                    placeholder="Sélectionner une région",
                                    className="mb-3 scrollable-dropdown"
                                ),
                            ], md=4),
                            dbc.Col([
                                html.Label("Segment Client"),
                                dcc.Dropdown(
                                    id='segment-dropdown-filtering',
                                    options=[{'label': s if s != 'B2B' else "B2B", 'value': s} for s in segments],
                                    multi=True,
                                    placeholder="Sélectionner un segment client",
                                    className="mb-3 scrollable-dropdown"
                                ),
                            ], md=4),
                            dbc.Col([
                                html.Label("Type de Canal"),
                                dcc.Dropdown(
                                    id='channel-type-dropdown-filtering',
                                    options=[{'label': c, 'value': c} for c in channels],
                                    multi=True,
                                    placeholder="Sélectionner un type de canal",
                                    className="mb-3 scrollable-dropdown"
                                ),
                            ], md=4),
                        ], className="mb-3"),
                        dbc.Row([
                            dbc.Col([
                                html.Label("Groupe Offre"),
                                dcc.Dropdown(
                                    id='offer-group-dropdown-filtering',
                                    options=[{'label': g, 'value': g} for g in offer_groups],
                                    multi=True,
                                    placeholder="Sélectionner un groupe d'offre",
                                    className="mb-3 scrollable-dropdown"
                                ),
                            ], md=6),
                            dbc.Col([
                                html.Label("Zone de Region"),
                                dcc.Dropdown(
                                    id='zone-region-dropdown-filtering',
                                    options=zone_region_options,
                                    multi=True,
                                    placeholder="Sélectionner une zone de région",
                                    className="mb-3 scrollable-dropdown"
                                ),
                            ], md=6),
                        ], className="mb-3"),
                        dbc.Row([
                            dbc.Col([
                                dbc.Button("Appliquer", color="primary", id="apply-filters-filtering-btn", className="me-2"),
                                dbc.Button("Réinitialiser", color="secondary", id="reset-filters-filtering-btn"),
                            ], className="d-flex justify-content-end")
                        ]),
                    ], className="scrollable-filters p-3"),
                ], class_name="mb-4 filter-section"),
            ]),
        ]),
        # All plots below the filter card
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations par Type d'Offre", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='filter-activations-by-offer-type')
                    ])
                ], className="mb-4"),
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations par Région", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='filter-activations-by-region')
                    ])
                ], className="mb-4"),
            ], md=6),
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Tendance Mensuelle des Activations", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='filter-monthly-trend')
                    ])
                ], className="mb-4"),
            ], md=12),
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Répartition par Canal", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='filter-activations-by-channel')
                    ])
                ], className="mb-4"),
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Répartition par Segment Client", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='filter-activations-by-segment')
                    ])
                ], className="mb-4"),
            ], md=6),
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations par Année", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='filter-activations-by-year')
                    ])
                ], className="mb-4"),
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Taux d’activation par Segment Client", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='filter-activation-rate-by-segment')
                    ])
                ], className="mb-4"),
            ], md=6),
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Top 10 Régions par Activations", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='filter-top10-region')
                    ])
                ], className="mb-4"),
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations par Mois et Type d’Offre", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='filter-activations-month-offer')
                    ])
                ], className="mb-4"),
            ], md=6),
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations par Classe Canal", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='filter-activations-by-channel-class')
                    ])
                ], className="mb-4"),
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations par Segment et Année", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='filter-activations-segment-year')
                    ])
                ], className="mb-4"),
            ], md=6),
        ]),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Répartition par Type de Canal", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='filter-activations-by-channel-type')
                    ])
                ], className="mb-4"),
            ], md=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Activations par Mois et Segment", className="bg-light"),
                    dbc.CardBody([
                        dcc.Graph(id='filter-activations-month-segment')
                    ])
                ], className="mb-4"),
            ], md=6),
        ]),
        dbc.Row([
            dbc.Col([
                html.Hr(),
                html.P("© 2023 Tunisie Telecom - Filtrage des Données", className="text-center text-muted")
            ])
        ])
    ], fluid=True)

# Callback to update filtered data table dynamically from uploaded data
@callback(
    [Output('filtered-data-table', 'data'),
     Output('filtered-data-table', 'columns')],
    [Input('date-picker-range-filtering', 'start_date'),
     Input('date-picker-range-filtering', 'end_date'),
     Input('offer-type-dropdown-filtering', 'value'),
     Input('channel-class-dropdown-filtering', 'value'),
     Input('region-dropdown-filtering', 'value'),
     Input('segment-dropdown-filtering', 'value'),
     Input('channel-type-dropdown-filtering', 'value'),
     Input('offer-group-dropdown-filtering', 'value'),
     Input('zone-region-dropdown-filtering', 'value'),
     Input('apply-filters-filtering-btn', 'n_clicks'),
     Input('data-store', 'data')],
    prevent_initial_call=False
)
def update_filtered_table(start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions, _, data):
    # This callback is now obsolete (table removed)
    return [], []

# --- PLOT CALLBACKS ---
from dash.dependencies import ALL
import plotly.express as px

def filter_dataframe(data, start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions):
    df = get_df_from_store(data)
    if df is None or df.empty:
        return pd.DataFrame()
    df = prepare_filtering_data(df)
    if start_date and end_date:
        mask = (df['Date Jour'] >= pd.to_datetime(start_date)) & (df['Date Jour'] <= pd.to_datetime(end_date))
        df = df.loc[mask]
    # --- MAF LOGIC ---
    if selected_offer_types:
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
        df = df[df['Type Offre'].isin(offer_types_expanded)]
        # Group as MAF for display
        if 'MAF' in selected_offer_types:
            df.loc[
                df['Type Offre'].str.lower().str.contains('hybride') |
                df['Type Offre'].str.lower().str.contains('postpay'),
                'Type Offre'] = 'MAF'
    if selected_channel_classes:
        df = df[df['Classe Canal'].isin(selected_channel_classes)]
    if selected_regions:
        df = df[df['Région'].isin(selected_regions)]
    # --- B2B LOGIC ---
    if selected_segments:
        b2b_segments = ['Enterprise/SME', 'Entreprise/Soho', 'Enterprise/KeyAccounts', 'Enterprise/Government']
        segments_expanded = []
        for s in selected_segments:
            if s == 'B2B':
                segments_expanded.extend(b2b_segments)
            else:
                segments_expanded.append(s)
        df = df[df['Segment Client'].isin(segments_expanded)]
        # Group as B2B for display
        if 'B2B' in selected_segments:
            df.loc[df['Segment Client'].isin(b2b_segments), 'Segment Client'] = 'B2B'
    if selected_channel_types:
        df = df[df['Type Canal'].isin(selected_channel_types)]
    if selected_offer_groups:
        df = df[df['Groupe Offre'].isin(selected_offer_groups)]
    # Zone de Region filter (map to regions)
    if selected_zone_regions:
        zone_region_map = {
            'Grand Tunis': ['Tunis', 'Ben Arous', 'Ariana', 'Mannouba'],
            'Nord': ['Benzart', 'Jendouba', 'Beja', 'Zaghouane', 'Nabeul', 'Seliana', 'Kef'],
            'Sud': ['Sfax', 'Mednine', 'Gabes', 'Gbelli', 'Touzer', 'Gafsa', 'Tataouine'],
            'Centre': ['Monastir', 'Sousse', 'Mahdia', 'Kasserine', 'Kairouan', 'Sidi Bouzid'],
        }
        allowed_regions = []
        for z in selected_zone_regions:
            allowed_regions.extend(zone_region_map.get(z, []))
        df = df[df['Région'].isin(allowed_regions)]
    return df

# Activations par Type d'Offre
@callback(
    Output('filter-activations-by-offer-type', 'figure'),
    [Input('date-picker-range-filtering', 'start_date'),
     Input('date-picker-range-filtering', 'end_date'),
     Input('offer-type-dropdown-filtering', 'value'),
     Input('channel-class-dropdown-filtering', 'value'),
     Input('region-dropdown-filtering', 'value'),
     Input('segment-dropdown-filtering', 'value'),
     Input('channel-type-dropdown-filtering', 'value'),
     Input('offer-group-dropdown-filtering', 'value'),
     Input('zone-region-dropdown-filtering', 'value'),
     Input('data-store', 'data')]
)
def update_plot_offer_type(start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions, data):
    df = filter_dataframe(data, start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions)
    if df.empty or 'Type Offre' not in df.columns:
        return px.bar(title="Aucune donnée")
    grouped = df.groupby('Type Offre', as_index=False).agg({'Nbr Activation': 'sum'})
    # Add MAF value if not present (sum of Mobile Hybride and Mobile Postpayé)
    if not grouped.empty:
        mask_maf = grouped['Type Offre'].str.lower().str.contains('hybride') | grouped['Type Offre'].str.lower().str.contains('postpay')
        maf_value = grouped.loc[mask_maf, 'Nbr Activation'].sum()
        if maf_value > 0:
            grouped = grouped[~mask_maf]
            grouped = pd.concat([grouped, pd.DataFrame({'Type Offre': ['MAF'], 'Nbr Activation': [maf_value]})], ignore_index=True)
    if grouped.empty:
        return px.bar(title="Aucune donnée")
    fig = px.bar(grouped, x='Type Offre', y='Nbr Activation', title="Activations par Type d'Offre")
    return fig

# Activations par Région
@callback(
    Output('filter-activations-by-region', 'figure'),
    [Input('date-picker-range-filtering', 'start_date'),
     Input('date-picker-range-filtering', 'end_date'),
     Input('offer-type-dropdown-filtering', 'value'),
     Input('channel-class-dropdown-filtering', 'value'),
     Input('region-dropdown-filtering', 'value'),
     Input('segment-dropdown-filtering', 'value'),
     Input('channel-type-dropdown-filtering', 'value'),
     Input('offer-group-dropdown-filtering', 'value'),
     Input('zone-region-dropdown-filtering', 'value'),
     Input('data-store', 'data')]
)
def update_plot_region(start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions, data):
    df = filter_dataframe(data, start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions)
    # Clean and validate data
    if df.empty or 'Région' not in df.columns:
        return px.bar(title="Aucune donnée")
    df = df[df['Région'].notna() & (df['Région'].astype(str).str.strip() != '')]
    if df.empty:
        return px.bar(title="Aucune donnée")
    grouped = df.groupby('Région', as_index=False).agg({'Nbr Activation': 'sum'})
    if grouped.empty:
        return px.bar(title="Aucune donnée")
    fig = px.bar(grouped, x='Région', y='Nbr Activation', title="Activations par Région")
    return fig

# Tendance Mensuelle des Activations
@callback(
    Output('filter-monthly-trend', 'figure'),
    [Input('date-picker-range-filtering', 'start_date'),
     Input('date-picker-range-filtering', 'end_date'),
     Input('offer-type-dropdown-filtering', 'value'),
     Input('channel-class-dropdown-filtering', 'value'),
     Input('region-dropdown-filtering', 'value'),
     Input('segment-dropdown-filtering', 'value'),
     Input('channel-type-dropdown-filtering', 'value'),
     Input('offer-group-dropdown-filtering', 'value'),
     Input('zone-region-dropdown-filtering', 'value'),
     Input('data-store', 'data')]
)
def update_plot_monthly_trend(start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions, data):
    df = filter_dataframe(data, start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions)
    if df.empty:
        return px.line(title="Aucune donnée")
    df['Mois'] = df['Date Jour'].dt.to_period('M').astype(str)
    fig = px.line(df.groupby('Mois', as_index=False).agg({'Nbr Activation': 'sum'}), x='Mois', y='Nbr Activation', title="Tendance Mensuelle des Activations")
    return fig

# Répartition par Canal
@callback(
    Output('filter-activations-by-channel', 'figure'),
    [Input('date-picker-range-filtering', 'start_date'),
     Input('date-picker-range-filtering', 'end_date'),
     Input('offer-type-dropdown-filtering', 'value'),
     Input('channel-class-dropdown-filtering', 'value'),
     Input('region-dropdown-filtering', 'value'),
     Input('segment-dropdown-filtering', 'value'),
     Input('channel-type-dropdown-filtering', 'value'),
     Input('offer-group-dropdown-filtering', 'value'),
     Input('zone-region-dropdown-filtering', 'value'),
     Input('data-store', 'data')]
)
def update_plot_channel(start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions, data):
    df = filter_dataframe(data, start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions)
    if df.empty:
        return px.pie(title="Aucune donnée")
    fig = px.pie(df, names='Type Canal', values='Nbr Activation', title="Répartition par Canal")
    return fig

# Répartition par Segment Client
@callback(
    Output('filter-activations-by-segment', 'figure'),
    [Input('date-picker-range-filtering', 'start_date'),
     Input('date-picker-range-filtering', 'end_date'),
     Input('offer-type-dropdown-filtering', 'value'),
     Input('channel-class-dropdown-filtering', 'value'),
     Input('region-dropdown-filtering', 'value'),
     Input('segment-dropdown-filtering', 'value'),
     Input('channel-type-dropdown-filtering', 'value'),
     Input('offer-group-dropdown-filtering', 'value'),
     Input('zone-region-dropdown-filtering', 'value'),
     Input('data-store', 'data')]
)
def update_plot_segment(start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions, data):
    df = filter_dataframe(data, start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions)
    if df.empty or 'Segment Client' not in df.columns:
        return px.pie(title="Aucune donnée")
    grouped = df.groupby('Segment Client', as_index=False).agg({'Nbr Activation': 'sum'})
    # Add B2B value if not present (sum of B2B segments)
    b2b_segments = ['Enterprise/SME', 'Entreprise/Soho', 'Enterprise/KeyAccounts', 'Enterprise/Government']
    mask_b2b = grouped['Segment Client'].isin(b2b_segments)
    b2b_value = grouped.loc[mask_b2b, 'Nbr Activation'].sum()
    if b2b_value > 0:
        grouped = grouped[~mask_b2b]
        grouped = pd.concat([grouped, pd.DataFrame({'Segment Client': ['B2B'], 'Nbr Activation': [b2b_value]})], ignore_index=True)
    if grouped.empty:
        return px.pie(title="Aucune donnée")
    fig = px.pie(grouped, names='Segment Client', values='Nbr Activation', title="Répartition par Segment Client")
    return fig

# --- NEW PLOTS ---
# Activations par Année
@callback(
    Output('filter-activations-by-year', 'figure'),
    [Input('date-picker-range-filtering', 'start_date'),
     Input('date-picker-range-filtering', 'end_date'),
     Input('offer-type-dropdown-filtering', 'value'),
     Input('channel-class-dropdown-filtering', 'value'),
     Input('region-dropdown-filtering', 'value'),
     Input('segment-dropdown-filtering', 'value'),
     Input('channel-type-dropdown-filtering', 'value'),
     Input('offer-group-dropdown-filtering', 'value'),
     Input('zone-region-dropdown-filtering', 'value'),
     Input('data-store', 'data')]
)
def update_plot_year(start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions, data):
    df = filter_dataframe(data, start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions)
    if df.empty or 'Année' not in df.columns:
        return px.bar(title="Aucune donnée")
    # Remove any rows where Année is not an integer (e.g., 2022.2)
    df = df[df['Année'].apply(lambda x: isinstance(x, (int, float)) and float(x).is_integer())]
    df['Année'] = df['Année'].astype(int)
    grouped = df.groupby('Année', as_index=False).agg({'Nbr Activation': 'sum'})
    if grouped.empty:
        return px.bar(title="Aucune donnée")
    fig = px.bar(grouped, x='Année', y='Nbr Activation', title="Activations par Année")
    fig.update_xaxes(type='category')
    return fig


# Taux d’activation par Segment Client
@callback(
    Output('filter-activation-rate-by-segment', 'figure'),
    [Input('date-picker-range-filtering', 'start_date'),
     Input('date-picker-range-filtering', 'end_date'),
     Input('offer-type-dropdown-filtering', 'value'),
     Input('channel-class-dropdown-filtering', 'value'),
     Input('region-dropdown-filtering', 'value'),
     Input('segment-dropdown-filtering', 'value'),
     Input('channel-type-dropdown-filtering', 'value'),
     Input('offer-group-dropdown-filtering', 'value'),
     Input('zone-region-dropdown-filtering', 'value'),
     Input('data-store', 'data')]
)
def update_plot_activation_rate_segment(start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions, data):
    df = filter_dataframe(data, start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions)
    if df.empty or 'Segment Client' not in df.columns:
        return px.bar(title="Aucune donnée")
    grouped = df.groupby('Segment Client', as_index=False).agg({'Nbr Activation': 'sum'})
    # Add B2B value if not present (sum of B2B segments)
    b2b_segments = ['Enterprise/SME', 'Entreprise/Soho', 'Enterprise/KeyAccounts', 'Enterprise/Government']
    mask_b2b = grouped['Segment Client'].isin(b2b_segments)
    b2b_value = grouped.loc[mask_b2b, 'Nbr Activation'].sum()
    if b2b_value > 0:
        grouped = grouped[~mask_b2b]
        grouped = pd.concat([grouped, pd.DataFrame({'Segment Client': ['B2B'], 'Nbr Activation': [b2b_value]})], ignore_index=True)
    total = grouped['Nbr Activation'].sum()
    if total == 0 or grouped.empty:
        return px.bar(title="Aucune donnée")
    grouped['Taux Activation (%)'] = (grouped['Nbr Activation'] / total * 100).round(2)
    grouped = grouped.sort_values('Taux Activation (%)', ascending=True)
    fig = px.bar(
        grouped,
        x='Taux Activation (%)',
        y='Segment Client',
        orientation='h',
        text='Taux Activation (%)',
        title="Taux d’activation par Segment Client",
        color='Segment Client',
        color_discrete_sequence=[COLORS['primary'], COLORS['secondary'], COLORS['accent'], COLORS['success'], COLORS['info']]
    )
    fig.update_traces(
        texttemplate='%{x:.2f}%',
        textposition='outside',
        marker_line_color=COLORS['border'],
        marker_line_width=1.5,
        textfont=dict(color=COLORS['text'], size=16)
    )
    fig.update_layout(
        showlegend=False,
        margin=dict(t=60, b=20, l=20, r=20),
        height=350,
        font=dict(size=16, color=COLORS['text']),
        plot_bgcolor=COLORS['background'],
        paper_bgcolor=COLORS['background'],
        xaxis_title='Taux d’activation (%)',
        yaxis_title='Segment Client',
        xaxis=dict(color=COLORS['text'], gridcolor=COLORS['border']),
        yaxis=dict(color=COLORS['text'], gridcolor=COLORS['border']),
        title_font=dict(color=COLORS['text'], size=20),
    )
    return fig

# Top 10 Régions par Activations
@callback(
    Output('filter-top10-region', 'figure'),
    [Input('date-picker-range-filtering', 'start_date'),
     Input('date-picker-range-filtering', 'end_date'),
     Input('offer-type-dropdown-filtering', 'value'),
     Input('channel-class-dropdown-filtering', 'value'),
     Input('region-dropdown-filtering', 'value'),
     Input('segment-dropdown-filtering', 'value'),
     Input('channel-type-dropdown-filtering', 'value'),
     Input('offer-group-dropdown-filtering', 'value'),
     Input('zone-region-dropdown-filtering', 'value'),
     Input('data-store', 'data')]
)
def update_plot_top10_region(start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions, data):
    df = filter_dataframe(data, start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions)
    if df.empty or 'Région' not in df.columns:
        return px.bar(title="Aucune donnée")
    grouped = df.groupby('Région', as_index=False).agg({'Nbr Activation': 'sum'}).sort_values('Nbr Activation', ascending=False).head(10)
    if grouped.empty:
        return px.bar(title="Aucune donnée")
    fig = px.bar(grouped, x='Nbr Activation', y='Région', orientation='h', title="Top 10 Régions par Activations")
    return fig

# Activations par Mois et Type d’Offre
@callback(
    Output('filter-activations-month-offer', 'figure'),
    [Input('date-picker-range-filtering', 'start_date'),
     Input('date-picker-range-filtering', 'end_date'),
     Input('offer-type-dropdown-filtering', 'value'),
     Input('channel-class-dropdown-filtering', 'value'),
     Input('region-dropdown-filtering', 'value'),
     Input('segment-dropdown-filtering', 'value'),
     Input('channel-type-dropdown-filtering', 'value'),
     Input('offer-group-dropdown-filtering', 'value'),
     Input('zone-region-dropdown-filtering', 'value'),
     Input('data-store', 'data')]
)
def update_plot_month_offer(start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions, data):
    df = filter_dataframe(data, start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions)
    if df.empty or 'Type Offre' not in df.columns or 'Date Jour' not in df.columns:
        return px.bar(title="Aucune donnée")
    df['Mois'] = df['Date Jour'].dt.to_period('M').astype(str)
    grouped = df.groupby(['Mois', 'Type Offre'], as_index=False).agg({'Nbr Activation': 'sum'})
    # Add MAF value for each month (sum of Mobile Hybride and Mobile Postpayé)
    if not grouped.empty:
        # Find all months
        all_months = grouped['Mois'].unique()
        maf_rows = []
        for m in all_months:
            mask_maf = (grouped['Mois'] == m) & (grouped['Type Offre'].str.lower().str.contains('hybride') | grouped['Type Offre'].str.lower().str.contains('postpay'))
            maf_value = grouped.loc[mask_maf, 'Nbr Activation'].sum()
            if maf_value > 0:
                maf_rows.append({'Mois': m, 'Type Offre': 'MAF', 'Nbr Activation': maf_value})
        # Remove original hybride/postpay rows for those months
        mask_remove = grouped['Type Offre'].str.lower().str.contains('hybride') | grouped['Type Offre'].str.lower().str.contains('postpay')
        grouped = grouped[~mask_remove]
        if maf_rows:
            grouped = pd.concat([grouped, pd.DataFrame(maf_rows)], ignore_index=True)
    if grouped.empty:
        return px.bar(title="Aucune donnée")
    fig = px.bar(grouped, x='Mois', y='Nbr Activation', color='Type Offre', barmode='group', title="Activations par Mois et Type d’Offre")
    return fig

# Activations par Classe Canal
@callback(
    Output('filter-activations-by-channel-class', 'figure'),
    [Input('date-picker-range-filtering', 'start_date'),
     Input('date-picker-range-filtering', 'end_date'),
     Input('offer-type-dropdown-filtering', 'value'),
     Input('channel-class-dropdown-filtering', 'value'),
     Input('region-dropdown-filtering', 'value'),
     Input('segment-dropdown-filtering', 'value'),
     Input('channel-type-dropdown-filtering', 'value'),
     Input('offer-group-dropdown-filtering', 'value'),
     Input('zone-region-dropdown-filtering', 'value'),
     Input('data-store', 'data')]
)
def update_plot_channel_class(start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions, data):
    df = filter_dataframe(data, start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions)
    if df.empty or 'Classe Canal' not in df.columns:
        return px.bar(title="Aucune donnée")
    grouped = df.groupby('Classe Canal', as_index=False).agg({'Nbr Activation': 'sum'})
    if grouped.empty:
        return px.bar(title="Aucune donnée")
    fig = px.bar(grouped, x='Classe Canal', y='Nbr Activation', title="Activations par Classe Canal")
    return fig

# Activations par Segment et Année
@callback(
    Output('filter-activations-segment-year', 'figure'),
    [Input('date-picker-range-filtering', 'start_date'),
     Input('date-picker-range-filtering', 'end_date'),
     Input('offer-type-dropdown-filtering', 'value'),
     Input('channel-class-dropdown-filtering', 'value'),
     Input('region-dropdown-filtering', 'value'),
     Input('segment-dropdown-filtering', 'value'),
     Input('channel-type-dropdown-filtering', 'value'),
     Input('offer-group-dropdown-filtering', 'value'),
     Input('zone-region-dropdown-filtering', 'value'),
     Input('data-store', 'data')]
)
def update_plot_segment_year(start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions, data):
    df = filter_dataframe(data, start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions)
    if df.empty or 'Segment Client' not in df.columns or 'Année' not in df.columns:
        return px.bar(title="Aucune donnée")
    grouped = df.groupby(['Année', 'Segment Client'], as_index=False).agg({'Nbr Activation': 'sum'})
    # Add B2B value for each year (sum of B2B segments)
    b2b_segments = ['Enterprise/SME', 'Entreprise/Soho', 'Enterprise/KeyAccounts', 'Enterprise/Government']
    all_years = grouped['Année'].unique()
    b2b_rows = []
    for y in all_years:
        mask_b2b = (grouped['Année'] == y) & (grouped['Segment Client'].isin(b2b_segments))
        b2b_value = grouped.loc[mask_b2b, 'Nbr Activation'].sum()
        if b2b_value > 0:
            b2b_rows.append({'Année': y, 'Segment Client': 'B2B', 'Nbr Activation': b2b_value})
    mask_remove = grouped['Segment Client'].isin(b2b_segments)
    grouped = grouped[~mask_remove]
    if b2b_rows:
        grouped = pd.concat([grouped, pd.DataFrame(b2b_rows)], ignore_index=True)
    if grouped.empty:
        return px.bar(title="Aucune donnée")
    fig = px.bar(grouped, x='Année', y='Nbr Activation', color='Segment Client', barmode='group', title="Activations par Segment et Année")
    return fig

# Répartition par Type de Canal
@callback(
    Output('filter-activations-by-channel-type', 'figure'),
    [Input('date-picker-range-filtering', 'start_date'),
     Input('date-picker-range-filtering', 'end_date'),
     Input('offer-type-dropdown-filtering', 'value'),
     Input('channel-class-dropdown-filtering', 'value'),
     Input('region-dropdown-filtering', 'value'),
     Input('segment-dropdown-filtering', 'value'),
     Input('channel-type-dropdown-filtering', 'value'),
     Input('offer-group-dropdown-filtering', 'value'),
     Input('zone-region-dropdown-filtering', 'value'),
     Input('data-store', 'data')]
)
def update_plot_channel_type(start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions, data):
    df = filter_dataframe(data, start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions)
    if df.empty or 'Type Canal' not in df.columns:
        return px.pie(title="Aucune donnée")
    grouped = df.groupby('Type Canal', as_index=False).agg({'Nbr Activation': 'sum'})
    if grouped.empty:
        return px.pie(title="Aucune donnée")
    fig = px.pie(grouped, names='Type Canal', values='Nbr Activation', title="Répartition par Type de Canal")
    return fig

# Activations par Mois et Segment
@callback(
    Output('filter-activations-month-segment', 'figure'),
    [Input('date-picker-range-filtering', 'start_date'),
     Input('date-picker-range-filtering', 'end_date'),
     Input('offer-type-dropdown-filtering', 'value'),
     Input('channel-class-dropdown-filtering', 'value'),
     Input('region-dropdown-filtering', 'value'),
     Input('segment-dropdown-filtering', 'value'),
     Input('channel-type-dropdown-filtering', 'value'),
     Input('offer-group-dropdown-filtering', 'value'),
     Input('zone-region-dropdown-filtering', 'value'),
     Input('data-store', 'data')]
)
def update_plot_month_segment(start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions, data):
    df = filter_dataframe(data, start_date, end_date, selected_offer_types, selected_channel_classes, selected_regions, selected_segments, selected_channel_types, selected_offer_groups, selected_zone_regions)
    if df.empty or 'Segment Client' not in df.columns or 'Date Jour' not in df.columns:
        return px.bar(title="Aucune donnée")
    df['Mois'] = df['Date Jour'].dt.to_period('M').astype(str)
    grouped = df.groupby(['Mois', 'Segment Client'], as_index=False).agg({'Nbr Activation': 'sum'})
    # Add B2B value for each month (sum of B2B segments)
    b2b_segments = ['Enterprise/SME', 'Entreprise/Soho', 'Enterprise/KeyAccounts', 'Enterprise/Government']
    all_months = grouped['Mois'].unique()
    b2b_rows = []
    for m in all_months:
        mask_b2b = (grouped['Mois'] == m) & (grouped['Segment Client'].isin(b2b_segments))
        b2b_value = grouped.loc[mask_b2b, 'Nbr Activation'].sum()
        if b2b_value > 0:
            b2b_rows.append({'Mois': m, 'Segment Client': 'B2B', 'Nbr Activation': b2b_value})
    mask_remove = grouped['Segment Client'].isin(b2b_segments)
    grouped = grouped[~mask_remove]
    if b2b_rows:
        grouped = pd.concat([grouped, pd.DataFrame(b2b_rows)], ignore_index=True)
    if grouped.empty:
        return px.bar(title="Aucune donnée")
    fig = px.bar(grouped, x='Mois', y='Nbr Activation', color='Segment Client', barmode='group', title="Activations par Mois et Segment")
    return fig

# Callback to reset filters
def get_default_filter_values(df):
    min_date = df['Date Jour'].min() if 'Date Jour' in df.columns else None
    max_date = df['Date Jour'].max() if 'Date Jour' in df.columns else None
    return min_date, max_date, [], [], [], [], [], []

@callback(
    [Output('date-picker-range-filtering', 'start_date'),
     Output('date-picker-range-filtering', 'end_date'),
     Output('offer-type-dropdown-filtering', 'value'),
     Output('channel-class-dropdown-filtering', 'value'),
     Output('region-dropdown-filtering', 'value'),
     Output('segment-dropdown-filtering', 'value'),
     Output('channel-type-dropdown-filtering', 'value'),
     Output('offer-group-dropdown-filtering', 'value'),
     Output('zone-region-dropdown-filtering', 'value')],
    [Input('reset-filters-filtering-btn', 'n_clicks'),
     Input('data-store', 'data')],
    prevent_initial_call=True
)
def reset_filters(_, data):
    df = get_df_from_store(data)
    if df is None or df.empty:
        return None, None, [], [], [], [], [], [], []
    return get_default_filter_values(df)