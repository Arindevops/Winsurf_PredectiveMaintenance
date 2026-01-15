#!/usr/bin/env python3
"""
Test Enhanced Prediction with Debug
"""

import asyncio
import sys
import os

# Add paths
sys.path.append(os.path.join(os.path.dirname(__file__), 'google_adk'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.config import config
from src.services.predictive_maintenance import PredictiveMaintenanceService

async def test_enhanced_prediction():
    print("🔍 Testing Enhanced Prediction...")
    print(f"📋 Config GOOGLE_ADK_ENABLED: {config.GOOGLE_ADK_ENABLED}")
    
    # Initialize service
    pm_service = PredictiveMaintenanceService()
    
    # Train models (quick)
    print("🧠 Training models...")
    training_results = pm_service.train(
        "Data_Set/equipment_data.csv",
        "Data_Set/maintenance_log.csv", 
        "Data_Set/incident_log.csv"
    )
    
    # Test enhanced prediction
    print("🚀 Testing enhanced prediction for EQP-020...")
    try:
        enhanced_predictions = await pm_service.predict_metrics_enhanced(["EQP-020"])
        print(f"✅ Enhanced prediction result: {enhanced_predictions[0].rul_days} RUL days")
        return True
    except Exception as e:
        print(f"❌ Enhanced prediction failed: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_enhanced_prediction())
    if success:
        print("🎉 Enhanced prediction test successful!")
    else:
        print("❌ Enhanced prediction test failed!")
