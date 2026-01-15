import pytest
import sys
import os

# Add src to path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from models.schemas import Equipment, SensorDataPoint, EquipmentStatus
from services.anomaly_detection import AnomalyDetectionService
from services.failure_prediction import FailurePredictionService
from data.simulator import DataSimulator
from datetime import datetime


def test_equipment_model():
    """Test equipment model creation"""
    equipment = Equipment(
        id="EQP-001",
        name="Test Equipment",
        status=EquipmentStatus.OPERATIONAL,
        location="Test Location",
        model="Test Model",
        health_score=85.5,
        failure_prediction=0.1,
        rul=180
    )
    
    assert equipment.id == "EQP-001"
    assert equipment.name == "Test Equipment"
    assert equipment.status == EquipmentStatus.OPERATIONAL
    assert equipment.health_score == 85.5


def test_sensor_data_model():
    """Test sensor data model creation"""
    sensor_point = SensorDataPoint(
        timestamp=datetime.now(),
        temperature=75.5,
        pressure=120.0,
        vibration=0.5,
        equipment_id="EQP-001"
    )
    
    assert sensor_point.temperature == 75.5
    assert sensor_point.pressure == 120.0
    assert sensor_point.vibration == 0.5
    assert sensor_point.equipment_id == "EQP-001"


def test_data_simulator():
    """Test data simulator functionality"""
    simulator = DataSimulator(seed=42)
    
    # Test equipment generation
    equipment = simulator.generate_equipment(3)
    assert len(equipment) == 3
    
    # Test sensor data generation
    sensor_data = simulator.generate_sensor_data(equipment, days=5, readings_per_day=4)
    assert len(sensor_data) > 0
    assert all(point.equipment_id in [eq.id for eq in equipment] for point in sensor_data)


def test_anomaly_detection_service():
    """Test anomaly detection service"""
    simulator = DataSimulator(seed=42)
    equipment = simulator.generate_equipment(2)
    sensor_data = simulator.generate_sensor_data(equipment, days=5, readings_per_day=4)
    
    service = AnomalyDetectionService()
    
    # Test training
    service.train(sensor_data)
    assert service.is_trained == True
    
    # Test anomaly detection
    result = service.detect_anomalies_threshold(sensor_data, {eq.id: eq for eq in equipment})
    assert isinstance(result.anomalies, list)
    assert result.total_processed == len(sensor_data)


def test_failure_prediction_service():
    """Test failure prediction service"""
    simulator = DataSimulator(seed=42)
    equipment = simulator.generate_equipment(2)
    sensor_data = simulator.generate_sensor_data(equipment, days=10, readings_per_day=4)
    
    service = FailurePredictionService()
    
    # Test training
    service.train(sensor_data)
    assert service.is_trained == True
    
    # Test prediction
    probabilities = service.predict_failure_probability(sensor_data[-10:])
    assert len(probabilities) == 10
    assert all(0 <= p <= 1 for p in probabilities)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
