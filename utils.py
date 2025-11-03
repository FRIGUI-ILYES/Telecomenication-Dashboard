import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import gc
from theme import COLORS, TYPOGRAPHY, SIZING, PLOTLY_THEME, apply_theme_to_figure

EXPECTED_COLUMNS = [
    'Date Jour', 'Type Offre', 'Prestation Offre', 'Région', 'Type Canal', 'Classe Canal',
    'Segment Client', 'Point de Vente', 'Distributeur', 'Groupe Offre', 'Forfait Offre',
    'Nbr Activation', 'Mois', 'Année', 'Mois_Nom', 'Semaine', 'Type Point de Vente'
]

def get_df_from_store(data):
    df = pd.DataFrame(data)
    # Ensure all expected columns are present
    for col in EXPECTED_COLUMNS:
        if col not in df.columns:
            df[col] = 'N/A'
    # If DataFrame is empty, add a row of 'N/A'
    if df.empty:
        df = pd.DataFrame([{col: 'N/A' for col in EXPECTED_COLUMNS}])
    # Reorder columns
    df = df[EXPECTED_COLUMNS]
    return df

def prepare_df(df):
    month_names = {1: 'Janvier', 2: 'Février', 3: 'Mars', 4: 'Avril', 5: 'Mai', 6: 'Juin',
                   7: 'Juillet', 8: 'Août', 9: 'Septembre', 10: 'Octobre', 11: 'Novembre', 12: 'Décembre'}
    
    # Handle encoding issues for column names
    if 'RÃ©gion' in df.columns and 'Région' not in df.columns:
        df = df.rename(columns={'RÃ©gion': 'Région'})
    
    # Handle encoding issues for segment client
    if 'Segment Client' in df.columns:
        if 'RÃ©sidentiels' in df['Segment Client'].values:
            df['Segment Client'] = df['Segment Client'].replace('RÃ©sidentiels', 'Résidentiels')
    
    # Improved date parsing with multiple format attempts
    date_formats = [
        '%d/%m/%Y %H:%M',  # Standard format: 01/01/2022 00:00
        '%d/%m/%Y',        # Without time: 01/01/2022
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%d'
    ]
    
    # Try each format until one works
    for date_format in date_formats:
        try:
            df['Date Jour'] = pd.to_datetime(df['Date Jour'], format=date_format, errors='coerce')
            # If we have at least 50% valid dates, consider this format successful
            if df['Date Jour'].notna().mean() >= 0.5:
                break
        except:
            continue
    
    # If all formats failed, try without specifying format
    if df['Date Jour'].isna().all():
        df['Date Jour'] = pd.to_datetime(df['Date Jour'], errors='coerce')
    
    # Extract month and year from dates where dates are valid
    df['Mois'] = df['Date Jour'].dt.month
    df['Année'] = df['Date Jour'].dt.year
    
    # For rows where Date Jour is NaT but Mois and Année are already in the data
    # Keep the existing Mois and Année values
    if 'Mois' in df.columns and 'Année' in df.columns:
        mois_original = df['Mois'].copy()
        annee_original = df['Année'].copy()
        
        # Where Date Jour produced valid month/year, use those values
        mask = df['Date Jour'].notna()
        df.loc[~mask, 'Mois'] = mois_original.loc[~mask]
        df.loc[~mask, 'Année'] = annee_original.loc[~mask]
    
    # Convert Nbr Activation to numeric, handling errors
    df['Nbr Activation'] = pd.to_numeric(df['Nbr Activation'], errors='coerce').fillna(0)
    
    # Add month names
    df['Mois_Nom'] = df['Mois'].map(month_names).fillna('Non spécifié')
    
    # Add week number for weekly analysis
    try:
        df['Semaine'] = df['Date Jour'].dt.isocalendar().week
    except:
        df['Semaine'] = None
    
    return df

def create_themed_figure(px_func, *args, **kwargs):
    """Create a themed figure with memory management"""
    try:
        # Create new figure
        fig = px_func(*args, **kwargs)
        
        # Convert data to list to prevent accumulation
        fig.data = list(fig.data)
        
        # Apply theme
        fig.update_layout(
            template='plotly_white',
            plot_bgcolor='rgba(0, 0, 0, 0)',
            paper_bgcolor='rgba(0, 0, 0, 0)',
            font=dict(family="Inter, sans-serif")
        )
        
        return fig
    
    except Exception as e:
        print(f"Error in create_themed_figure: {e}")
        return go.Figure()    
            
# Configure Plotly theme
def configure_plotly_theme():
    """Configure Plotly Express to use our custom theme by default"""
    # Set the default template for Plotly Express
    px.defaults.template = "plotly_dark"
    
    # Override the default color sequence
    px.defaults.color_discrete_sequence = PLOTLY_THEME['layout']['colorway']
    
    # Create a custom template with our theme settings
    custom_template = go.layout.Template()
    custom_template.layout = PLOTLY_THEME['layout']
    
    # Register the template properly using plotly.io
    pio.templates['tunisie_telecom'] = custom_template
    
    # Set as default template
    pio.templates.default = "tunisie_telecom"