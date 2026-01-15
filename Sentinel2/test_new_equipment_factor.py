#!/usr/bin/env python3
"""
Test script to verify new equipment factor implementation
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from services.predictive_maintenance import PredictiveMaintenanceService
from datetime import datetime

def test_new_equipment_factor():
    """Test the new equipment factor for recent equipment"""
    
    print("🧪 Testing New Equipment Factor Implementation")
    print("=" * 60)
    
    # Initialize service
    pm_service = PredictiveMaintenanceService()
    
    # Train models first
    print("🔧 Training models...")
    training_results = pm_service.train(
        "Data_Set/equipment_data.csv",
        "Data_Set/maintenance_log.csv", 
        "Data_Set/incident_log.csv"
    )
    
    # Test specific new equipment
    new_equipment_ids = ['EQP-024', 'EQP-022', 'EQP-021']  # New printers
    
    print(f"\n📊 Testing predictions for new equipment: {new_equipment_ids}")
    print("-" * 60)
    
    predictions = pm_service.predict_metrics(
        "Data_Set/equipment_data.csv",
        "Data_Set/maintenance_log.csv",
        "Data_Set/incident_log.csv",
        new_equipment_ids
    )
    
    for pred in predictions:
        risk_level = "🟢 LOW" if pred.failure_probability < 0.3 else "🟡 MEDIUM" if pred.failure_probability < 0.7 else "🔴 HIGH"
        
        print(f"\n🏭 Equipment: {pred.equipment_id}")
        print(f"  🎯 Failure Risk: {risk_level} ({pred.failure_probability:.1%})")
        print(f"  💚 Health Score: {pred.health_score:.1f}/100")
        print(f"  ⏰ RUL: {pred.rul_days} days")
        print(f"  📊 Confidence: {pred.confidence_score:.1%}")
        
        # Show contributing factors
        if hasattr(pred, 'contributing_factors') and pred.contributing_factors:
            print(f"  🔧 Contributing Factors:")
            for factor, value in pred.contributing_factors.items():
                if factor == 'new_equipment_bonus' and value < 1.0:
                    print(f"    ✨ {factor}: {value} (New Equipment Bonus Applied)")
                else:
                    print(f"    • {factor}: {value:.3f}")

if __name__ == "__main__":
    test_new_equipment_factor()
