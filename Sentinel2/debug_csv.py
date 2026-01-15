import pandas as pd

# Test reading the equipment data
try:
    df = pd.read_csv('Data_Set/equipment_data.csv')
    print("Columns:", df.columns.tolist())
    print("Shape:", df.shape)
    print("First row:")
    print(df.iloc[0])
    print("\nData types:")
    print(df.dtypes)
except Exception as e:
    print(f"Error reading CSV: {e}")

# Test with explicit column names
try:
    df = pd.read_csv('Data_Set/equipment_data.csv', quotechar='"')
    print("\nWith quotechar:")
    print("Columns:", df.columns.tolist())
    print("First row:")
    print(df.iloc[0])
except Exception as e:
    print(f"Error with quotechar: {e}")
