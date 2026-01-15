import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
sys.path.append(os.path.dirname(__file__))

from src.services.predictive_maintenance import PredictiveMaintenanceService

# Create service instance
pm_service = PredictiveMaintenanceService()

# Train models to get feature importance
print("🔧 Training models to get feature importance...")
pm_service.train(
    equipment_file="Data_Set/equipment_data.csv",
    maintenance_file="Data_Set/maintenance_log.csv", 
    incident_file="Data_Set/incident_log.csv"
)

# Get feature importance
importance = pm_service.get_feature_importance()

print("\n🎯 HEALTH SCORE FEATURE IMPORTANCE:")
print("=" * 50)
health_importance = importance['health_regressor']
sorted_features = sorted(health_importance.items(), key=lambda x: x[1], reverse=True)

for feature, score in sorted_features:
    print(f"{feature:<30}: {score:.4f}")

print("\n📊 TOP 10 FEATURES FOR HEALTH SCORE:")
print("=" * 50)
for i, (feature, score) in enumerate(sorted_features[:10], 1):
    print(f"{i:2d}. {feature:<30}: {score:.4f}")

print(f"\n🔍 Total features used: {len(sorted_features)}")
