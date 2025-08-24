import dash
from dash import dcc, html, Input, Output, State, ctx, clientside_callback
import dash_bootstrap_components as dbc
import pandas as pd
from dash.exceptions import PreventUpdate
import os
from flask import Flask
from utils import get_df_from_store, prepare_df, create_themed_figure, configure_plotly_theme
from pages import kpi_page, monthly_analysis, filtering, reports, import_csv
from theme import COLORS, TYPOGRAPHY, SIZING, PLOTLY_THEME, apply_theme_to_figure
import plotly.graph_objects as go
import plotly.express as px

# Configure Plotly theme
configure_plotly_theme()

# Load the dataset
df = pd.read_csv('data/empty_data.csv', sep=';')

# Define a custom theme with Tunisie Telecom corporate colors
TUNISIE_TELECOM_COLORS = COLORS

# App initialization
server = Flask(__name__)
app = dash.Dash(
    __name__,
    server=server,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP, 
        'https://use.fontawesome.com/releases/v5.15.4/css/all.css',
        'https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&family=Inter:wght@300;400;500;600;700&display=swap',
        'https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css',
        '/assets/custom.css'
    ],
    suppress_callback_exceptions=True,
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"}
    ]
)

app.title = "Tunisie Telecom Dashboard"

# Define sidebar
sidebar = html.Div(
    [
        html.Div(
            [
                html.Img(src="/assets/logo.svg", className="sidebar-logo"),
                html.H4("Tunisie Telecom", className="sidebar-title"),
            ],
            className="sidebar-header",
        ),
        html.Hr(className="opacity-20"),
        dbc.Nav(
            [
                dbc.NavLink(
                    [html.I(className="fas fa-file-import me-2 text-light"), html.Span("Importer CSV", className="text-light")],
                    href="/import-csv",
                    id="import-csv-link",
                    active="exact",
                    className="nav-link-item custom-nav-link",
                ),
                dbc.NavLink(
                    [html.I(className="fas fa-tachometer-alt me-2 text-light"), html.Span("KPIs", className="text-light")],
                    href="/",
                    id="kpis-link",
                    active="exact",
                    className="nav-link-item custom-nav-link",
                ),
                dbc.NavLink(
                    [html.I(className="fas fa-chart-line me-2 text-light"), html.Span("Analyse Mensuelle", className="text-light")],
                    href="/monthly",
                    id="monthly-link",
                    active="exact",
                    className="nav-link-item custom-nav-link",
                ),
                # Removed objectives nav link
                dbc.NavLink(
                    [html.I(className="fas fa-filter me-2 text-light"), html.Span("Filtrage", className="text-light")],
                    href="/filtering",
                    id="filtering-link",
                    active="exact",
                    className="nav-link-item custom-nav-link",
                ),
                dbc.NavLink(
                    [html.I(className="fas fa-file-alt me-2 text-light"), html.Span("Rapports", className="text-light")],
                    href="/reports",
                    id="reports-link",
                    active="exact",
                    className="nav-link-item custom-nav-link",
                ),
            ],
            vertical=True,
            pills=True,
            className="sidebar-nav",
        ),
        html.Div(
            [
                html.P("© 2023 Tunisie Telecom", className="text-center text-xs opacity-70"),
                html.Div(
                    [],
                    className="flex justify-center space-x-3 mt-2"
                )
            ],
            className="sidebar-footer",
        ),
    ],
    className="sidebar",
    id="sidebar",
)

# Define content layout
content = html.Div(id="page-content", className="content")

# Define header
header = html.Div(
    [
        html.Div(
            [
                html.Button(
                    html.I(className="fas fa-bars"),
                    id="sidebar-toggle",
                    className="sidebar-toggle-btn",
                ),
                html.H4("Dashboard", id="page-title", className="page-title"),
            ],
            className="header-left",
        ),
        html.Div(
            [
                html.Div([
                    html.Button(
                        html.I(className="fas fa-search"),
                        id="search-toggle",
                        className="header-icon-btn",
                    ),
                    html.Button(
                        html.I(className="fas fa-bell"),
                        id="notifications-toggle",
                        className="header-icon-btn",
                        n_clicks=0,
                    ),
                    html.Span("3", className="notification-badge"),
                ], className="flex items-center mr-4"),
                dbc.DropdownMenu(
                    [
                        dbc.DropdownMenuItem([html.I(className="fas fa-user mr-2"), "Profil"], href="#"),
                        dbc.DropdownMenuItem([html.I(className="fas fa-cog mr-2"), "Paramètres"], href="#"),
                        dbc.DropdownMenuItem(divider=True),
                        dbc.DropdownMenuItem([html.I(className="fas fa-sign-out-alt mr-2"), "Déconnexion"], href="#"),
                    ],
                    label=html.Span([
                        html.I(className="fas fa-user-circle me-2"),
                        "Admin"
                    ], style={"backgroundColor": COLORS['secondary'], "color": "white", "padding": "2px 8px", "borderRadius": "4px"}),
                    className="user-menu",
                ),
            ],
            className="header-right",
        ),
    ],
    className="header",
)

