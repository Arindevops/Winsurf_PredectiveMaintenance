# Sample Data Set for Testing

This folder contains sample equipment records and related data for testing purposes only.

## 📁 Files Included:

### 1. **sample_equipment_data.csv**
- **10 new equipment records** (EQP-027 to EQP-036)
- **Diverse equipment types**: Industrial robots, CNC machines, conveyors, hydraulic presses, etc.
- **Realistic specifications**: Payload capacities, power ratings, criticality levels
- **Different locations**: Plant A and Plant B, various environments

### 2. **sample_maintenance_log.csv**
- **16 maintenance records** for the sample equipment
- **Multiple maintenance types**: Preventive and corrective maintenance
- **Realistic costs**: $180 - $1800 per maintenance event
- **Various technicians**: 5 different maintenance personnel
- **Different statuses**: Completed maintenance with future due dates

### 3. **sample_incident_log.csv**
- **19 incident records** including failures and observations
- **Severity levels**: Critical, High, Medium, Low
- **Realistic downtime**: 0 - 24 hours
- **Production losses**: Up to $120,000 for critical failures
- **Various categories**: Mechanical, Electrical, Hydraulic, Process, Chemical

### 4. **sample_sensor_data.csv**
- **90 sensor readings** (3 readings per equipment)
- **Multiple sensor types**: Temperature, vibration, pressure, flow, power, RPM
- **Anomaly indicators**: Both normal and anomalous readings
- **Realistic values**: Temperature ranges 22-75°C, vibration 13-295 Hz
- **Stress indices**: Thermal and mechanical stress calculations

## 🎯 Purpose:

This sample data is designed for:
- **Testing ML model performance** on new equipment
- **Validating feature engineering** with different equipment types
- **Benchmarking anomaly detection** algorithms
- **Developing new predictive models** without affecting production data
- **Educational purposes** for understanding data structure

## 🚨 Important Notes:

- **NOT integrated** with the main training pipeline
- **NOT used** for current model training
- **For testing and development only**
- **Contains realistic but simulated data**
- **Follows same schema** as production data

## 📊 Equipment Overview:

| Equipment | Type | Criticality | Location | Notable Features |
|-----------|------|------------|----------|-----------------|
| EQP-027 | Industrial Robot | Critical | Plant B | 270kg payload, KUKA |
| EQP-028 | CNC Machine | High | Plant B | 3-axis, Haas |
| EQP-029 | Conveyor System | Medium | Plant B | High-speed sortation |
| EQP-030 | Hydraulic Press | Critical | Plant A | 500 ton capacity |
| EQP-031 | Welding Robot | High | Plant A | Arc welding, Fanuc |
| EQP-032 | QC Scanner | Medium | Plant B | Vision system |
| EQP-033 | Air Compressor | High | Plant A | 200 CFM |
| EQP-034 | Cooling Tower | Critical | Plant A | 800 ton, outdoor |
| EQP-035 | Injection Molder | High | Plant B | 550 ton clamp |
| EQP-036 | PLC System | Critical | Plant A | Distributed control |

## 🔍 Data Quality:

- **Consistent timestamps**: December 2025
- **Realistic values**: Based on industrial equipment specifications
- **Logical relationships**: Maintenance follows incidents, sensor data reflects equipment state
- **Complete records**: No missing values in key fields
- **Proper formatting**: CSV format with headers

This sample data provides a diverse testbed for validating predictive maintenance algorithms and system performance.
