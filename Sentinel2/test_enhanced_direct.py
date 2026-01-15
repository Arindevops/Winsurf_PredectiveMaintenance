import asyncio
import sys
import os

# Add paths
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'google_adk'))

from src.services.predictive_maintenance import PredictiveMaintenanceService

async def test_enhanced():
    """Test enhanced prediction directly"""
    print("🔍 Testing enhanced prediction directly...")
    
    pm_service = PredictiveMaintenanceService()
    
    # Train models quickly
    print("🧠 Training models...")
    training_results = pm_service.train(
        "Data_Set/equipment_data.csv",
        "Data_Set/maintenance_log.csv", 
        "Data_Set/incident_log.csv"
    )
    
    if training_results:
        print("✅ Models trained successfully")
        
        # Test enhanced prediction
        print("🚀 Testing enhanced prediction for EQP-001...")
        try:
            predictions = await pm_service.predict_metrics_enhanced(["EQP-001"])
            print(f"✅ Enhanced prediction result: {predictions[0].rul_days} RUL days")
            return True
        except Exception as e:
            print(f"❌ Enhanced prediction failed: {e}")
            return False
    else:
        print("❌ Model training failed")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_enhanced())
    if result:
        print("🎉 Enhanced prediction test successful!")
    else:
        print("❌ Enhanced prediction test failed!")