# Store the dataframe in a dcc.Store for dynamic updates
# Define App Layout
app.layout = html.Div(
    [
        dcc.Store(id="data-store", data=df.to_dict("records")),
        dcc.Store(id="sidebar-state", data={"collapsed": False}),
        dcc.Location(id="url", refresh=False),
        # Add a dummy output for the clientside callback
        html.Div(id="datepicker-theme-output", style={"display": "none"}),
        sidebar,
        html.Div(
            [
                # Add file upload to header
                # html.Div([
                #     dcc.Upload(
                #         id="upload-data",
                #         children=html.Button([
                #             html.I(className="fas fa-upload me-2"), "Importer CSV"
                #         ], className="upload-btn btn btn-primary"),
                #         multiple=False,
                #         accept=".csv"
                #     )
                # ], className="upload-container"),
                header,
                content,
                html.Footer(
                    html.Div(
                        [
                            html.P("Tunisie Telecom © 2023 - Tous droits réservés", className="text-sm text-gray-400"),
                            html.Div(
                                [
                                    html.A(html.I(className="fab fa-facebook"), href="#", className="social-icon"),
                                    html.A(html.I(className="fab fa-twitter"), href="#", className="social-icon"),
                                    html.A(html.I(className="fab fa-linkedin"), href="#", className="social-icon"),
                                ],
                                className="flex space-x-4"
                            )
                        ],
                        className="flex justify-between items-center"
                    ),
                    className="footer"
                )
            ],
            className="main-content",
            id="main-content",
        ),
        # Notifications panel (hidden by default)
        html.Div(
            [
                html.Div(
                    [
                        html.H5("Notifications", className="mb-3 font-bold"),
                        html.Div([
                            html.Div([
                                html.Div(html.I(className="fas fa-chart-line text-white"), className="notif-icon bg-secondary"),
                                html.Div([
                                    # Removed notification related to objectives
                                    html.Small("Il y a 2 heures", className="text-xs text-gray-400")
                                ], className="ml-3 flex-1")
                            ], className="flex items-start p-3 border-b border-gray-700 hover:bg-gray-800 cursor-pointer"),
                            html.Div([
                                html.Div(html.I(className="fas fa-exclamation-triangle text-white"), className="notif-icon bg-warning"),
                                html.Div([
                                    html.H6("Alerte performance", className="font-semibold text-white"),
                                    html.P("La performance de la région Sud est en baisse.", className="text-sm text-gray-300"),
                                    html.Small("Il y a 5 heures", className="text-xs text-gray-400")
                                ], className="ml-3 flex-1")
                            ], className="flex items-start p-3 border-b border-gray-700 hover:bg-gray-800 cursor-pointer"),
                            html.Div([
                                html.Div(html.I(className="fas fa-file-alt text-white"), className="notif-icon bg-info"),
                                html.Div([
                                    html.H6("Nouveau rapport", className="font-semibold text-white"),
                                    html.P("Le rapport mensuel est prêt à être consulté.", className="text-sm text-gray-300"),
                                    html.Small("Il y a 1 jour", className="text-xs text-gray-400")
                                ], className="ml-3 flex-1")
                            ], className="flex items-start p-3 hover:bg-gray-800 cursor-pointer"),
                        ], className="notif-list"),
                        html.Div(
                            html.A("Voir toutes les notifications", href="#", className="text-primary hover:underline text-sm"),
                            className="text-center mt-3"
                        )
                    ],
                    className="notifications-content"
                )
            ],
            id="notifications-panel",
            className="notifications-panel",
            style={"display": "none"}
        ),
        # Search panel (hidden by default)
        html.Div(
            [
                html.Div(
                    [
                        html.Div([
                            dbc.Input(
                                type="search",
                                placeholder="Rechercher...",
                                className="search-input"
                            ),
                            html.Button(
                                html.I(className="fas fa-search"),
                                className="search-btn"
                            )
                        ], className="search-box"),
                        html.Div([
                            html.H6("Recherches récentes", className="text-sm text-gray-300 mb-2"),
                            html.Div([
                                html.A("Performance région Nord", href="#", className="search-tag"),
                                html.A("Ventes forfaits", href="#", className="search-tag"),
                                # Removed search tag related to objectives
                            ], className="flex flex-wrap gap-2")
                        ], className="mt-4")
                    ],
                    className="search-content"
                )
            ],
            id="search-panel",
            className="search-panel",
            style={"display": "none"}
        )
    ],
    className="wrapper",
)

