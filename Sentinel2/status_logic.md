# Equipment Status Determination Logic

## Current Implementation (Static)
The equipment status is currently **static data** defined in the CSV file:
- EQP-003: "warning" 
- EQP-008: "warning"
- EQP-005: "maintenance"
- All others: "operational"

## Proposed Dynamic Status Logic

### Status Rules Based on ML Predictions:

#### 1. MAINTENANCE Status
```python
if equipment.status == 'maintenance' or 
   (prediction.failure_probability > 0.8 and prediction.rul_days < 30):
    status = 'maintenance'
```

#### 2. WARNING Status  
```python
if (prediction.failure_probability > 0.6 and prediction.rul_days < 90) or
   (prediction.health_score < 50) or
   (equipment.operating_hours > 10000):
    status = 'warning'
```

#### 3. OPERATIONAL Status
```python
if prediction.failure_probability < 0.6 and 
   prediction.health_score > 70 and
   prediction.rul_days > 90:
    status = 'operational'
```

### Factors Considered:
- **Failure Probability**: From ML model (0.0 - 1.0)
- **Health Score**: From ML model (0 - 100)
- **RUL (Remaining Useful Life)**: From ML model (days)
- **Operating Hours**: Cumulative equipment usage
- **Manual Status**: Explicit maintenance scheduling

### Status Priority:
1. **MAINTENANCE** (highest priority)
2. **WARNING** (medium priority)  
3. **OPERATIONAL** (lowest priority)

## Implementation Options:

### Option 1: Update Equipment Data API
Modify `/api/equipment` to merge static data with dynamic predictions

### Option 2: Create Status Determination Service
Create a separate service that calculates status based on predictions

### Option 3: Frontend Calculation
Calculate status in JavaScript when displaying equipment

Would you like me to implement any of these approaches?
