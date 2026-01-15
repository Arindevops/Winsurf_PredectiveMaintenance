import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_sensor_data():
    """Generate realistic sensor data for Isolation Forest anomaly detection"""
    
    # Equipment IDs from existing dataset
    equipment_ids = [f'EQP-{i:03d}' for i in range(1, 22)]
    
    # Generate data for each equipment over 30 days
    data = []
    start_date = datetime.now() - timedelta(days=30)
    
    for equipment_id in equipment_ids:
        # Base operating parameters for each equipment
        base_temp = np.random.normal(75, 5)  # Normal operating temperature
        base_vibration = np.random.normal(2.5, 0.5)  # Normal vibration
        base_pressure = np.random.normal(100, 10)  # Normal pressure
        base_flow_rate = np.random.normal(50, 5)  # Normal flow rate
        base_power = np.random.normal(15, 2)  # Normal power consumption
        base_rpm = np.random.normal(3000, 200)  # Normal RPM
        
        # Generate hourly readings for 30 days
        for hour in range(30 * 24):
            timestamp = start_date + timedelta(hours=hour)
            
            # Add normal variations
            temp_variation = np.random.normal(0, 2)
            vibration_variation = np.random.normal(0, 0.2)
            pressure_variation = np.random.normal(0, 3)
            flow_variation = np.random.normal(0, 1.5)
            power_variation = np.random.normal(0, 0.5)
            rpm_variation = np.random.normal(0, 50)
            
            # Calculate sensor readings
            temperature = base_temp + temp_variation
            vibration = abs(base_vibration + vibration_variation)
            pressure = base_pressure + pressure_variation
            flow_rate = base_flow_rate + flow_variation
            power_consumption = base_power + power_variation
            rpm = base_rpm + rpm_variation
            
            # Add some realistic patterns
            # Daily temperature cycle
            hour_of_day = timestamp.hour
            daily_temp_cycle = 5 * np.sin(2 * np.pi * hour_of_day / 24)
            temperature += daily_temp_cycle
            
            # Weekend vs weekday patterns
            if timestamp.weekday() >= 5:  # Weekend
                power_consumption *= 0.8  # Lower power on weekends
                rpm *= 0.9  # Lower RPM on weekends
            
            # Inject anomalies (5% of readings)
            anomaly_score = 0
            is_anomaly = False
            
            if random.random() < 0.05:  # 5% anomaly rate
                is_anomaly = True
                anomaly_type = random.choice(['temperature_spike', 'vibration_anomaly', 'pressure_drop', 'power_surge', 'rpm_fluctuation'])
                
                if anomaly_type == 'temperature_spike':
                    temperature += random.uniform(20, 40)
                    anomaly_score = random.uniform(0.7, 1.0)
                elif anomaly_type == 'vibration_anomaly':
                    vibration += random.uniform(2, 5)
                    anomaly_score = random.uniform(0.6, 0.9)
                elif anomaly_type == 'pressure_drop':
                    pressure -= random.uniform(20, 40)
                    anomaly_score = random.uniform(0.5, 0.8)
                elif anomaly_type == 'power_surge':
                    power_consumption += random.uniform(5, 10)
                    anomaly_score = random.uniform(0.6, 0.9)
                elif anomaly_type == 'rpm_fluctuation':
                    rpm += random.uniform(-500, 500)
                    anomaly_score = random.uniform(0.4, 0.7)
            
            # Calculate derived metrics
            efficiency = max(0, min(100, (flow_rate * pressure) / (power_consumption * 10)))
            thermal_stress = max(0, (temperature - 70) / 50)
            mechanical_stress = max(0, (vibration - 2) / 5)
            
            data.append({
                'equipment_id': equipment_id,
                'timestamp': timestamp,
                'temperature_celsius': round(temperature, 2),
                'vibration_hz': round(vibration, 3),
                'pressure_psi': round(pressure, 1),
                'flow_rate_lpm': round(flow_rate, 2),
                'power_consumption_kw': round(power_consumption, 2),
                'rpm': round(rpm, 0),
                'efficiency_percent': round(efficiency, 2),
                'thermal_stress_index': round(thermal_stress, 3),
                'mechanical_stress_index': round(mechanical_stress, 3),
                'anomaly_score': round(anomaly_score, 3) if is_anomaly else 0.0,
                'is_anomaly': is_anomaly,
                'operational_status': 'normal' if not is_anomaly else 'anomaly'
            })
    
    return pd.DataFrame(data)

def create_sensor_dataset():
    """Create and save sensor dataset"""
    print("🔧 Generating sensor dataset for Isolation Forest...")
    
    # Generate data
    df = generate_sensor_data()
    
    # Save to CSV
    output_file = 'Data_Set/sensor_data.csv'
    df.to_csv(output_file, index=False)
    
    print(f"✅ Sensor dataset created: {output_file}")
    print(f"📊 Total records: {len(df)}")
    print(f"🔧 Equipment units: {df['equipment_id'].nunique()}")
    print(f"⏰ Time range: {df['timestamp'].min()} to {df['timestamp'].max()}")
    print(f"🚨 Anomaly rate: {df['is_anomaly'].mean():.2%}")
    
    # Show sample statistics
    print("\n📈 Dataset Statistics:")
    print(f"Temperature: {df['temperature_celsius'].mean():.1f}°C ± {df['temperature_celsius'].std():.1f}°C")
    print(f"Vibration: {df['vibration_hz'].mean():.2f}Hz ± {df['vibration_hz'].std():.2f}Hz")
    print(f"Pressure: {df['pressure_psi'].mean():.1f}PSI ± {df['pressure_psi'].std():.1f}PSI")
    print(f"Flow Rate: {df['flow_rate_lpm'].mean():.1f}LPM ± {df['flow_rate_lpm'].std():.1f}LPM")
    print(f"Power: {df['power_consumption_kw'].mean():.1f}kW ± {df['power_consumption_kw'].std():.1f}kW")
    print(f"RPM: {df['rpm'].mean():.0f} ± {df['rpm'].std():.0f}")
    
    # Show anomaly breakdown
    anomaly_data = df[df['is_anomaly'] == True]
    if len(anomaly_data) > 0:
        print(f"\n🚨 Anomaly Analysis ({len(anomaly_data)} records):")
        print(f"Temperature anomalies: {len(anomaly_data[anomaly_data['temperature_celsius'] > 95])}")
        print(f"Vibration anomalies: {len(anomaly_data[anomaly_data['vibration_hz'] > 5])}")
        print(f"Pressure anomalies: {len(anomaly_data[anomaly_data['pressure_psi'] < 70])}")
        print(f"Power anomalies: {len(anomaly_data[anomaly_data['power_consumption_kw'] > 20])}")
        print(f"RPM anomalies: {len(anomaly_data[(anomaly_data['rpm'] < 2500) | (anomaly_data['rpm'] > 3500)])}")
    
    return df

if __name__ == "__main__":
    dataset = create_sensor_dataset()
