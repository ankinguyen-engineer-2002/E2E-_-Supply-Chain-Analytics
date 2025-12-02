import pandas as pd

try:
    df = pd.read_csv('DataCoSupplyChainDataset.csv', encoding='latin1')
    print("Original Columns:")
    print(df.columns.tolist())
    
    df.columns = [c.lower().replace(' ', '_').replace('(', '').replace(')', '').replace('-', '_') for c in df.columns]
    print("\nTransformed Columns:")
    print(df.columns.tolist())
except Exception as e:
    print(f"Error: {e}")
