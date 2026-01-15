#!/usr/bin/env python3
"""
Demonstrate the new predictive maintenance approach using real historical data
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.services.predictive_maintenance import PredictiveMaintenanceService
import pandas as pd
from datetime import datetime

def demonstrate_predictive_maintenance():
    """Test the new predictive maintenance system"""
    
    print("🚀 Sentinel2 Predictive Maintenance System")
    print("=" * 50)
    
    # Initialize service
    pm_service = PredictiveMaintenanceService()
    
    # Data file paths
    equipment_file = "Data_Set/equipment_data.csv"
    maintenance_file = "Data_Set/maintenance_log.csv"
    incident_file = "Data_Set/incident_log.csv"
    
    try:
        # Train models with historical data
        print("\n🧠 Training Predictive Models...")
        print("Using historical data from:")
        print(f"  📋 Equipment: {equipment_file}")
        print(f"  🔧 Maintenance: {maintenance_file}")
        print(f"  ⚠️  Incidents: {incident_file}")
        
        training_results = pm_service.train(
            equipment_file, maintenance_file, incident_file
        )
        
        print(f"\n✅ Training Complete!")
        print(f"📊 Training Results:")
        print(f"  🎯 Failure Prediction Accuracy: {training_results['failure_accuracy']:.1%}")
        print(f"  ⏰ RUL Prediction MAE: {training_results['rul_mae']:.1f} days")
        print(f"  💚 Health Score MAE: {training_results['health_mae']:.1f} points")
        print(f"  📈 Training Samples: {training_results['training_samples']}")
        
        # Make predictions
        print(f"\n🔮 Making Predictions...")
        predictions = pm_service.predict_metrics(
            equipment_file, maintenance_file, incident_file
        )
        
        print(f"\n📋 Predictive Analysis Results:")
        print("-" * 80)
        
        for pred in predictions:
            risk_level = "🟢 LOW" if pred.failure_probability < 0.3 else "🟡 MEDIUM" if pred.failure_probability < 0.7 else "🔴 HIGH"
            health_status = "💚 EXCELLENT" if pred.health_score > 80 else "💛 GOOD" if pred.health_score > 60 else "🧠 FAIR" if pred.health_score > 40 else "❌ POOR"
            
            print(f"\n🏭 Equipment: {pred.equipment_id}")
            print(f"  🎯 Failure Risk: {risk_level} ({pred.failure_probability:.1%})")
            print(f"  💚 Health Score: {health_status} ({pred.health_score:.1f}/100)")
            print(f"  ⏰ RUL: {pred.rul_days} days")
            print(f"  📊 Confidence: {pred.confidence_score:.1%}")
            
            print(f"  📈 Key Factors:")
            for factor, value in pred.contributing_factors.items():
                print(f"    • {factor.replace('_', ' ').title()}: {value:.2f}")
        
        # Show feature importance
        print(f"\n🔍 Feature Importance Analysis:")
        print("-" * 80)
        
        importance = pm_service.get_feature_importance()
        
        for model_name, features in importance.items():
            print(f"\n📊 {model_name.replace('_', ' ').title()}:")
            # Sort features by importance
            sorted_features = sorted(features.items(), key=lambda x: x[1], reverse=True)
            for feature, importance_score in sorted_features[:5]:  # Top 5 features
                print(f"  🎯 {feature.replace('_', ' ').title()}: {importance_score:.3f}")
        
        # Export predictions to CSV
        print(f"\n💾 Exporting Results...")
        
        predictions_data = []
        for pred in predictions:
            predictions_data.append({
                'equipment_id': pred.equipment_id,
                'rul_days': pred.rul_days,
                'failure_probability': pred.failure_probability,
                'health_score': pred.health_score,
                'confidence_score': pred.confidence_score,
                'last_updated': pred.last_updated,
                'risk_level': 'HIGH' if pred.failure_probability > 0.7 else 'MEDIUM' if pred.failure_probability > 0.3 else 'LOW'
            })
        
        predictions_df = pd.DataFrame(predictions_data)
        predictions_df.to_csv('Data_Set/predictive_metrics.csv', index=False)
        
        print(f"✅ Results exported to Data_Set/predictive_metrics.csv")
        
        # Show summary statistics
        print(f"\n📊 Summary Statistics:")
        print("-" * 40)
        
        high_risk = [p for p in predictions if p.failure_probability > 0.7]
        medium_risk = [p for p in predictions if 0.3 <= p.failure_probability <= 0.7]
        low_risk = [p for p in predictions if p.failure_probability < 0.3]
        
        print(f"🔴 High Risk Equipment: {len(high_risk)}")
        print(f"🟡 Medium Risk Equipment: {len(medium_risk)}")
        print(f"🟢 Low Risk Equipment: {len(low_risk)}")
        
        if high_risk:
            print(f"\n⚠️  HIGH RISK EQUIPMENT - Immediate Attention Required:")
            for pred in high_risk:
                print(f"  🚨 {pred.equipment_id}: RUL {pred.rul_days} days, Health {pred.health_score:.1f}")
        
        avg_health = sum(p.health_score for p in predictions) / len(predictions)
        avg_rul = sum(p.rul_days for p in predictions) / len(predictions)
        
        print(f"\n📈 Fleet Overview:")
        print(f"  💚 Average Health Score: {avg_health:.1f}/100")
        print(f"  ⏰ Average RUL: {avg_rul:.1f} days")
        print(f"  🎯 Average Failure Risk: {sum(p.failure_probability for p in predictions) / len(predictions):.1%}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    demonstrate_predictive_maintenance()
