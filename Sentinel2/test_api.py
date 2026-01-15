import requests
import json

# Test equipment API
try:
    response = requests.get('http://127.0.0.1:8000/api/equipment')
    equipment_data = response.json()
    
    # Check first equipment item
    if equipment_data:
        first_item = equipment_data[0]
        print("First equipment item:")
        for key, value in first_item.items():
            print(f"  {key}: {value}")
        
        print(f"\nStatus reason field exists: {'status_reason' in first_item}")
        if 'status_reason' in first_item:
            print(f"Status reason: {first_item['status_reason']}")
        else:
            print("Status reason field is missing!")
    
except Exception as e:
    print(f"Error: {e}")
