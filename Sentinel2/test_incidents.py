import pandas as pd
import json

# Test incidents API directly
try:
    df = pd.read_csv('Data_Set/incident_log.csv')
    df['incident_date'] = pd.to_datetime(df['incident_date']).dt.strftime('%Y-%m-%dT%H:%M:%S')
    result = df.to_dict('records')
    print("Data shape:", len(result))
    print("Sample record:", result[0] if result else None)
    
    # Test JSON serialization
    json_str = json.dumps(result, default=str)
    print("JSON length:", len(json_str))
    print("JSON preview:", json_str[:200] + "...")
    
except Exception as e:
    print("Error:", str(e))
