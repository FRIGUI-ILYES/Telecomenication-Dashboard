import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Create a sample dataframe similar to the one used in the app
data = {
    'Année': [2023] * 100,
    'Mois': [1, 2, 3, 4] * 25,
    'Mois_Nom': ['Janvier', 'Février', 'Mars', 'Avril'] * 25,
    'Type Offre': ['Mobile prépayé', 'Mobile postpayé', 'Internet'] * 33 + ['Mobile prépayé'],
    'Prestation Offre': ['Voix', 'Data', 'Voix+Data'] * 33 + ['Voix'],
    'Type Canal': ['Boutique', 'Revendeur', 'En ligne', 'Téléphone'] * 25,
    'Segment Client': ['Jeune', 'Professionnel', 'Senior', 'Famille'] * 25,
    'Nbr Activation': np.random.randint(10, 100, 100),
    'Prix Forfait': np.random.randint(5, 50, 100),
    'Région': ['Tunis', 'Sfax', 'Sousse', 'Bizerte'] * 25
}

df = pd.DataFrame(data)
df['Revenu Estimé'] = df['Prix Forfait'] * df['Nbr Activation']

# Define month names for reference
month_names = {1: 'Janvier', 2: 'Février', 3: 'Mars', 4: 'Avril', 5: 'Mai', 6: 'Juin', 
               7: 'Juillet', 8: 'Août', 9: 'Septembre', 10: 'Octobre', 11: 'Novembre', 12: 'Décembre'}

# Test the update_distribution_charts function
def test_update_distribution_charts():
    print("Starting test...")
    # Set test parameters
    selected_year = 2023
    month_range = [1, 4]
    selected_offer_types = None
    selected_channels = None
    selected_regions = None
    _ = None
    
    # Filter dataframe based on selections
    filtered_df = df[df['Année'] == selected_year]
    print(f"Filtered dataframe shape: {filtered_df.shape}")
    
    # Filter by month
    min_month, max_month = month_range
    filtered_df = filtered_df[(filtered_df['Mois'] >= min_month) & (filtered_df['Mois'] <= max_month)]
    print(f"After month filter shape: {filtered_df.shape}")
    
    if selected_offer_types and len(selected_offer_types) > 0:
        filtered_df = filtered_df[filtered_df['Type Offre'].isin(selected_offer_types)]
    
    if selected_channels and len(selected_channels) > 0:
        filtered_df = filtered_df[filtered_df['Type Canal'].isin(selected_channels)]
        
    if selected_regions and len(selected_regions) > 0:
        filtered_df = filtered_df[filtered_df['Région'].isin(selected_regions)]
    
    print("Creating figures...")
    
    # 1. Distribution des activations par type d'offre (Pie chart)
    type_distribution = filtered_df.groupby('Type Offre')['Nbr Activation'].sum().reset_index()
    type_distribution = type_distribution.sort_values('Nbr Activation', ascending=False)
    print(f"Type distribution shape: {type_distribution.shape}")
    
    fig_distribution = px.pie(
        type_distribution, 
        values='Nbr Activation', 
        names='Type Offre',
        title="Distribution des Activations par Type d'Offre",
        color_discrete_sequence=px.colors.qualitative.Set3,
        hole=0.4
    )
    print("Figure 1 created")
    
    # 2. Market Share (Treemap)
    market_share = filtered_df.groupby(['Type Offre', 'Prestation Offre'])['Nbr Activation'].sum().reset_index()
    market_share['Pourcentage'] = market_share['Nbr Activation'] / market_share['Nbr Activation'].sum() * 100
    print(f"Market share shape: {market_share.shape}")
    
    fig_market = px.treemap(
        market_share,
        path=['Type Offre', 'Prestation Offre'],
        values='Nbr Activation',
        color='Pourcentage',
        color_continuous_scale='RdBu',
        title="Part de Marché par Type d'Offre et Prestation"
    )
    print("Figure 2 created")
    
    # 3. Performance des Canaux (Scatter plot)
    channel_perf = filtered_df.groupby('Type Canal').agg({
        'Nbr Activation': 'sum',
        'Revenu Estimé': 'sum'
    }).reset_index()
    
    # Calculer le revenu moyen par activation
    channel_perf['Revenu Moyen'] = channel_perf['Revenu Estimé'] / channel_perf['Nbr Activation']
    print(f"Channel performance shape: {channel_perf.shape}")
    
    fig_channel = px.scatter(
        channel_perf,
        x='Nbr Activation',
        y='Revenu Moyen',
        size='Revenu Estimé',
        color='Type Canal',
        title="Performance des Canaux"
    )
    print("Figure 3 created")
    
    # 4. Analyse de rentabilité des segments clients
    profitability_data = filtered_df.groupby('Segment Client').agg({
        'Nbr Activation': 'sum',
        'Revenu Estimé': 'sum'
    }).reset_index()
    
    # Calculer le coût d'acquisition et la marge
    profitability_data['Revenu Moyen'] = profitability_data['Revenu Estimé'] / profitability_data['Nbr Activation']
    profitability_data['Coût Acquisition'] = profitability_data['Revenu Moyen'] * 0.1
    profitability_data['Marge'] = profitability_data['Revenu Moyen'] - profitability_data['Coût Acquisition']
    profitability_data['Marge %'] = (profitability_data['Marge'] / profitability_data['Revenu Moyen']) * 100
    print(f"Profitability data shape: {profitability_data.shape}")
    
    fig_profitability = go.Figure()
    fig_profitability.add_trace(go.Bar(
        y=profitability_data['Segment Client'],
        x=profitability_data['Marge'],
        name="Marge (DT)",
        orientation='h'
    ))
    print("Figure 4 created")
    
    # Return all four figures
    result = (fig_distribution, fig_market, fig_channel, fig_profitability)
    print(f"Number of figures returned: {len(result)}")
    print(f"Types of figures: {[type(fig).__name__ for fig in result]}")
    return result

# Run the test
if __name__ == "__main__":
    print("Running test...")
    figures = test_update_distribution_charts()
    print("Test completed successfully!") 