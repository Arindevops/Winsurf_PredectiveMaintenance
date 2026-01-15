import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor, IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, mean_absolute_error
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from dataclasses import dataclass
import warnings
import sys
import os
import re
from collections import Counter

# Add Google ADK to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '..', '..', 'google_adk'))

# Import configuration
from src.config import config

# Define file paths constants
EQUIPMENT_FILE = os.path.join(config.DATA_SET_PATH, "equipment_data.csv")
MAINTENANCE_FILE = os.path.join(config.DATA_SET_PATH, "maintenance_log.csv")
INCIDENT_FILE = os.path.join(config.DATA_SET_PATH, "incident_log.csv")

# Google ADK availability will be checked at runtime
GOOGLE_ADK_AVAILABLE = None

def check_google_adk_availability():
    """Check Google ADK availability at runtime"""
    global GOOGLE_ADK_AVAILABLE
    if GOOGLE_ADK_AVAILABLE is None:
        try:
            # Add google_adk to Python path dynamically
            google_adk_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '..', '..', 'google_adk')
            if google_adk_path not in sys.path:
                sys.path.insert(0, google_adk_path)
                print(f"🔍 Added Google ADK path: {google_adk_path}")
            
            # Try imports with detailed error reporting
            print("🔍 Attempting Google ADK imports...")
            from google_adk.integration import EnhancedPredictiveMaintenance
            from google_adk.config.agent_config import AgentConfig
            GOOGLE_ADK_AVAILABLE = True
            print("✅ Google ADK is available at runtime")
            return True
            
        except ImportError as e:
            GOOGLE_ADK_AVAILABLE = False
            print(f"❌ Google ADK import failed: {e}")
            print(f"❌ Python path: {sys.path[:3]}...")  # Show first few paths
            return False
        except Exception as e:
            GOOGLE_ADK_AVAILABLE = False
            print(f"❌ Google ADK initialization failed: {e}")
            return False
    
    return GOOGLE_ADK_AVAILABLE
warnings.filterwarnings('ignore')

# LSTM/Deep Learning imports - temporarily disabled due to installation issues
try:
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout, Input
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.callbacks import EarlyStopping
    from tensorflow.keras.utils import to_categorical
    DEEP_LEARNING_AVAILABLE = True
    print("🧠 TensorFlow/Keras available for LSTM models")
except ImportError:
    DEEP_LEARNING_AVAILABLE = False
    print("⚠️ TensorFlow not available, using traditional ML only")

from ..models.predictive_schemas import (
    EquipmentDetails, MaintenanceLog, IncidentRecord, 
    AssetFeatures, PredictiveMetrics, AssetCriticality, Severity
)

