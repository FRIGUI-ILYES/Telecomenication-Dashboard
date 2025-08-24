import pandas as pd

# Load the dataset
df = pd.read_csv('data/data_courante.csv', sep=';')

# Display the first few rows
print("First 5 rows:")
print(df.head())

# Display column names
print("\nColumn names:")
print(df.columns.tolist())

# Display basic information about the dataset
print("\nDataset info:")
print(df.info())

# Display basic statistics
print("\nBasic statistics:")
print(df.describe())

# Display data types
print("\nData types:")
print(df.dtypes)

# Check for Point de Vente and Type de point de Vente
if 'Point de Vente' in df.columns:
    print("\nPoints de Vente containing 'Street' or 'street':")
    street_pdvs = df[df['Point de Vente'].astype(str).str.contains('Street|street', na=False)]
    for pdv in street_pdvs['Point de Vente'].drop_duplicates():
        print(f"- {pdv}")

if 'Type de point de Vente' in df.columns:
    print("\nUnique values in 'Type de point de Vente':")
    for type_pdv in df['Type de point de Vente'].drop_duplicates():
        print(f"- {type_pdv}")
    
    # Count of Franchise type
    franchise_count = len(df[df['Type de point de Vente'] == 'Franchise']['Point de Vente'].drop_duplicates())
    print(f"\nNumber of unique 'Point de Vente' with 'Franchise' type: {franchise_count}") 