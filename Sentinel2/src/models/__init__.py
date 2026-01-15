# Models package for new predictive maintenance approach
from .predictive_schemas import (
    EquipmentDetails,
    MaintenanceLog,
    IncidentRecord,
    PredictiveMetrics,
    AssetFeatures,
    AssetCriticality,
    EquipmentStatus,
    ServiceType,
    ServiceCategory,
    IncidentType,
    Severity
)

__all__ = [
    "EquipmentDetails",
    "MaintenanceLog", 
    "IncidentRecord",
    "PredictiveMetrics",
    "AssetFeatures",
    "AssetCriticality",
    "EquipmentStatus",
    "ServiceType",
    "ServiceCategory", 
    "IncidentType",
    "Severity"
]
