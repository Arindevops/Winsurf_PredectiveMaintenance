from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from enum import Enum

class EquipmentStatus(str, Enum):
    OPERATIONAL = "operational"
    WARNING = "warning"
    MAINTENANCE = "maintenance"
    FAILED = "failed"

class ServiceType(str, Enum):
    SCHEDULED = "scheduled"
    UNSCHEDULED = "unscheduled"

class ServiceCategory(str, Enum):
    PREVENTIVE = "Preventive"
    CORRECTIVE = "Corrective"
    PREDICTIVE = "Predictive"
    EMERGENCY = "Emergency"

class IncidentType(str, Enum):
    FAILURE = "failure"
    NEAR_MISS = "near-miss"
    PERFORMANCE = "performance"
    SAFETY = "safety"

class Severity(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"

class AssetCriticality(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"

class EquipmentDetails(BaseModel):
    """Comprehensive equipment information"""
    id: str = Field(..., description="Unique equipment identifier")
    name: str = Field(..., description="Equipment name")
    status: EquipmentStatus = Field(..., description="Current operational status")
    location: str = Field(..., description="Physical location")
    model: str = Field(..., description="Equipment model number")
    manufacturer: str = Field(..., description="Equipment manufacturer")
    commissioned_date: date = Field(..., description="Date equipment was put into service")
    manufacture_eol: date = Field(..., description="Manufacturer's end-of-life date")
    design_capacity: str = Field(..., description="Design capacity/specification")
    operating_hours: float = Field(..., description="Total operating hours")
    installation_type: str = Field(..., description="Installation type (Fixed/Outdoor/etc)")
    warranty_expiry: date = Field(..., description="Warranty expiration date")
    asset_criticality: AssetCriticality = Field(..., description="Business criticality level")
    environment: str = Field(..., description="Operating environment")

class MaintenanceLog(BaseModel):
    """Maintenance service record"""
    equipment_id: str = Field(..., description="Equipment identifier")
    service_date: datetime = Field(..., description="Service date and time")
    service_type: ServiceType = Field(..., description="Scheduled or unscheduled")
    work_performed: str = Field(..., description="Description of work performed")
    parts_replaced: Optional[str] = Field(None, description="List of parts replaced")
    technician: str = Field(..., description="Technician who performed service")
    service_duration_hours: float = Field(..., description="Time taken to complete service")
    downtime_hours: float = Field(..., description="Equipment downtime during service")
    cost: float = Field(..., description="Total service cost")
    service_notes: str = Field(..., description="Detailed service notes")
    service_category: ServiceCategory = Field(..., description="Type of maintenance")
    compliance_status: str = Field(..., description="Maintenance compliance status")
    next_due_date: date = Field(..., description="Next scheduled service date")

class IncidentRecord(BaseModel):
    """Incident/failure record"""
    equipment_id: str = Field(..., description="Equipment identifier")
    incident_date: datetime = Field(..., description="Incident date and time")
    incident_type: IncidentType = Field(..., description="Type of incident")
    severity: Severity = Field(..., description="Incident severity level")
    description: str = Field(..., description="Incident description")
    root_cause: str = Field(..., description="Identified root cause")
    impact_level: str = Field(..., description="Business impact level")
    downtime_hours: float = Field(..., description="Downtime caused by incident")
    repair_cost: float = Field(..., description="Total repair cost")
    parts_used: Optional[str] = Field(None, description="Parts used for repair")
    technician: str = Field(..., description="Technician who handled incident")
    incident_category: str = Field(..., description="Incident category")
    failure_mode: str = Field(..., description="Failure mode classification")
    prevention_measures: str = Field(..., description="Prevention measures implemented")

class PredictiveMetrics(BaseModel):
    """Derived predictive metrics"""
    equipment_id: str
    rul_days: int = Field(..., description="Remaining Useful Life in days")
    failure_probability: float = Field(..., description="Probability of failure (0-1)")
    health_score: float = Field(..., description="Overall health score (0-100)")
    confidence_score: float = Field(..., description="Prediction confidence (0-1)")
    last_updated: datetime = Field(..., description="When metrics were calculated")
    contributing_factors: Dict[str, float] = Field(..., description="Factors contributing to prediction")
    predictive_eol: Optional[date] = Field(None, description="Predicted end-of-life date based on RUL")
    manufacture_eol: Optional[date] = Field(None, description="Manufacturer specified end-of-life date")

class AssetFeatures(BaseModel):
    """Engineered features for ML model"""
    equipment_id: str
    
    # Asset-based features
    asset_age_days: int
    warranty_expired: bool
    asset_criticality_score: int
    operating_hours_to_date: float
    
    # Maintenance-based features
    maintenance_frequency: float
    time_since_last_service: int
    unscheduled_maintenance_count: int
    total_maintenance_cost: float
    avg_service_duration: float
    compliance_rate: float
    
    # Incident-based features
    incident_frequency: float
    time_since_last_failure: int
    total_incidents: int
    total_failure_cost: float
    near_miss_count: int
    failure_rate: float
    total_failures: int
    
    # Description-based features
    mechanical_issue_score: float = Field(0.0, description="Mechanical issue indicators from descriptions")
    printer_issue_score: float = Field(0.0, description="Printer-specific issue indicators from descriptions")
    severity_score: float = Field(0.0, description="Severity indicators from descriptions")
    root_cause_severity: float = Field(0.0, description="Root cause severity from descriptions")
    description_length: int = Field(0, description="Length of incident description")
    urgency_indicators: int = Field(0, description="Urgency indicators from descriptions")
    recurring_pattern_score: float = Field(0.0, description="Recurring pattern indicators from descriptions")
    
    # Performance-based features
    mtbf: float  # Mean Time Between Failures
    mttr: float  # Mean Time To Repair
    availability: float
    maintenance_cost_per_hour: float
    
    # Environmental stress score
    environment_stress_score: int
    
    # EOL information
    manufacture_eol: Optional[date] = Field(None, description="Manufacturer specified end-of-life date")