class PredictiveMaintenanceService:
    """Enhanced predictive maintenance service with description analysis"""
    
    def __init__(self):
        self.failure_classifier = RandomForestClassifier(n_estimators=100, random_state=42)
        self.rul_regressor = GradientBoostingRegressor(n_estimators=100, random_state=42)
        self.health_regressor = GradientBoostingRegressor(n_estimators=100, random_state=42)
        self.isolation_forest = IsolationForest(n_estimators=100, contamination=0.05, random_state=42)
        self.scaler = StandardScaler()  # For traditional ML models
        self.sensor_scaler = StandardScaler()  # For Isolation Forest sensor features
        self.is_trained = False
        self.feature_columns = []
        
        # LSTM model attributes
        self.use_lstm = DEEP_LEARNING_AVAILABLE  # Enable LSTM if TensorFlow is available
        self.lstm_failure_model = None
        self.lstm_rul_model = None
        self.lstm_health_model = None
        
        # Isolation Forest specific attributes
        self.sensor_feature_columns = []
        self.isolation_forest_trained = False
        
        # ML-based semantic analysis instead of hardcoded keywords (temporarily disabled)
        # self.severity_classifier = MultinomialNB()  # Will be trained on incident descriptions
        # self.root_cause_analyzer = TfidfVectorizer()   # Will learn patterns from data
        
        # Legacy keywords for backward compatibility (will be deprecated)
        self.mechanical_keywords = [
            'stuck', 'jammed', 'jammed', 'seized', 'frozen', 'grinding', 
            'noise', 'vibration', 'overheating', 'leaking', 'broken', 
            'cracked', 'warped', 'failed', 'malfunction'
        ]

        self.printer_keywords = [
            'nozzle', 'extruder', 'bed', 'layer', 'print', 'filament', 
            'clogged', 'adhesion', 'warping', 'jamming', 'stuck', 'printer'
        ]

        self.severity_keywords = {
            'critical': 3, 'emergency': 3, 'catastrophic': 3, 'severe': 2,
            'major': 2, 'high': 2, 'moderate': 1, 'medium': 1,
            'minor': 0.5, 'low': 0.5, 'slight': 0.5
        }
        
        # Note: root_cause_keywords removed - will use ML-based analysis
    
    def analyze_incident_description(self, description: str, root_cause: str = "") -> Dict[str, float]:
        """Analyze incident description and root cause for ML features"""
        if pd.isna(description):
            description = ""
        if pd.isna(root_cause):
            root_cause = ""
            
        description_lower = description.lower()
        root_cause_lower = root_cause.lower()
        
        features = {
            'mechanical_issue_score': 0.0,
            'printer_issue_score': 0.0,
            'severity_score': 0.0,
            'root_cause_severity': 0.0,
            'description_length': len(description.split()),
            'urgency_indicators': 0.0,
            'recurring_pattern_score': 0.0
        }
        
        # Count mechanical keywords
        mechanical_matches = sum(1 for word in self.mechanical_keywords if word in description_lower)
        features['mechanical_issue_score'] = min(1.0, mechanical_matches * 0.2)
        
        # Count printer-specific keywords
        printer_matches = sum(1 for word in self.printer_keywords if word in description_lower)
        features['printer_issue_score'] = min(1.0, printer_matches * 0.25)
        
        # Extract severity from description
        for severity_word, score in self.severity_keywords.items():
            if severity_word in description_lower:
                features['severity_score'] = max(features['severity_score'], score / 3.0)
        
        # Enhanced: Semantic root cause analysis
        root_cause_severity = self._analyze_root_cause_semantically(root_cause_lower)
        features['root_cause_severity'] = root_cause_severity
        
        # Count urgency indicators
        urgency_words = ['urgent', 'immediate', 'critical', 'emergency', 'asap', 'stop']
        features['urgency_indicators'] = sum(1 for word in urgency_words if word in description_lower)
        
        # Check for recurring patterns
        recurring_words = ['again', 'repeat', 'frequent', 'continuous', 'always']
        features['recurring_pattern_score'] = sum(1 for word in recurring_words if word in description_lower)
        
        return features
    
    def get_component_specific_analysis(self, equipment_id: str, description: str, root_cause: str) -> Dict[str, str]:
        """Enhanced component-specific analysis for detailed issue identification"""
        if pd.isna(description):
            description = ""
        if pd.isna(root_cause):
            root_cause = ""
            
        description_lower = description.lower()
        root_cause_lower = root_cause.lower()
        
        # Component identification
        affected_components = []
        issue_types = []
        specific_problems = []
        recommended_actions = []
        
        # Component detection patterns
        component_patterns = {
            'nozzle': ['nozzle', 'nozzle_clogging', 'nozzle_jam', 'nozzle_blockage'],
            'extruder': ['extruder', 'extruder_jam', 'extruder_blockage', 'extruder_clog'],
            'print_bed': ['bed', 'print_bed', 'heated_bed', 'bed_adhesion'],
            'filament': ['filament', 'filament_jam', 'filament_clog', 'filament_feed'],
            'hotend': ['hotend', 'hot_end', 'heater', 'heating_element'],
            'cooling': ['fan', 'cooling', 'cooling_fan', 'heat_sink'],
            'motion': ['motor', 'stepper', 'axis', 'belt', 'pulley', 'bearing'],
            'electronics': ['board', 'controller', 'sensor', 'thermistor', 'power_supply']
        }
        
        # Issue type detection
        issue_patterns = {
            'clogging': ['clog', 'clogged', 'clogging', 'blockage', 'blocked', 'obstruction'],
            'jamming': ['jam', 'jammed', 'jamming', 'stuck', 'seized', 'frozen'],
            'wear': ['wear', 'worn', 'wearing', 'degradation', 'deteriorated'],
            'overheating': ['overheat', 'overheated', 'overheating', 'hot', 'heating'],
            'misalignment': ['misalignment', 'misaligned', 'offset', 'skew', 'drift'],
            'contamination': ['dirt', 'debris', 'contamination', 'foreign', 'impurity'],
            'mechanical_failure': ['broken', 'cracked', 'failed', 'failure', 'broke']
        }
        
        # Detect affected components
        for component, patterns in component_patterns.items():
            if any(pattern in description_lower or pattern in root_cause_lower for pattern in patterns):
                affected_components.append(component)
        
        # Detect issue types
        for issue_type, patterns in issue_patterns.items():
            if any(pattern in description_lower or pattern in root_cause_lower for pattern in patterns):
                issue_types.append(issue_type)
        
        # Specific problem identification
        if 'nozzle' in affected_components and 'clogging' in issue_types:
            specific_problems.append("Nozzle clogging detected - filament flow obstruction")
            recommended_actions.append("Clean nozzle with appropriate cleaning filament")
            recommended_actions.append("Check filament quality and diameter consistency")
            recommended_actions.append("Verify nozzle temperature settings")
        
        if 'extruder' in affected_components and 'jamming' in issue_types:
            specific_problems.append("Extruder jam - filament feeding mechanism blocked")
            recommended_actions.append("Inspect extruder gear for filament debris")
            recommended_actions.append("Check extruder motor torque and alignment")
            recommended_actions.append("Verify filament path is clear")
        
        if 'print_bed' in affected_components:
            specific_problems.append("Print bed issue - adhesion or leveling problems")
            recommended_actions.append("Clean print bed surface")
            recommended_actions.append("Check bed leveling calibration")
            recommended_actions.append("Verify bed temperature settings")
        
        if 'overheating' in issue_types:
            specific_problems.append("Overheating detected - thermal management issue")
            recommended_actions.append("Check cooling fan operation")
            recommended_actions.append("Verify temperature sensor accuracy")
            recommended_actions.append("Inspect heat sink and thermal paste")
        
        if 'wear' in issue_types:
            specific_problems.append("Component wear detected - aging or usage-related degradation")
            recommended_actions.append("Schedule component inspection and replacement")
            recommended_actions.append("Check maintenance records for part lifecycle")
            recommended_actions.append("Consider upgrading to higher durability components")
        
        # Generate detailed analysis
        analysis = {
            'equipment_id': equipment_id,
            'affected_components': affected_components if affected_components else ['general'],
            'issue_types': issue_types if issue_types else ['unknown'],
            'specific_problems': specific_problems if specific_problems else ['General performance issue detected'],
            'recommended_actions': recommended_actions if recommended_actions else ['Schedule general inspection'],
            'urgency_level': self._determine_urgency_level(description_lower, root_cause_lower),
            'estimated_downtime': self._estimate_downtime(affected_components, issue_types),
            'parts_needed': self._identify_parts_needed(affected_components, issue_types),
            'skill_level_required': self._determine_skill_level(affected_components, issue_types)
        }
        
        return analysis
    
    def _determine_urgency_level(self, description: str, root_cause: str) -> str:
        """Determine urgency level based on description and root cause"""
        urgency_indicators = ['urgent', 'immediate', 'critical', 'emergency', 'stop', 'severe']
        
        if any(indicator in description or indicator in root_cause for indicator in urgency_indicators):
            return 'HIGH'
        elif 'fail' in description or 'broken' in description or 'severe' in root_cause:
            return 'HIGH'
        elif 'wear' in description or 'degradation' in root_cause:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def _estimate_downtime(self, components: List[str], issues: List[str]) -> str:
        """Estimate potential downtime for repairs"""
        if 'nozzle' in components or 'extruder' in components:
            return '2-4 hours'
        elif 'print_bed' in components:
            return '1-2 hours'
        elif 'electronics' in components:
            return '4-8 hours'
        elif 'motion' in components:
            return '3-6 hours'
        else:
            return '1-3 hours'
    
    def _identify_parts_needed(self, components: List[str], issues: List[str]) -> List[str]:
        """Identify potential parts needed for repair"""
        parts_needed = []
        
        if 'nozzle' in components:
            if 'wear' in issues:
                parts_needed.append('Replacement nozzle (0.4mm)')
            else:
                parts_needed.append('Cleaning filament')
                parts_needed.append('Nozzle cleaning kit')
        
        if 'extruder' in components:
            parts_needed.append('Extruder gear inspection')
            parts_needed.append('Filament guide tube')
        
        if 'print_bed' in components:
            parts_needed.append('Bed adhesion sheets')
            parts_needed.append('Leveling tools')
        
        if 'cooling' in components:
            parts_needed.append('Replacement cooling fan')
            parts_needed.append('Thermal paste')
        
        return parts_needed if parts_needed else ['General maintenance kit']
    
    def _determine_skill_level(self, components: List[str], issues: List[str]) -> str:
        """Determine required skill level for repairs"""
        if 'electronics' in components:
            return 'Advanced (Technical Specialist)'
        elif 'nozzle' in components or 'extruder' in components:
            return 'Intermediate (Experienced Technician)'
        elif 'print_bed' in components:
            return 'Basic (Operator Level)'
        else:
            return 'Intermediate (Experienced Technician)'
    
    def _analyze_root_cause_semantically(self, root_cause: str) -> float:
        """Simplified semantic analysis for root cause severity"""
        if not root_cause:
            return 0.0
        
        root_cause_lower = root_cause.lower()
        
        # High severity indicators
        high_severity_words = ['catastrophic', 'seizure', 'rupture', 'failure', 'critical', 'emergency', 'bearing', 'motor', 'nozzle', 'clogging', 'clogged']
        medium_severity_words = ['degradation', 'wear', 'overheating', 'breakdown', 'burnout', 'misalignment', 'stuck', 'jammed']
        low_severity_words = ['detected', 'drop', 'reduction', 'drift', 'switch']
        
        if any(word in root_cause_lower for word in high_severity_words):
            return 0.8
        elif any(word in root_cause_lower for word in medium_severity_words):
            return 0.5
        elif any(word in root_cause_lower for word in low_severity_words):
            return 0.3
        else:
            return 0.2  # Default moderate severity for unknown patterns
    
    def get_component_specific_analysis(self, equipment_id: str, description: str, root_cause: str) -> Dict[str, str]:
        """Enhanced component-specific analysis for detailed issue identification"""
        if pd.isna(description):
            description = ""
        if pd.isna(root_cause):
            root_cause = ""
            
        description_lower = description.lower()
        root_cause_lower = root_cause.lower()
    
    def load_data_from_csv(self, equipment_file: str, maintenance_file: str, incident_file: str):
        """Load data from CSV files"""
        try:
            # Load data
            equipment_df = pd.read_csv(equipment_file)
            maintenance_df = pd.read_csv(maintenance_file)
            incident_df = pd.read_csv(incident_file)
            
            # Convert date columns with error handling
            try:
                equipment_df['commissioned_date'] = pd.to_datetime(equipment_df['commissioned_date'])
            except Exception as e:
                print(f"⚠️ Error parsing commissioned_date: {e}")
                equipment_df['commissioned_date'] = pd.to_datetime('2021-01-01')
                
            try:
                equipment_df['manufacture_eol'] = pd.to_datetime(equipment_df['manufacture_eol'], format='mixed', errors='coerce')
            except Exception as e:
                print(f"⚠️ Error parsing manufacture_eol: {e}")
                equipment_df['manufacture_eol'] = None
                
            try:
                equipment_df['warranty_expiry'] = pd.to_datetime(equipment_df['warranty_expiry'], format='mixed', errors='coerce')
            except Exception as e:
                print(f"⚠️ Error parsing warranty_expiry: {e}")
                equipment_df['warranty_expiry'] = pd.to_datetime('2025-01-01')
            
            # Convert numeric columns
            try:
                equipment_df['operating_hours'] = pd.to_numeric(equipment_df['operating_hours'], errors='coerce').fillna(0)
            except Exception as e:
                print(f"⚠️ Error converting operating_hours: {e}")
                equipment_df['operating_hours'] = 0
            
            maintenance_df['service_date'] = pd.to_datetime(maintenance_df['service_date'])
            maintenance_df['next_due_date'] = pd.to_datetime(maintenance_df['next_due_date'])
            
            incident_df['incident_date'] = pd.to_datetime(incident_df['incident_date'])
            
            return equipment_df, maintenance_df, incident_df
            
        except Exception as e:
            raise Exception(f"Error loading data: {str(e)}")
    
    def extract_features(self, equipment_df: pd.DataFrame, maintenance_df: pd.DataFrame, 
                      incident_df: pd.DataFrame, as_of_date: datetime = None) -> List[AssetFeatures]:
        """Extract predictive features from historical data"""
        
        if as_of_date is None:
            as_of_date = datetime.now()
            
        features = []
        
        for _, equipment in equipment_df.iterrows():
            equipment_id = equipment['id']
            
            # Asset-based features
            asset_age_days = (as_of_date - equipment['commissioned_date']).days
            warranty_expired = as_of_date > equipment['warranty_expiry']
            criticality_scores = {'Low': 1, 'Medium': 2, 'High': 3, 'Critical': 4}
            asset_criticality_score = criticality_scores.get(equipment['asset_criticality'], 2)
            
            # Maintenance analysis
            equipment_maintenance = maintenance_df[maintenance_df['equipment_id'] == equipment_id].copy()
            
            if len(equipment_maintenance) > 0:
                equipment_maintenance = equipment_maintenance.sort_values('service_date')
                last_service = equipment_maintenance.iloc[-1]
                time_since_last_service = (as_of_date - last_service['service_date']).days
                
                maintenance_frequency = len(equipment_maintenance) / max(asset_age_days / 365.25, 1)
                unscheduled_count = len(equipment_maintenance[equipment_maintenance['service_type'] == 'unscheduled'])
                total_maintenance_cost = equipment_maintenance['cost'].sum()
                avg_service_duration = equipment_maintenance['service_duration_hours'].mean()
                compliance_rate = len(equipment_maintenance[equipment_maintenance['compliance_status'] == 'Compliant']) / len(equipment_maintenance)
            else:
                time_since_last_service = asset_age_days
                maintenance_frequency = 0
                unscheduled_count = 0
                total_maintenance_cost = 0
                avg_service_duration = 0
                compliance_rate = 1.0
            
            # Incident analysis with description analysis
            equipment_incidents = incident_df[incident_df['equipment_id'] == equipment_id].copy()
            
            if len(equipment_incidents) > 0:
                equipment_incidents = equipment_incidents.sort_values('incident_date')
                last_incident = equipment_incidents.iloc[-1]
                time_since_last_failure = (as_of_date - last_incident['incident_date']).days
                
                failure_incidents = equipment_incidents[equipment_incidents['incident_type'] == 'failure']
                total_incidents = len(equipment_incidents)
                total_failures = len(failure_incidents)
                near_miss_count = len(equipment_incidents[equipment_incidents['incident_type'] == 'near-miss'])
                total_failure_cost = failure_incidents['repair_cost'].sum() if len(failure_incidents) > 0 else 0
                
                # Analyze all incident descriptions and root causes
                description_features = []
                root_cause_features = []
                
                for _, incident in equipment_incidents.iterrows():
                    desc_features = self.analyze_incident_description(
                        incident.get('description', ''), 
                        incident.get('root_cause', '')
                    )
                    description_features.append(desc_features)
                
                # Aggregate description features
                total_mechanical_issues = sum(f['mechanical_issue_score'] for f in description_features)
                total_printer_issues = sum(f['printer_issue_score'] for f in description_features)
                avg_severity_score = np.mean([f['severity_score'] for f in description_features])
                max_root_cause_severity = max([f['root_cause_severity'] for f in description_features])
                total_urgency_indicators = sum(f['urgency_indicators'] for f in description_features)
                avg_recurring_pattern = np.mean([f['recurring_pattern_score'] for f in description_features])
                avg_description_length = int(np.mean([f['description_length'] for f in description_features]))
                
                # Calculate MTBF and MTTR
                if total_failures > 1:
                    failure_dates = sorted(failure_incidents['incident_date'].tolist())
                    time_diffs = [(failure_dates[i] - failure_dates[i-1]).days for i in range(1, len(failure_dates))]
                    mtbf = np.mean(time_diffs) if time_diffs else asset_age_days
                    mttr = failure_incidents['downtime_hours'].mean()
                else:
                    mtbf = asset_age_days
                    mttr = failure_incidents['downtime_hours'].mean() if len(failure_incidents) > 0 else 0
                
                failure_rate = total_failures / (asset_age_days / 365.25) if asset_age_days > 0 else 0
                incident_frequency = total_incidents / (asset_age_days / 365.25) if asset_age_days > 0 else 0
            else:
                time_since_last_failure = asset_age_days
                total_incidents = 0
                total_failures = 0
                near_miss_count = 0
                total_failure_cost = 0
                mtbf = asset_age_days
                mttr = 0
                failure_rate = 0
                incident_frequency = 0
                
                # Default values for description features
                total_mechanical_issues = 0
                total_printer_issues = 0
                avg_severity_score = 0
                max_root_cause_severity = 0
                total_urgency_indicators = 0
                avg_recurring_pattern = 0
                avg_description_length = 0
            
            # Performance metrics
            total_downtime = equipment_incidents['downtime_hours'].sum() if len(equipment_incidents) > 0 else 0
            total_operating_time = asset_age_days * 24  # Assuming 24/7 operation
            availability = max(0, (total_operating_time - total_downtime) / total_operating_time) if total_operating_time > 0 else 0
            maintenance_cost_per_hour = total_maintenance_cost / max(equipment['operating_hours'], 1)
            
            # Environmental stress score
            environment_scores = {
                'Indoor': 1, 'Outdoor': 3, 'Rooftop': 4, 
                'Panel': 1, 'Fixed': 2
            }
            environment_stress_score = environment_scores.get(equipment['environment'], 2)
            
            # Create feature object with enhanced description analysis
            feature = AssetFeatures(
                equipment_id=equipment_id,
                asset_age_days=asset_age_days,
                warranty_expired=warranty_expired,
                asset_criticality_score=asset_criticality_score,
                operating_hours_to_date=equipment['operating_hours'],
                maintenance_frequency=maintenance_frequency,
                time_since_last_service=time_since_last_service,
                unscheduled_maintenance_count=unscheduled_count,
                total_maintenance_cost=total_maintenance_cost,
                avg_service_duration=avg_service_duration,
                compliance_rate=compliance_rate,
                incident_frequency=incident_frequency,
                time_since_last_failure=time_since_last_failure,
                total_incidents=total_incidents,
                total_failure_cost=total_failure_cost,
                near_miss_count=near_miss_count,
                failure_rate=failure_rate,
                mtbf=mtbf,
                mttr=mttr,
                availability=availability,
                maintenance_cost_per_hour=maintenance_cost_per_hour,
                environment_stress_score=environment_stress_score,
                total_failures=total_failures,
                manufacture_eol=equipment['manufacture_eol'] if not pd.isna(equipment['manufacture_eol']) else None,
                
                # Enhanced description-based features
                mechanical_issue_score=total_mechanical_issues,
                printer_issue_score=total_printer_issues,
                severity_score=avg_severity_score,
                root_cause_severity=max_root_cause_severity,
                description_length=avg_description_length,
                urgency_indicators=total_urgency_indicators,
                recurring_pattern_score=avg_recurring_pattern
            )
            
            # Debug output for specific equipment
            if equipment_id in ['EQP-020', 'EQP-022', 'EQP-026']:
                print(f"🔍 {equipment_id} Feature Analysis:")
                print(f"  Mechanical Issues: {total_mechanical_issues}")
                print(f"  Printer Issues: {total_printer_issues}")
                print(f"  Severity Score: {avg_severity_score}")
                print(f"  Root Cause Severity: {max_root_cause_severity}")
                print(f"  Description Length: {avg_description_length}")
                print(f"  Urgency Indicators: {total_urgency_indicators}")
                print(f"  Recurring Pattern: {avg_recurring_pattern}")
                print(f"  Incident Frequency: {incident_frequency}")
                print(f"  Failure Rate: {failure_rate}")
                print(f"  Asset Age: {asset_age_days}")
                print(f"  Compliance Rate: {compliance_rate}")
                print(f"  Availability: {availability}")
                print(f"  Total Incidents: {total_incidents}")
                print(f"  Time Since Last Failure: {time_since_last_failure}")
                
                # Show incident details
                if len(equipment_incidents) > 0:
                    print(f"  Incident Details:")
                    for _, incident in equipment_incidents.iterrows():
                        desc_analysis = self.analyze_incident_description(
                            incident.get('description', ''), 
                            incident.get('root_cause', '')
                        )
                        print(f"    - {incident['incident_date']}: {incident['description']}")
                        print(f"      Root Cause: {incident['root_cause']}")
                        print(f"      Analysis: {desc_analysis}")
            
            features.append(feature)
            
        return features
    
    def prepare_training_data(self, features: List[AssetFeatures]) -> Tuple[pd.DataFrame, Dict]:
        """Prepare features and labels for ML training"""
        
        # Convert to DataFrame
        feature_dicts = []
        for feature in features:
            feature_dict = feature.dict()
            feature_dicts.append(feature_dict)
        
        df = pd.DataFrame(feature_dicts)
        
        # Add total_failures column to DataFrame if missing
        if 'total_failures' not in df.columns:
            df['total_failures'] = [f.total_failures for f in features]
            print(f"✅ Added 'total_failures' column to DataFrame")
        else:
            print(f"✅ 'total_failures' column already exists in DataFrame")
        
        # Add manufacture_eol column to DataFrame if missing
        if 'manufacture_eol' not in df.columns:
            df['manufacture_eol'] = [f.manufacture_eol for f in features]
            print(f"✅ Added 'manufacture_eol' column to DataFrame")
        else:
            print(f"✅ 'manufacture_eol' column already exists in DataFrame")
        
        # Debug: Check if total_failures is actually in the DataFrame
        print(f"🔍 DataFrame columns: {list(df.columns)}")
        print(f"🔍 total_failures in DataFrame: {'total_failures' in df.columns}")
        print(f"🔍 total_failures values: {df['total_failures'].tolist() if 'total_failures' in df.columns else 'N/A'}")
        
        # Create labels based on historical patterns (enhanced with description analysis)
        labels = {
            'failure_probability': [],
            'rul_days': [],
            'health_score': []
        }
        
        for _, row in df.iterrows():
            # Failure probability based on incident frequency and recency (enhanced)
            base_failure_prob = min(0.9, row['failure_rate'] / 12)  # Normalize to monthly
            
            # Enhanced: Add minimum base probability for equipment with severity incidents
            if row['root_cause_severity'] > 0.7 and base_failure_prob < 0.08:
                base_failure_prob = 0.08  # Minimum 8% for equipment with high severity root causes
                print(f"🔧 Applied high severity minimum for {row.get('equipment_id', 'unknown')}: {base_failure_prob:.3f}")
            elif row['root_cause_severity'] > 0.5 and base_failure_prob < 0.05:
                base_failure_prob = 0.05  # Minimum 5% for equipment with moderate/severe root causes
                print(f"🔧 Applied moderate severity minimum for {row.get('equipment_id', 'unknown')}: {base_failure_prob:.3f}")
            elif row['printer_issue_score'] > 0.3 and base_failure_prob < 0.03:
                base_failure_prob = 0.03  # Minimum 3% for equipment with printer issues
                print(f"🔧 Applied printer minimum for {row.get('equipment_id', 'unknown')}: {base_failure_prob:.3f}")
            elif row['severity_score'] > 1.0 and base_failure_prob < 0.04:
                base_failure_prob = 0.04  # Minimum 4% for equipment with medium severity incidents
                print(f"🔧 Applied incident severity minimum for {row.get('equipment_id', 'unknown')}: {base_failure_prob:.3f}")
            
            # Note: Removed artificial training multipliers to let ML learn naturally
            # The ML model should learn patterns from enhanced features, not artificial boosts
            
            # Debug for EQP-001 and EQP-022
            if row.get('equipment_id') in ['EQP-001', 'EQP-022']:
                print(f"🔍 {row.get('equipment_id')} Training Debug:")
                print(f"  Failure Rate: {row['failure_rate']}")
                print(f"  Initial Base Prob: {row['failure_rate'] / 12:.3f}")
                print(f"  Root Cause Severity: {row['root_cause_severity']}")
                print(f"  Printer Issue Score: {row['printer_issue_score']}")
                print(f"  Severity Score: {row['severity_score']}")
                print(f"  Mechanical Issue Score: {row['mechanical_issue_score']}")
                print(f"  Final Base Prob: {base_failure_prob:.3f}")
                print(f"  Total Incidents: {row.get('total_incidents', 'N/A')}")
                print(f"  Time Since Last Failure: {row.get('time_since_last_failure', 'N/A')}")
            
            # Adjust for recent incidents
            if row['time_since_last_failure'] < 30:
                base_failure_prob *= 1.5
            elif row['time_since_last_failure'] < 90:
                base_failure_prob *= 1.2
            
            # Adjust for maintenance compliance
            if row['compliance_rate'] < 0.8:
                base_failure_prob *= 1.3
            
            # Adjust for asset age
            if row['asset_age_days'] > (5 * 365):  # Over 5 years
                base_failure_prob *= 1.2
            
            # Enhanced: Adjust for description-based severity
            if row['severity_score'] > 2.0:  # High severity indicators
                base_failure_prob *= 1.3
            elif row['severity_score'] > 1.0:  # Moderate severity
                base_failure_prob *= 1.1
            
            # Enhanced: Adjust for mechanical issues
            if row['mechanical_issue_score'] > 0.5:  # Significant mechanical issues
                base_failure_prob *= 1.2
            
            # Enhanced: Adjust for printer-specific issues
            if row['printer_issue_score'] > 0.3:  # Significant printer issues
                base_failure_prob *= 1.15
            
            # Enhanced: Adjust for root cause severity
            if row['root_cause_severity'] > 2.5:  # Severe root causes
                base_failure_prob *= 1.4
            elif row['root_cause_severity'] > 0.5:  # Moderate root causes (lowered from 1.5)
                base_failure_prob *= 1.2
            
            # Enhanced: Adjust for urgency indicators
            if row['urgency_indicators'] > 0:
                base_failure_prob *= (1.0 + row['urgency_indicators'] * 0.1)
            
            # Enhanced: Adjust for recurring patterns
            if row['recurring_pattern_score'] > 0.5:  # Recurring issues
                base_failure_prob *= 1.25
            
            labels['failure_probability'].append(min(1.0, base_failure_prob))
            
            # RUL estimation based on manufacture EOL and age (enhanced)
            # Use failure_rate to determine if equipment has failure history
            if row['failure_rate'] == 0:
                # New equipment with no failure history - use manufacture EOL if available
                if not pd.isna(row['manufacture_eol']):
                    # Calculate RUL based on actual manufacture EOL
                    current_date = datetime.now().date()
                    manufacture_eol_date = row['manufacture_eol']
                    if isinstance(manufacture_eol_date, datetime):
                        manufacture_eol_date = manufacture_eol_date.date()
                    days_to_manufacture_eol = (manufacture_eol_date - current_date).days
                    default_rul = max(0, days_to_manufacture_eol)
                else:
                    # Fallback to 5 years (1825 days) default lifespan if manufacture_eol is missing
                    default_rul = max(0, 1825 - row['asset_age_days'])
                labels['rul_days'].append(int(default_rul))
            else:
                # Equipment with failure history - calculate based on MTBF (enhanced)
                remaining_life = max(0, row['mtbf'] - row['time_since_last_failure'])
                
                # Enhanced: Adjust RUL based on description severity
                if row['severity_score'] > 2.0:  # High severity reduces RUL
                    remaining_life *= 0.8
                elif row['severity_score'] > 1.0:  # Moderate severity reduces RUL
                    remaining_life *= 0.9
                
                # Enhanced: Adjust RUL based on mechanical issues
                if row['mechanical_issue_score'] > 0.5:  # Mechanical issues reduce RUL
                    remaining_life *= 0.85
                
                # Enhanced: Adjust RUL based on root cause severity
                if row['root_cause_severity'] > 2.5:  # Severe root causes reduce RUL
                    remaining_life *= 0.75
                elif row['root_cause_severity'] > 1.5:  # Moderate root causes reduce RUL
                    remaining_life *= 0.9
                
                labels['rul_days'].append(int(remaining_life))
            
            # Health score (inverse of failure probability with adjustments - enhanced)
            # Use total_failures to determine if equipment has actual failures (not just events/observations)
            failure_incidents = row.get('total_failures', row['total_incidents'])
            
            if failure_incidents == 0:
                # Perfect health for equipment with no actual failures
                health_score = 100.0
                print(f"💯 Perfect health for {row.get('equipment_id', 'unknown')}: 100% (zero failure incidents)")
            else:
                # Calculate health based on failure probability for equipment with failures
                health_score = max(0, min(100, (1 - base_failure_prob) * 100))
            
            # Adjust for maintenance quality
            if row['compliance_rate'] > 0.9:
                health_score = min(100, health_score + 10)
            elif row['compliance_rate'] < 0.7:
                health_score = max(0, health_score - 15)
            
            # Adjust for availability
            if row['availability'] > 0.95:
                health_score = min(100, health_score + 5)
            elif row['availability'] < 0.85:
                health_score = max(0, health_score - 10)
            
            # Enhanced: Adjust health score based on description analysis
            if row['severity_score'] > 1.0:  # High severity reduces health
                health_score = max(0, health_score - 15)
            elif row['severity_score'] > 0.5:  # Moderate severity reduces health
                health_score = max(0, health_score - 8)
            
            # Enhanced: Adjust health score based on mechanical issues
            if row['mechanical_issue_score'] > 0.2:  # Lower threshold for mechanical issues
                health_score = max(0, health_score - 12)
            
            # Enhanced: Adjust health score based on printer issues
            if row['printer_issue_score'] > 0.3:  # Printer issues reduce health
                health_score = max(0, health_score - 10)
            
            # Enhanced: Adjust health score based on root cause severity
            if row['root_cause_severity'] > 0.7:  # Lower threshold for root cause severity
                health_score = max(0, health_score - 10)
            elif row['root_cause_severity'] > 0.4:  # Moderate root cause reduces health
                health_score = max(0, health_score - 5)
            
            # Enhanced: Adjust for urgency indicators
            if row['urgency_indicators'] > 0:
                health_score = max(0, health_score - (row['urgency_indicators'] * 3))
            
            # Enhanced: Remove bonus for equipment with any issues
            if (row['severity_score'] > 0.1 or 
                row['mechanical_issue_score'] > 0.1 or 
                row['printer_issue_score'] > 0.1 or 
                row['root_cause_severity'] > 0.1):
                # No bonus for equipment with actual issues
                pass
            else:
                # Bonus only for truly good descriptions (low severity, no mechanical issues)
                health_score = min(100, health_score + 5)
            
            labels['health_score'].append(health_score)
        
        # Select feature columns for traditional ML (enhanced with description features)
        self.feature_columns = [
            'asset_age_days', 'warranty_expired', 'asset_criticality_score',
            'operating_hours_to_date', 'maintenance_frequency', 'time_since_last_service',
            'unscheduled_maintenance_count', 'total_maintenance_cost', 'avg_service_duration',
            'compliance_rate', 'incident_frequency', 'time_since_last_failure',
            'total_incidents', 'total_failure_cost', 'near_miss_count', 'failure_rate',
            'mtbf', 'mttr', 'availability', 'maintenance_cost_per_hour',
            'environment_stress_score', 'total_failures',
            
            # Enhanced description-based features
            'mechanical_issue_score', 'printer_issue_score', 'severity_score', 
            'root_cause_severity', 'description_length', 'urgency_indicators',
            'recurring_pattern_score'
        ]
        
        return df[self.feature_columns], labels
    
    def prepare_time_series_data(self, equipment_df: pd.DataFrame, maintenance_df: pd.DataFrame, 
                              incident_df: pd.DataFrame, sequence_length: int = 30) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Prepare time series data for LSTM training"""
        if not DEEP_LEARNING_AVAILABLE:
            return None, None, None
            
        print("🔄 Preparing time series data for LSTM...")
        
        # Create sequences for each equipment
        all_sequences = []
        all_rul_targets = []
        all_failure_targets = []
        
        for equipment_id in equipment_df['id'].unique():
            # Get equipment-specific data
            equipment_data = self.get_equipment_time_series(equipment_id, maintenance_df, incident_df)
            
            # Create sequences from historical data
            sequences = []
            rul_targets = []
            failure_targets = []
            
            if len(equipment_data) >= sequence_length + 1:
                for i in range(len(equipment_data) - sequence_length):
                    # Input sequence (sequence_length time steps)
                    sequence_data = equipment_data[i:i+sequence_length]
                    
                    # Target: RUL at end of sequence
                    future_rul = equipment_data[i+sequence_length]['rul_days']
                    rul_targets.append(future_rul)
                    
                    # Target: Failure probability
                    future_failure_prob = equipment_data[i+sequence_length]['failure_probability']
                    failure_targets.append(1 if future_failure_prob > 0.5 else 0)
                    
                    sequences.append(sequence_data)
            
            if len(sequences) > 0:
                all_sequences.extend(sequences)
                all_rul_targets.extend(rul_targets)
                all_failure_targets.extend(failure_targets)
        
        if len(all_sequences) == 0:
            print("⚠️ No time series data available for LSTM training")
            return None, None, None
            
        # Convert to numpy arrays
        X_sequences = np.array(all_sequences)
        y_rul = np.array(all_rul_targets)
        y_failure = np.array(all_failure_targets)
        
        print(f"📊 Prepared {len(X_sequences)} sequences for LSTM training")
        return X_sequences, y_rul, y_failure
    
    def train_lstm_models(self, equipment_file: str, maintenance_file: str, incident_file: str):
        """Train LSTM models using time series data"""
        if not DEEP_LEARNING_AVAILABLE:
            print("⚠️ TensorFlow not available, skipping LSTM training")
            return None
        
        print("🧠 Training LSTM models...")
        
        # Load and prepare data
        equipment_df, maintenance_df, incident_df = self.load_data_from_csv(equipment_file, maintenance_file, incident_file)
        
        # Create time series data
        X_sequences, y_rul, y_failure = self.prepare_time_series_data(equipment_df, maintenance_df, incident_df)
        
        if X_sequences is None:
            return None
        
        # Split data
        X_train, X_test, y_rul_train, y_rul_test = train_test_split(
            X_sequences, y_rul, test_size=0.2, random_state=42
        )
        X_train_fail, X_test_fail, y_failure_train, y_failure_test = train_test_split(
            X_sequences, y_failure, test_size=0.2, random_state=42
        )
        
        # Create and train RUL model
        self.lstm_rul_model = self.create_lstm_model(
            input_shape=(X_train.shape[1], X_train.shape[2]), 
            model_type='rul'
        )
        
        early_stopping = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
        
        self.lstm_rul_model.fit(
            X_train, y_rul_train,
            validation_data=(X_test, y_rul_test),
            epochs=50,
            batch_size=32,
            callbacks=[early_stopping],
            verbose=0
        )
        
        # Create and train failure model
        self.lstm_failure_model = self.create_lstm_model(
            input_shape=(X_train_fail.shape[1], X_train_fail.shape[2]), 
            model_type='failure'
        )
        
        early_stopping_fail = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
        
        self.lstm_failure_model.fit(
            X_train_fail, y_failure_train,
            validation_data=(X_test_fail, y_failure_test),
            epochs=30,
            batch_size=32,
            callbacks=[early_stopping_fail],
            verbose=0
        )
        
        print("✅ LSTM models trained successfully!")
        
        return {
            'lstm_rul_mae': np.mean(np.abs(self.lstm_rul_model.predict(X_test) - y_rul_test)),
            'lstm_failure_accuracy': np.mean(np.round(self.lstm_failure_model.predict(X_test_fail)) == y_failure_test)
        }
    
    def get_equipment_time_series(self, equipment_id: str, maintenance_df: pd.DataFrame, 
                              incident_df: pd.DataFrame) -> List[Dict]:
        """Get time series data for specific equipment"""
        equipment_maintenance = maintenance_df[maintenance_df['equipment_id'] == equipment_id].copy()
        equipment_incidents = incident_df[incident_df['equipment_id'] == equipment_id].copy()
        
        # Sort by date
        equipment_maintenance = equipment_maintenance.sort_values('service_date')
        equipment_incidents = equipment_incidents.sort_values('incident_date')
        
        # Create time series
        time_series = []
        
        # Get all unique dates from maintenance and incidents
        all_dates = set()
        all_dates.update(equipment_maintenance['service_date'].tolist())
        all_dates.update(equipment_incidents['incident_date'].tolist())
        all_dates = sorted(list(all_dates))
        
        for date in all_dates:
            # Find maintenance data for this date
            maint_data = equipment_maintenance[equipment_maintenance['service_date'] == date]
            maint_count = len(maint_data) if len(maint_data) > 0 else 0
            maint_cost = maint_data['cost'].sum() if len(maint_data) > 0 else 0
            
            # Find incident data for this date
            inc_data = equipment_incidents[equipment_incidents['incident_date'] == date]
            failure_count = len(inc_data[inc_data['incident_type'] == 'failure']) if len(inc_data) > 0 else 0
            inc_cost = inc_data['repair_cost'].sum() if len(inc_data) > 0 else 0
            
            # Calculate cumulative metrics up to this date
            cum_maint_count = len(equipment_maintenance[equipment_maintenance['service_date'] <= date])
            cum_failure_count = len(equipment_incidents[(equipment_incidents['incident_date'] <= date) & (equipment_incidents['incident_type'] == 'failure')])
            
            # Calculate derived features
            days_since_start = (date - min(all_dates)).days if all_dates else 0
            maintenance_freq = cum_maint_count / max(1, days_since_start / 365.25) if days_since_start > 0 else 0
            failure_rate = cum_failure_count / max(1, days_since_start / 365.25) if days_since_start > 0 else 0
            
            # Create time series entry
            time_series_entry = {
                'date': date,
                'maintenance_count': maint_count,
                'maintenance_cost': maint_cost,
                'failure_count': failure_count,
                'failure_cost': inc_cost,
                'cumulative_maintenance': cum_maint_count,
                'cumulative_failures': cum_failure_count,
                'days_since_start': days_since_start,
                'maintenance_frequency': maintenance_freq,
                'failure_rate': failure_rate,
                # Will be calculated later based on future data
                'rul_days': 0,  # Placeholder
                'failure_probability': 0  # Placeholder
            }
            
            time_series.append(time_series_entry)
        
        return time_series
    
    def train(self, equipment_file: str, maintenance_file: str, incident_file: str):
        """Train predictive models using historical data"""
        
        print("🧠 Loading historical data...")
        equipment_df, maintenance_df, incident_df = self.load_data_from_csv(
            equipment_file, maintenance_file, incident_file
        )
        
        print("📊 Extracting predictive features...")
        features = self.extract_features(equipment_df, maintenance_df, incident_df)
        
        print("🔧 Preparing training data...")
        X, y = self.prepare_training_data(features)
        
        # Debug: Check if total_failures column exists in X
        if 'total_failures' not in X.columns:
            print(f" ERROR: 'total_failures' column missing from DataFrame!")
            print(f" Available columns: {list(X.columns)}")
            print(f" Expected columns: {self.feature_columns}")
            # Add total_failures if missing
            if 'total_failures' in y and 'total_failures' not in X.columns:
                X['total_failures'] = y['total_failures']
                print(f" Added 'total_failures' to DataFrame")
        else:
            print(f" 'total_failures' column already exists in DataFrame")
        print(" Training traditional ML models...")
        X_scaled = self.scaler.fit_transform(X)
        
        # Train failure probability classifier
        print("⚙️ Training failure probability model...")
        y_failure = np.array(y['failure_probability'])
        
        # Ensure y_failure is a 1D array of floats
        if y_failure.ndim > 1:
            y_failure = y_failure.flatten()
        y_failure = y_failure.astype(float)
        
        print(f"🔍 Failure probability range: {y_failure.min():.3f} - {y_failure.max():.3f}")
        
        y_failure_class = (y_failure > 0.3).astype(int)  # Binary classification
        print(f"🔍 Failure class distribution: {np.bincount(y_failure_class)}")
        
        # Ensure we have both classes
        if len(np.unique(y_failure_class)) < 2:
            print("⚠️ Only one class in training data, adding synthetic failure examples...")
            # Add some synthetic failure examples
            num_synthetic = max(2, len(y_failure_class) // 3)
            for i in range(num_synthetic):
                idx = i % len(y_failure_class)
                y_failure_class[idx] = 1
        
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y_failure_class, test_size=0.2, random_state=42, stratify=y_failure_class
        )
        
        self.failure_classifier.fit(X_train, y_train)
        
        # Train RUL regressor
        print("⏰ Training RUL prediction model...")
        y_rul = np.array(y['rul_days'])
        X_train_rul, X_test_rul, y_train_rul, y_test_rul = train_test_split(
            X_scaled, y_rul, test_size=0.2, random_state=42
        )
        
        self.rul_regressor.fit(X_train_rul, y_train_rul)
        
        # Train health score regressor
        print("💚 Training health score model...")
        y_health = np.array(y['health_score'])
        X_train_health, X_test_health, y_train_health, y_test_health = train_test_split(
            X_scaled, y_health, test_size=0.2, random_state=42
        )
        
        self.health_regressor.fit(X_train_health, y_train_health)
        
        # Train LSTM models if available and data permits
        lstm_results = None
        if DEEP_LEARNING_AVAILABLE and self.use_lstm:
            print("🧠 Training LSTM models...")
            lstm_results = self.train_lstm_models(equipment_file, maintenance_file, incident_file)
        
        # Evaluate models
        train_acc = accuracy_score(y_train, self.failure_classifier.predict(X_train))
        test_acc = accuracy_score(y_test, self.failure_classifier.predict(X_test))
        
        rul_mae = mean_absolute_error(y_test_rul, self.rul_regressor.predict(X_test_rul))
        health_mae = mean_absolute_error(y_test_health, self.health_regressor.predict(X_test_health))
        
        print(f"✅ Models trained successfully!")
        print(f"📈 Failure Classifier - Train Acc: {train_acc:.3f}, Test Acc: {test_acc:.3f}")
        print(f"⏰ RUL Model - MAE: {rul_mae:.1f} days")
        print(f"💚 Health Model - MAE: {health_mae:.1f} points")
        
        if lstm_results:
            print(f"🧠 LSTM RUL Model - MAE: {lstm_results['lstm_rul_mae']:.1f} days")
            print(f"🧠 LSTM Failure Model - Accuracy: {lstm_results['lstm_failure_accuracy']:.3f}")
        
        self.is_trained = True
        return {
            'failure_accuracy': test_acc,
            'rul_mae': rul_mae,
            'health_mae': health_mae,
            'lstm_results': lstm_results,
            'training_samples': len(features)
        }
    
    def train_isolation_forest(self, sensor_file: str = None):
        """Train Isolation Forest model for anomaly detection"""
        
        if sensor_file is None:
            sensor_file = os.path.join(config.DATA_SET_PATH, "sensor_data.csv")
        
        print("🌲 Training Isolation Forest for anomaly detection...")
        
        try:
            # Load sensor data
            sensor_df = pd.read_csv(sensor_file)
            print(f"📊 Loaded sensor data: {len(sensor_df)} records")
            
            # Define sensor features for Isolation Forest
            self.sensor_feature_columns = [
                'temperature_celsius', 'vibration_hz', 'pressure_psi', 
                'flow_rate_lpm', 'power_consumption_kw', 'rpm',
                'efficiency_percent', 'thermal_stress_index', 'mechanical_stress_index'
            ]
            
            # Prepare training data
            X_sensor = sensor_df[self.sensor_feature_columns].copy()
            
            # Handle missing values
            X_sensor = X_sensor.fillna(X_sensor.mean())
            
            # Scale the features
            X_sensor_scaled = self.sensor_scaler.fit_transform(X_sensor)
            
            # Train Isolation Forest
            self.isolation_forest.fit(X_sensor_scaled)
            self.isolation_forest_trained = True
            
            # Evaluate on training data
            anomaly_predictions = self.isolation_forest.predict(X_sensor_scaled)
            anomaly_scores = self.isolation_forest.decision_function(X_sensor_scaled)
            
            # Calculate metrics
            detected_anomalies = sum(anomaly_predictions == -1)
            actual_anomalies = sensor_df['is_anomaly'].sum()
            
            print(f"✅ Isolation Forest trained successfully!")
            print(f"📊 Training records: {len(X_sensor)}")
            print(f"🚨 Detected anomalies: {detected_anomalies} ({detected_anomalies/len(X_sensor):.2%})")
            print(f"🎯 Actual anomalies: {actual_anomalies} ({actual_anomalies/len(X_sensor):.2%})")
            print(f"📈 Average anomaly score: {anomaly_scores.mean():.3f}")
            
            return {
                'isolation_forest_trained': True,
                'training_records': len(X_sensor),
                'detected_anomalies': detected_anomalies,
                'actual_anomalies': actual_anomalies,
                'contamination_rate': detected_anomalies / len(X_sensor)
            }
            
        except Exception as e:
            print(f"❌ Error training Isolation Forest: {str(e)}")
            self.isolation_forest_trained = False
            return None
    
    def detect_sensor_anomalies(self, sensor_data: List[Dict] = None, sensor_file: str = None) -> List[Dict]:
        """Detect anomalies using Isolation Forest"""
        
        if not self.isolation_forest_trained:
            print("⚠️ Isolation Forest not trained, training now...")
            self.train_isolation_forest(sensor_file)
        
        if sensor_data is None and sensor_file is None:
            sensor_file = os.path.join(config.DATA_SET_PATH, "sensor_data.csv")
        
        try:
            # Load or use provided sensor data
            if sensor_data:
                sensor_df = pd.DataFrame(sensor_data)
            else:
                sensor_df = pd.read_csv(sensor_file)
            
            # Prepare data for prediction
            X_sensor = sensor_df[self.sensor_feature_columns].copy()
            X_sensor = X_sensor.fillna(X_sensor.mean())
            X_sensor_scaled = self.sensor_scaler.transform(X_sensor)
            
            # Make predictions
            anomaly_predictions = self.isolation_forest.predict(X_sensor_scaled)
            anomaly_scores = self.isolation_forest.decision_function(X_sensor_scaled)
            
            # Prepare results
            results = []
            for i, (_, row) in enumerate(sensor_df.iterrows()):
                is_anomaly = bool(anomaly_predictions[i] == -1)  # Convert numpy.bool to bool
                anomaly_score = float(anomaly_scores[i])  # Convert numpy.float to float
                
                result = {
                    'equipment_id': str(row['equipment_id']),
                    'timestamp': str(row['timestamp']),
                    'is_anomaly': is_anomaly,
                    'anomaly_score': anomaly_score,
                    'anomaly_type': 'isolation_forest',
                    'sensor_readings': {
                        'temperature_celsius': float(row['temperature_celsius']),
                        'vibration_hz': float(row['vibration_hz']),
                        'pressure_psi': float(row['pressure_psi']),
                        'flow_rate_lpm': float(row['flow_rate_lpm']),
                        'power_consumption_kw': float(row['power_consumption_kw']),
                        'rpm': float(row['rpm']),
                        'efficiency_percent': float(row['efficiency_percent']),
                        'thermal_stress_index': float(row['thermal_stress_index']),
                        'mechanical_stress_index': float(row['mechanical_stress_index'])
                    },
                    'risk_level': self._calculate_isolation_risk_level(anomaly_score, row)
                }
                results.append(result)
            
            print(f"🔍 Anomaly detection completed: {sum(r['is_anomaly'] for r in results)} anomalies detected")
            return results
            
        except Exception as e:
            print(f"❌ Error in anomaly detection: {str(e)}")
            return []
    
    def _calculate_isolation_risk_level(self, anomaly_score: float, sensor_row: pd.Series) -> str:
        """Calculate risk level based on anomaly score and sensor readings"""
        
        # Base risk from anomaly score (lower score = higher risk)
        if anomaly_score < -0.5:
            base_risk = 'CRITICAL'
        elif anomaly_score < -0.2:
            base_risk = 'HIGH'
        elif anomaly_score < 0.1:
            base_risk = 'MEDIUM'
        else:
            base_risk = 'LOW'
        
        # Adjust based on sensor readings
        temp = sensor_row['temperature_celsius']
        vibration = sensor_row['vibration_hz']
        pressure = sensor_row['pressure_psi']
        
        # Escalate risk for extreme values
        if temp > 90 or temp < 50:  # Extreme temperature
            if base_risk == 'LOW':
                base_risk = 'MEDIUM'
            elif base_risk == 'MEDIUM':
                base_risk = 'HIGH'
        
        if vibration > 5:  # High vibration
            if base_risk in ['LOW', 'MEDIUM']:
                base_risk = 'HIGH'
        
        if pressure < 70 or pressure > 130:  # Extreme pressure
            if base_risk == 'LOW':
                base_risk = 'MEDIUM'
        
        return base_risk
    
    def predict_metrics(self, equipment_file: str, maintenance_file: str, 
                    incident_file: str, equipment_ids: List[str] = None) -> List[PredictiveMetrics]:
        """Predict metrics for equipment"""
        
        if not self.is_trained:
            raise ValueError("Models must be trained before prediction")
        
        print("🔮 Loading current data...")
        equipment_df, maintenance_df, incident_df = self.load_data_from_csv(
            equipment_file, maintenance_file, incident_file
        )
        
        print("📊 Extracting current features...")
        features = self.extract_features(equipment_df, maintenance_df, incident_df)
        
        # Filter for specific equipment if requested
        if equipment_ids:
            features = [f for f in features if f.equipment_id in equipment_ids]
        
        print(f"🎯 Making predictions for {len(features)} equipment...")
        
        predictions = []
        
        for feature in features:
            # Prepare feature vector
            feature_dict = feature.dict()
            X = pd.DataFrame([feature_dict])[self.feature_columns]
            X_scaled = self.scaler.transform(X)
            
            # Make predictions with ensemble approach if LSTM available
            if DEEP_LEARNING_AVAILABLE and self.use_lstm and self.lstm_rul_model and self.lstm_failure_model:
                # Traditional ML predictions
                failure_prob = self.failure_classifier.predict_proba(X_scaled)[0][1] if X_scaled.shape[1] > 1 else self.failure_classifier.predict_proba(X_scaled)[0][0]
                rul_days = int(max(0, self.rul_regressor.predict(X_scaled)[0]))
                health_score = max(0, min(100, self.health_regressor.predict(X_scaled)[0]))
                
                # LSTM predictions (for time series context)
                try:
                    # Create time series for LSTM prediction
                    equipment_time_series = self.get_equipment_time_series(feature.equipment_id, maintenance_df, incident_df)
                    
                    if len(equipment_time_series) >= 30:  # Need at least 30 data points
                        # Prepare LSTM input sequence
                        recent_data = equipment_time_series[-30:]
                        
                        # Extract features for LSTM
                        lstm_features = []
                        for entry in recent_data:
                            lstm_feature = [
                                entry['maintenance_count'] / 10.0,  # Normalize
                                entry['failure_count'] / 5.0,    # Normalize
                                entry['cumulative_maintenance'] / 100.0,  # Normalize
                                entry['cumulative_failures'] / 10.0,  # Normalize
                                entry['days_since_start'] / 365.0,  # Normalize
                                entry['maintenance_frequency'],
                                entry['failure_rate']
                            ]
                            lstm_features.append(lstm_feature)
                        
                        if len(lstm_features) >= 30:
                            # Reshape for LSTM [samples, timesteps, features]
                            lstm_input = np.array(lstm_features).reshape(1, len(lstm_features), len(lstm_features[0]))
                            
                            # LSTM predictions
                            lstm_rul_pred = self.lstm_rul_model.predict(lstm_input)[0][0]
                            lstm_failure_pred = self.lstm_failure_model.predict(lstm_input)[0][0]
                            
                            # Ensemble: 70% traditional + 30% LSTM
                            ensemble_rul = int(0.7 * rul_days + 0.3 * lstm_rul_pred)
                            ensemble_failure_prob = 0.7 * failure_prob + 0.3 * lstm_failure_pred
                            
                            rul_days = ensemble_rul
                            failure_prob = ensemble_failure_prob
                            health_score = health_score  # Use traditional for now
                            
                            print(f"🧠 LSTM enhanced prediction for {feature.equipment_id}")
                        else:
                            print(f"⚠️ Insufficient data for LSTM prediction for {feature.equipment_id}")
                except Exception as e:
                    print(f"⚠️ LSTM prediction failed for {feature.equipment_id}: {e}")
                    # Fall back to traditional predictions
            else:
                # Traditional ML predictions only
                failure_prob = self.failure_classifier.predict_proba(X_scaled)[0][1] if X_scaled.shape[1] > 1 else self.failure_classifier.predict_proba(X_scaled)[0][0]
                rul_days = int(max(0, self.rul_regressor.predict(X_scaled)[0]))
                health_score = max(0, min(100, self.health_regressor.predict(X_scaled)[0]))
            
            # Apply new equipment factor for equipment with no incidents
            if feature.total_incidents == 0 and feature.asset_age_days < 180:  # Less than 6 months old
                # Reduce failure risk for new equipment with clean record
                new_equipment_factor = 0.5  # 50% reduction in base risk
                failure_prob = failure_prob * new_equipment_factor
                print(f"🆕 New equipment factor applied for {feature.equipment_id}: {failure_prob:.3f} (reduced by 50%)")
            elif feature.total_incidents == 0 and feature.asset_age_days < 365:  # Less than 1 year old
                # Moderate reduction for equipment under 1 year with no incidents
                new_equipment_factor = 0.7  # 30% reduction in base risk
                failure_prob = failure_prob * new_equipment_factor
                print(f"📅 Young equipment factor applied for {feature.equipment_id}: {failure_prob:.3f} (reduced by 30%)")
            
            # Override health score for equipment with zero failures
            if feature.total_failures == 0 and feature.near_miss_count == 0:
                # Check for high-severity observations that should reduce health
                if feature.root_cause_severity > 0.7:  # High severity observations
                    health_score = max(80.0, health_score)  # Minimum 80% for high-severity observations
                    print(f"⚠️ Reduced health for {feature.equipment_id}: {health_score:.1f}% (high-severity observations)")
                elif feature.printer_issue_score > 0.5:  # Significant printer issues
                    health_score = max(85.0, health_score)  # Minimum 85% for printer issues
                    print(f"⚠️ Reduced health for {feature.equipment_id}: {health_score:.1f}% (printer issues present)")
                else:
                    health_score = 100.0
                    print(f"💯 Perfect health override for {feature.equipment_id}: 100% (zero failures and near-misses)")
            elif feature.total_failures == 0 and feature.near_miss_count > 0:
                # Equipment with near-misses should not have perfect health
                health_score = max(85.0, health_score)  # Minimum 85% for near-misses
                print(f"⚠️ Reduced health for {feature.equipment_id}: {health_score:.1f}% (near-misses present)")
            else:
                print(f"📊 ML health score for {feature.equipment_id}: {health_score:.1f}% (has failures)")
            
            # Note: Removed rule-based adjustments to let ML model learn properly
            # The ML model should learn from severity features during training
            
            # Debug output for specific equipment predictions
            if feature.equipment_id in ['EQP-020', 'EQP-022', 'EQP-026']:
                print(f"🎯 {feature.equipment_id} Prediction Details:")
                print(f"  Base ML Failure Probability: {failure_prob:.3f}")
                print(f"  Total Incidents: {feature.total_incidents}")
                print(f"  Asset Age Days: {feature.asset_age_days}")
                print(f"  Incident Frequency: {feature.incident_frequency:.3f}")
                print(f"  Failure Rate: {feature.failure_rate:.3f}")
                print(f"  Printer Issue Score: {feature.printer_issue_score:.3f}")
                print(f"  Severity Score: {feature.severity_score:.3f}")
                print(f"  Root Cause Severity: {feature.root_cause_severity:.3f}")
                print(f"  Time Since Last Failure: {feature.time_since_last_failure}")
                print(f"  Final Failure Probability: {failure_prob:.3f} ({failure_prob:.1%})")
            
            # Ensure minimum risk threshold
            failure_prob = max(0.01, failure_prob)  # Minimum 1% risk
            
            # Calculate confidence based on data quality
            confidence = min(1.0, (
                feature.compliance_rate * 0.3 +
                (1.0 / max(1.0, feature.failure_rate)) * 0.3 +
                feature.availability * 0.4
            ))
            
            # Identify contributing factors
            contributing_factors = {
                'maintenance_compliance': feature.compliance_rate,
                'incident_frequency': feature.incident_frequency,
                'asset_age': min(1.0, feature.asset_age_days / (5 * 365)),
                'availability': feature.availability,
                'environmental_stress': feature.environment_stress_score / 4.0,
                'new_equipment_bonus': 1.0 if not (feature.total_incidents == 0 and feature.asset_age_days < 365) else (0.5 if feature.asset_age_days < 180 else 0.7)
            }
            
            # Calculate EOL dates
            current_date = datetime.now()
            predictive_eol = (current_date + timedelta(days=rul_days)).date()
            
            # Get manufacture EOL from equipment data
            manufacture_eol = None
            # Get equipment data from the main DataFrame
            eq_data = equipment_df[equipment_df['id'] == feature.equipment_id]
            if len(eq_data) > 0:
                try:
                    manufacture_eol = eq_data['manufacture_eol'].iloc[0]
                    # Check if it's a valid date
                    if pd.isna(manufacture_eol):
                        manufacture_eol = None
                    elif isinstance(manufacture_eol, datetime):
                        manufacture_eol = manufacture_eol.date()
                except:
                    manufacture_eol = None
            
            # Create prediction object (simplified without EOL validation issues)
            prediction = PredictiveMetrics(
                equipment_id=feature.equipment_id,
                rul_days=rul_days,
                failure_probability=failure_prob,
                health_score=health_score,
                confidence_score=confidence,
                last_updated=current_date,
                contributing_factors=contributing_factors,
                manufacture_eol=manufacture_eol,
                predictive_eol=predictive_eol
            )
            
            predictions.append(prediction)
        
        return predictions
    
    async def predict_metrics_enhanced(self, equipment_ids: List[str] = None) -> List[PredictiveMetrics]:
        """Enhanced prediction using Google ADK integration"""
        
        print("🔍 Enhanced prediction requested - starting process...")
        print(f"🔍 Equipment IDs: {equipment_ids}")
        
        # Check configuration first
        if not config.GOOGLE_ADK_ENABLED:
            print("⚠️ Google ADK disabled in configuration - using standard predictions")
            return self.predict_metrics(EQUIPMENT_FILE, MAINTENANCE_FILE, INCIDENT_FILE, equipment_ids)
        
        print("🚀 Using Enhanced Predictions with Google ADK")
        
        # Import Google ADK components directly - bypass the problematic check
        try:
            # Add google_adk to Python path dynamically
            current_dir = os.path.dirname(os.path.abspath(__file__))
            google_adk_path = os.path.join(current_dir, '..', '..', 'google_adk')
            google_adk_path = os.path.abspath(google_adk_path)
            
            if google_adk_path not in sys.path:
                sys.path.insert(0, google_adk_path)
                print(f"🔍 Added Google ADK path: {google_adk_path}")
            
            # Use importlib to load the integration module directly
            import importlib.util
            integration_path = os.path.join(google_adk_path, 'integration.py')
            spec = importlib.util.spec_from_file_location("integration", integration_path)
            integration_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(integration_module)
            
            # Import config
            config_path = os.path.join(google_adk_path, 'config', 'agent_config.py')
            spec_config = importlib.util.spec_from_file_location("agent_config", config_path)
            config_module = importlib.util.module_from_spec(spec_config)
            spec_config.loader.exec_module(config_module)
            
            AgentConfig = config_module.AgentConfig
            EnhancedPredictiveMaintenance = integration_module.EnhancedPredictiveMaintenance
            
            print("✅ Google ADK components imported successfully in enhanced prediction")
        except ImportError as e:
            print(f"❌ Google ADK import failed in enhanced prediction: {e}")
            print("⚠️ Falling back to standard predictions")
            return self.predict_metrics(EQUIPMENT_FILE, MAINTENANCE_FILE, INCIDENT_FILE, equipment_ids)
        except Exception as e:
            print(f"❌ Google ADK import error in enhanced prediction: {e}")
            print("⚠️ Falling back to standard predictions")
            return self.predict_metrics(EQUIPMENT_FILE, MAINTENANCE_FILE, INCIDENT_FILE, equipment_ids)
        
        # Get standard predictions first
        base_predictions = self.predict_metrics(EQUIPMENT_FILE, MAINTENANCE_FILE, INCIDENT_FILE, equipment_ids)
        
        # Load equipment data for Google ADK research
        equipment_data_path = r"C:\Users\Arindam\Code\CascadeProjects\windsurf-project\Sentinel\Sentinel2\Data_Set\equipment_data.csv"
        equipment_df_full = pd.read_csv(equipment_data_path)
        
        # Prepare equipment data for Google ADK research
        equipment_data = []
        for pred in base_predictions:
            # Get manufacturer and model from equipment data
            equipment_row = equipment_df_full[equipment_df_full['id'] == pred.equipment_id]
            if not equipment_row.empty:
                manufacturer = equipment_row.iloc[0].get('manufacturer', 'Unknown')
                model = equipment_row.iloc[0].get('model', '')
                
                equipment_data.append({
                    'equipment_id': pred.equipment_id,
                    'manufacturer': manufacturer,
                    'model': model
                })
        
        # Initialize Google ADK with actual API credentials
        agent_config = AgentConfig(
            google_api_key=config.GOOGLE_ADK_API_KEY,
            search_engine_id=config.GOOGLE_ADK_SEARCH_ENGINE_ID
        )
        enhanced_pm = EnhancedPredictiveMaintenance(agent_config)
        
        # Process each equipment with Google ADK
        enhanced_predictions = []
        for equipment in equipment_data:
            try:
                print(f"🔍 Researching {equipment['equipment_id']} ({equipment['manufacturer']}) with Google ADK...")
                
                # Research equipment using Google ADK (simplified synchronous version)
                research_result = enhanced_pm.enhance_rul_predictions([equipment])
                
                # Find corresponding base prediction
                base_pred = next(p for p in base_predictions if p.equipment_id == equipment['equipment_id'])
                
                # Apply enhancement factors
                if research_result and research_result.reliability_metrics:
                    enhancement_factor = research_result.reliability_metrics.overall_reliability_score
                    enhanced_rul = int(base_pred.rul_days * enhancement_factor)
                    
                    enhanced_pred = PredictiveMetrics(
                        equipment_id=base_pred.equipment_id,
                        rul_days=enhanced_rul,
                        failure_probability=base_pred.failure_probability,
                        health_score=base_pred.health_score,
                        confidence_score=base_pred.confidence_score,
                        last_updated=base_pred.last_updated,
                        contributing_factors=base_pred.contributing_factors,
                        predictive_eol=base_pred.predictive_eol,
                        manufacture_eol=base_pred.manufacture_eol
                    )
                    enhanced_predictions.append(enhanced_pred)
                    print(f"✅ Enhanced {equipment['equipment_id']}: RUL {base_pred.rul_days} → {enhanced_rul} days")
                else:
                    enhanced_predictions.append(base_pred)
                    
            except Exception as e:
                print(f"❌ Failed to enhance {equipment['equipment_id']}: {e}")
                # Use base prediction
                base_pred = next(p for p in base_predictions if p.equipment_id == equipment['equipment_id'])
                enhanced_predictions.append(base_pred)
        
        return enhanced_predictions
    
    def get_feature_importance(self) -> Dict[str, Dict[str, float]]:
        """Get feature importance from all models"""
        if not self.is_trained:
            raise ValueError("Models must be trained first")
        
        importance = {
            'failure_classifier': dict(zip(self.feature_columns, self.failure_classifier.feature_importances_)),
            'rul_regressor': dict(zip(self.feature_columns, self.rul_regressor.feature_importances_)),
            'health_regressor': dict(zip(self.feature_columns, self.health_regressor.feature_importances_))
        }
        
        return importance