# Callback to update data-store when a new file is uploaded
@app.callback(
    Output("data-store", "data"),
    Input("upload-data", "contents"),
    State("upload-data", "filename"),
    prevent_initial_call=True
)
def update_data(contents, filename):
    import base64
    import io
    if contents is None:
        raise PreventUpdate
    content_type, content_string = contents.split(',')
    decoded = base64.b64decode(content_string)
    try:
        if filename.endswith('.csv'):
            df_new = pd.read_csv(io.StringIO(decoded.decode('utf-8')), sep=';')
            if df_new.empty:
                # If only header, fill one row with 'N/A' for all columns
                df_new = pd.DataFrame([{col: 'N/A' for col in df_new.columns}])
            return df_new.to_dict('records')
        else:
            return dash.no_update
    except Exception as e:
        return dash.no_update

# Callbacks for navigation
@app.callback(
    Output("page-content", "children"),
    Output("page-title", "children"),
    Input("url", "pathname"),
    Input("data-store", "data")
)
def render_page_content(pathname, data):
    df = prepare_df(get_df_from_store(data))
    if pathname == "/" or pathname == "/kpis":
        from pages.kpi_page import get_kpi_layout
        return get_kpi_layout(df), "Tableau de Bord - KPIs"
    elif pathname == "/monthly":
        from pages.monthly_analysis import get_monthly_layout
        return get_monthly_layout(df), "Analyse Mensuelle"
    # Removed objectives page
    elif pathname == "/filtering":
        from pages.filtering import get_filtering_layout
        return get_filtering_layout(df), "Filtrage Avancé"
    elif pathname == "/reports":
        from pages.reports import get_reports_layout
        return get_reports_layout(df), "Rapports & Exports"
    elif pathname == "/import-csv":
        from pages.import_csv import get_import_csv_layout
        return get_import_csv_layout(), "Importer un CSV"
    # If the user tries to reach a different page, return a 404 message
    return dbc.Container(
        [
            html.H1("404: Page non trouvée", className="text-danger"),
            html.Hr(),
            html.P(f"La page {pathname} n'existe pas..."),
            dbc.Button("Retour à l'accueil", href="/", color="primary"),
        ],
        className="p-5 my-5 bg-light rounded-3",
    ), "Erreur 404"

# Callback for sidebar toggle
@app.callback(
    Output("sidebar", "className"),
    Output("main-content", "className"),
    Output("sidebar-state", "data"),
    Input("sidebar-toggle", "n_clicks"),
    State("sidebar-state", "data"),
)
def toggle_sidebar(n_clicks, sidebar_state):
    if n_clicks:
        if sidebar_state["collapsed"]:
            return "sidebar", "main-content", {"collapsed": False}
        else:
            return "sidebar collapsed", "main-content expanded", {"collapsed": True}
    return "sidebar", "main-content", sidebar_state

# Callback for active navigation links
@app.callback(
    [Output(f"{page}-link", "active") for page in ["kpis", "monthly", "filtering", "reports", "import-csv"]],
    Input("url", "pathname"),
)
def set_active_links(pathname):
    active_links = {
        "/": "kpis",
        "/kpis": "kpis",
        "/monthly": "monthly",
        "/filtering": "filtering",
        "/reports": "reports",
        "/import-csv": "import-csv",
    }
    current_page = active_links.get(pathname, "kpis")
    return [(page == current_page) for page in ["kpis", "monthly", "filtering", "reports", "import-csv"]]

# Theme switching callback removed

# Callback for notifications panel
@app.callback(
    Output("notifications-panel", "style"),
    Input("notifications-toggle", "n_clicks"),
    State("notifications-panel", "style"),
)
def toggle_notifications(n_clicks, current_style):
    if n_clicks and n_clicks % 2 == 1:
        return {"display": "block"}
    return {"display": "none"}

# Callback for search panel
@app.callback(
    Output("search-panel", "style"),
    Input("search-toggle", "n_clicks"),
    State("search-panel", "style"),
)
def toggle_search(n_clicks, current_style):
    if n_clicks and n_clicks % 2 == 1:
        return {"display": "block"}
    return {"display": "none"}

# Add clientside callback to apply DatePicker theme
clientside_callback(
    """
    function(pathname) {
        try {
            if (window.dash_clientside && window.dash_clientside.clientside && 
                typeof window.dash_clientside.clientside.updateDatePickers === 'function') {
                window.dash_clientside.clientside.updateDatePickers();
            }
        } catch (e) {
            console.error('Error in DatePicker theme callback:', e);
        }
        return null;
    }
    """,
    Output("datepicker-theme-output", "children"),
    Input("url", "pathname")
)

# Run the server
if __name__ == "__main__":
    import_csv.register_import_callbacks(app)
    app.run(debug=True, host="127.0.0.1", port=8050)