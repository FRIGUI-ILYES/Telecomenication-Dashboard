import dash
from dash import html, dcc, Output, Input, State
import dash_bootstrap_components as dbc
from dash import dash_table
import pandas as pd

layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.Div([
                html.H2("Importer un fichier CSV", className="mb-4 font-bold text-primary"),
                html.P("Sélectionnez un fichier CSV à importer dans le tableau de bord. Le fichier doit être au format CSV avec un séparateur ';'.", className="mb-3 text-gray-600"),
                dcc.Upload(
                    id="upload-data",
                    children=html.Div([
                        html.I(className="fas fa-cloud-upload-alt fa-3x text-primary mb-3"),
                        html.Br(),
                        html.Button([
                            html.I(className="fas fa-upload me-2"), "Choisir un fichier CSV"
                        ], className="upload-btn btn btn-primary px-4 py-2 rounded shadow"),
                        html.P("Glissez-déposez ou cliquez pour sélectionner un fichier.", className="mt-2 text-sm text-gray-500")
                    ], className="text-center"),
                    multiple=False,
                    accept=".csv",
                    className="w-100 border-dashed border-2 border-primary rounded p-5 bg-light"
                ),
                html.Div(id="upload-status", className="mt-4"),
                html.Div(id="imported-data-info", className="mt-3"),
                html.Div(id="imported-data-preview", className="mt-3"),
                dcc.Store(id="imported-data-store"),
                html.Div(id="comparison-charts", className="mt-3"),
            ], className="import-csv-box bg-white p-5 rounded shadow-lg mx-auto", style={"maxWidth": "500px"})
        ], width=12, className="d-flex justify-content-center align-items-center", style={"minHeight": "70vh"})
    ])
], fluid=True)

def get_import_csv_layout():
    return layout

def register_import_callbacks(app):
    @app.callback(
        Output("imported-data-info", "children"),
        Output("imported-data-preview", "children"),
        Input("data-store", "data"),
    )
    def update_imported_info(data):
        if data and len(data) > 0:
            # Show success message and preview table
            preview_df = pd.DataFrame(data)
            preview_table = dash_table.DataTable(
                columns=[{"name": i, "id": i} for i in preview_df.columns],
                data=preview_df.head(5).to_dict("records"),
                style_table={"overflowX": "auto"},
                style_cell={"textAlign": "left", "fontFamily": "Poppins, Inter, sans-serif"},
                page_action="none",
                style_header={"backgroundColor": "#f8fafc", "fontWeight": "bold"},
            )
            return (
                dbc.Alert("Fichier importé avec succès.", color="success", className="mb-3"),
                html.Div([
                    html.P("Aperçu des 5 premières lignes :", className="mb-2 text-gray-600"),
                    preview_table
                ])
            )
        else:
            return (
                dbc.Alert("Aucun fichier importé.", color="warning", className="mb-3"),
                None
            )
