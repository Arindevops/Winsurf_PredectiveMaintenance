from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import pandas as pd
from datetime import datetime, timedelta
import os
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Import configuration
from src.config import config

# Import new predictive maintenance system
from src.services.predictive_maintenance import PredictiveMaintenanceService

# Create app
app = FastAPI(title="Sentinel2 - Predictive Maintenance", version="2.0")

# Add CORS middleware with cache control
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add cache control middleware
@app.middleware("http")
async def add_cache_control_headers(request, call_next):
    response = await call_next(request)
    
    # Add cache control headers to prevent caching
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    
    return response

# Setup templates
templates = Jinja2Templates(directory="templates")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize predictive maintenance service
pm_service = PredictiveMaintenanceService()

# Load data paths
DATA_DIR = config.DATA_SET_PATH

# Use expanded or original dataset based on configuration
if config.USE_EXPANDED_DATASET:
    EQUIPMENT_FILE = os.path.join(DATA_DIR, "equipment_data_expanded.csv")
    MAINTENANCE_FILE = os.path.join(DATA_DIR, "maintenance_log_expanded.csv")
    INCIDENT_FILE = os.path.join(DATA_DIR, "incident_log_expanded.csv")
    print(f"📊 Using EXPANDED datasets:")
    print(f"  Equipment: {EQUIPMENT_FILE}")
    print(f"  Maintenance: {MAINTENANCE_FILE}")
    print(f"  Incidents: {INCIDENT_FILE}")
else:
    EQUIPMENT_FILE = os.path.join(DATA_DIR, "equipment_data.csv")
    MAINTENANCE_FILE = os.path.join(DATA_DIR, "maintenance_log.csv")
    INCIDENT_FILE = os.path.join(DATA_DIR, "incident_log.csv")
    print(f"📊 Using ORIGINAL datasets:")
    print(f"  Equipment: {EQUIPMENT_FILE}")
    print(f"  Maintenance: {MAINTENANCE_FILE}")
    print(f"  Incidents: {INCIDENT_FILE}")

# Global variables
training_results = None
current_predictions = []

@app.on_event("startup")
async def startup_event():
    """Initialize models on startup"""
    global training_results, current_predictions
    try:
        print("🚀 Initializing Sentinel2 Predictive Maintenance System...")
        training_results = pm_service.train(EQUIPMENT_FILE, MAINTENANCE_FILE, INCIDENT_FILE)
        print(f"✅ Models trained successfully!")
        
        # Generate initial predictions
        current_predictions = pm_service.predict_metrics(
            EQUIPMENT_FILE, MAINTENANCE_FILE, INCIDENT_FILE
        )
        print(f"📊 Generated predictions for {len(current_predictions)} equipment")
        
        # Train Isolation Forest for anomaly detection
        print("🌲 Training Isolation Forest model...")
        isolation_results = pm_service.train_isolation_forest()
        if isolation_results:
            print(f"✅ Isolation Forest trained: {isolation_results['detected_anomalies']} anomalies detected")
        else:
            print("⚠️ Isolation Forest training failed")
        
    except Exception as e:
        print(f"⚠️ Model training failed: {e}")
        training_results = None

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    """Main dashboard page"""
    return templates.TemplateResponse("dashboard.html", {
        "request": {},
        "timestamp": int(datetime.now().timestamp())
    })

@app.get("/predictive-analytics", response_class=HTMLResponse)
async def predictive_analytics():
    """Predictive analytics page"""
    return templates.TemplateResponse("predictive_analytics.html", {"request": {}})

@app.get("/equipment-list", response_class=HTMLResponse)
async def equipment_list_page():
    """Equipment list page"""
    return templates.TemplateResponse("equipment_list.html", {"request": {}})

@app.get("/anomalies", response_class=HTMLResponse)
async def anomalies_page():
    """Anomaly detection page"""
    return templates.TemplateResponse("anomalies.html", {"request": {}})

@app.get("/api/overview")
async def get_overview():
    """Get overview statistics"""
    try:
        # Get current predictions
        global current_predictions
        if not current_predictions:
            try:
                current_predictions = pm_service.predict_metrics(
                    EQUIPMENT_FILE, MAINTENANCE_FILE, INCIDENT_FILE
                )
            except Exception as e:
                print(f"⚠️ Prediction generation failed: {e}")
                # Return basic equipment count if predictions fail
                try:
                    equipment_df = pd.read_csv(EQUIPMENT_FILE)
                    return {
                        "total_equipment": len(equipment_df),
                        "high_risk_equipment": 0,
                        "medium_risk_equipment": 0,
                        "low_risk_equipment": len(equipment_df),
                        "average_health_score": 50.0,
                        "average_rul": 30.0,
                        "anomalies_detected": 0,
                        "predicted_failures": 0,
                        "models_trained": False,
                        "training_results": None
                    }
                except Exception as csv_error:
                    print(f"⚠️ Equipment file read failed: {csv_error}")
                    return {
                        "total_equipment": 0,
                        "high_risk_equipment": 0,
                        "medium_risk_equipment": 0,
                        "low_risk_equipment": 0,
                        "average_health_score": 0.0,
                        "average_rul": 0.0,
                        "anomalies_detected": 0,
                        "predicted_failures": 0,
                        "models_trained": False,
                        "training_results": None
                    }
        
        # Calculate overview stats
        total_equipment = len(current_predictions)
        high_risk = len([p for p in current_predictions if p.failure_probability > 0.7])
        medium_risk = len([p for p in current_predictions if 0.3 <= p.failure_probability <= 0.7])
        low_risk = len([p for p in current_predictions if p.failure_probability < 0.3])
        
        # Handle NaN values safely
        health_scores = [p.health_score for p in current_predictions if not (isinstance(p.health_score, float) and (p.health_score != p.health_score))]
        rul_days = [p.rul_days for p in current_predictions if not (isinstance(p.rul_days, float) and (p.rul_days != p.rul_days))]
        
        avg_health = sum(health_scores) / len(health_scores) if health_scores else 0
        avg_rul = sum(rul_days) / len(rul_days) if rul_days else 0
        
        return {
            "total_equipment": total_equipment,
            "high_risk_equipment": high_risk,
            "medium_risk_equipment": medium_risk,
            "low_risk_equipment": low_risk,
            "average_health_score": round(avg_health, 1) if not (isinstance(avg_health, float) and (avg_health != avg_health)) else 0,
            "average_rul": round(avg_rul, 1) if not (isinstance(avg_rul, float) and (avg_rul != avg_rul)) else 0,
            "anomalies_detected": high_risk + medium_risk,
            "predicted_failures": high_risk,
            "models_trained": training_results is not None,
            "training_results": training_results
        }
    except Exception as e:
        print(f"❌ Overview API error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating overview: {str(e)}")

@app.get("/api/equipment")
async def get_equipment():
    """Get equipment data with dynamic status based on predictions"""
    try:
        # Load equipment data
        df = pd.read_csv(EQUIPMENT_FILE, encoding='utf-8')
        
        # Get current predictions
        global current_predictions
        if not current_predictions:
            try:
                current_predictions = pm_service.predict_metrics(
                    EQUIPMENT_FILE, MAINTENANCE_FILE, INCIDENT_FILE
                )
            except Exception as e:
                print(f"⚠️ Could not get predictions: {e}")
                current_predictions = []
        
        # Convert predictions to dict for easy lookup
        prediction_dict = {pred.equipment_id: pred for pred in current_predictions}
        
        # Convert to records with explicit encoding and dynamic status
        records = df.to_dict('records')
        
        # Ensure JSON serializable and calculate dynamic status
        json_data = []
        for record in records:
            # Convert any non-serializable values
            clean_record = {}
            for key, value in record.items():
                if pd.isna(value):
                    clean_record[key] = None
                elif isinstance(value, (int, float)):
                    clean_record[key] = value
                else:
                    clean_record[key] = str(value)
            
            # Calculate dynamic status based on predictions
            equipment_id = clean_record.get('id', '')
            prediction = prediction_dict.get(equipment_id)
            
            if prediction:
                # Dynamic status logic
                failure_prob = prediction.failure_probability
                health_score = prediction.health_score
                rul_days = prediction.rul_days
                operating_hours = clean_record.get('operating_hours', 0)
                
                # Priority-based status determination
                if clean_record.get('status') == 'maintenance' or \
                   (failure_prob > 0.8 and rul_days < 30):
                    dynamic_status = 'maintenance'
                elif (failure_prob > 0.6 and rul_days < 90) or \
                     (health_score < 50) or \
                     (isinstance(operating_hours, (int, float)) and operating_hours > 10000):
                    dynamic_status = 'warning'
                elif failure_prob < 0.6 and health_score > 70 and rul_days > 90:
                    dynamic_status = 'operational'
                else:
                    # Keep original status if no clear conditions met
                    dynamic_status = clean_record.get('status', 'operational')
                
                clean_record['status'] = dynamic_status
                clean_record['status_reason'] = get_status_reason(dynamic_status, prediction, operating_hours)
            else:
                # No prediction available, keep original status
                clean_record['status_reason'] = f"Status based on static data: {clean_record.get('status', 'unknown')}"
            
            json_data.append(clean_record)
        
        return json_data
    except Exception as e:
        print(f"❌ Equipment API error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error loading equipment: {str(e)}")

def get_status_reason(status, prediction, operating_hours):
    """Get detailed reason for equipment status"""
    if not prediction:
        return f"Static status: {status}"
    
    failure_prob = prediction.failure_probability
    health_score = prediction.health_score
    rul_days = prediction.rul_days
    
    if status == 'maintenance':
        if failure_prob > 0.8 and rul_days < 30:
            return f"High risk ({failure_prob:.1%}) with low RUL ({rul_days} days) - immediate maintenance required"
        else:
            return "Scheduled maintenance"
    
    elif status == 'warning':
        reasons = []
        if failure_prob > 0.6:
            reasons.append(f"elevated failure risk ({failure_prob:.1%})")
        if rul_days < 90:
            reasons.append(f"low remaining useful life ({rul_days} days)")
        if health_score < 50:
            reasons.append(f"poor health score ({health_score:.1f}/100)")
        if isinstance(operating_hours, (int, float)) and operating_hours > 10000:
            reasons.append(f"high operating hours ({operating_hours:,})")
        
        return "Warning: " + ", ".join(reasons)
    
    elif status == 'operational':
        return f"Good condition: low risk ({failure_prob:.1%}), good health ({health_score:.1f}/100), adequate RUL ({rul_days} days)"
    
    return f"Status: {status}"

@app.get("/api/maintenance")
async def get_maintenance():
    """Get maintenance logs"""
    try:
        df = pd.read_csv(MAINTENANCE_FILE, encoding='utf-8')
        # Handle date parsing errors
        try:
            df['service_date'] = pd.to_datetime(df['service_date']).dt.strftime('%Y-%m-%dT%H:%M:%S')
        except Exception as date_error:
            print(f"⚠️ Date parsing error in maintenance: {date_error}")
            df['service_date'] = pd.to_datetime('now').dt.strftime('%Y-%m-%dT%H:%M:%S')
        
        # Convert to records with explicit encoding
        records = df.to_dict('records')
        
        # Ensure JSON serializable
        json_data = []
        for record in records:
            # Convert any non-serializable values
            clean_record = {}
            for key, value in record.items():
                if pd.isna(value):
                    clean_record[key] = None
                elif isinstance(value, (int, float)):
                    clean_record[key] = value
                else:
                    clean_record[key] = str(value)
            json_data.append(clean_record)
        
        return json_data
    except Exception as e:
        print(f"❌ Maintenance API error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error loading maintenance: {str(e)}")

@app.get("/api/incidents")
async def get_incidents():
    """Get incident logs"""
    try:
        df = pd.read_csv(INCIDENT_FILE, encoding='utf-8')
        # Handle date parsing errors
        try:
            df['incident_date'] = pd.to_datetime(df['incident_date']).dt.strftime('%Y-%m-%dT%H:%M:%S')
        except Exception as date_error:
            print(f"⚠️ Date parsing error in incidents: {date_error}")
            df['incident_date'] = pd.to_datetime('now').dt.strftime('%Y-%m-%dT%H:%M:%S')
        
        # Convert to records with explicit encoding
        records = df.to_dict('records')
        
        # Ensure JSON serializable
        json_data = []
        for record in records:
            # Convert any non-serializable values
            clean_record = {}
            for key, value in record.items():
                if pd.isna(value):
                    clean_record[key] = None
                elif isinstance(value, (int, float)):
                    clean_record[key] = value
                else:
                    clean_record[key] = str(value)
            json_data.append(clean_record)
        
        return json_data
    except Exception as e:
        print(f"❌ Incidents API error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error loading incidents: {str(e)}")

@app.post("/api/predictions/refresh")
async def refresh_predictions():
    """Refresh predictive metrics for all equipment"""
    try:
        global current_predictions
        print("🔄 Refreshing predictions...")
        
        # Force regenerate predictions from current equipment data
        current_predictions = pm_service.predict_metrics(
            EQUIPMENT_FILE, MAINTENANCE_FILE, INCIDENT_FILE
        )
        
        print(f"📊 Refreshed predictions for {len(current_predictions)} equipment")
        return {
            "message": f"Successfully refreshed predictions for {len(current_predictions)} equipment",
            "total_equipment": len(current_predictions),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        print(f"❌ Prediction refresh failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error refreshing predictions: {str(e)}")

@app.get("/api/predictions")
async def get_predictions():
    """Get predictive metrics for all equipment"""
    try:
        global current_predictions
        if not current_predictions:
            try:
                current_predictions = pm_service.predict_metrics(
                    EQUIPMENT_FILE, MAINTENANCE_FILE, INCIDENT_FILE
                )
            except Exception as e:
                print(f"⚠️ Prediction generation failed: {e}")
                # Return mock predictions if models aren't trained
                try:
                    equipment_df = pd.read_csv(EQUIPMENT_FILE)
                    mock_predictions = []
                    for _, equipment in equipment_df.iterrows():
                        mock_predictions.append({
                            "equipment_id": equipment.get('id', f"EQP-{len(mock_predictions)+1}"),
                            "health_score": 75.0,
                            "failure_probability": 0.2,
                            "rul_days": 90,
                            "confidence_score": 0.8,
                            "last_updated": datetime.now().isoformat()
                        })
                    return mock_predictions
                except Exception as csv_error:
                    print(f"⚠️ Equipment file read failed: {csv_error}")
                    return []
        
        # Convert predictions to dict with NaN handling
        predictions_data = []
        for pred in current_predictions:
            pred_dict = pred.dict()
            # Replace NaN values with null or 0
            for key, value in pred_dict.items():
                if isinstance(value, float) and (value != value):  # Check for NaN
                    pred_dict[key] = None if key in ['last_updated'] else 0
            predictions_data.append(pred_dict)
        
        return predictions_data
    except Exception as e:
        print(f"❌ Predictions API error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating predictions: {str(e)}")

@app.get("/api/predictions/{equipment_id}")
async def get_equipment_prediction(equipment_id: str):
    """Get prediction for specific equipment"""
    try:
        predictions = pm_service.predict_metrics(
            EQUIPMENT_FILE, MAINTENANCE_FILE, INCIDENT_FILE, [equipment_id]
        )
        if predictions:
            return predictions[0].dict()
        else:
            raise HTTPException(status_code=404, detail="Equipment not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating prediction: {str(e)}")

@app.get("/api/predictions/{equipment_id}/enhanced")
async def get_equipment_prediction_enhanced(equipment_id: str):
    """Get enhanced prediction for specific equipment using Google ADK"""
    try:
        if not config.GOOGLE_ADK_ENABLED:
            raise HTTPException(status_code=503, detail="Google ADK is disabled in configuration")
        
        predictions = await pm_service.predict_metrics_enhanced([equipment_id])
        if predictions:
            return predictions[0].dict()
        else:
            raise HTTPException(status_code=404, detail="Equipment not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating enhanced prediction: {str(e)}")

@app.get("/api/predictions/enhanced")
async def get_all_predictions_enhanced():
    """Get enhanced predictions for all equipment using Google ADK"""
    try:
        if not config.GOOGLE_ADK_ENABLED:
            raise HTTPException(status_code=503, detail="Google ADK is disabled in configuration")
        
        predictions = await pm_service.predict_metrics_enhanced()
        return [pred.dict() for pred in predictions]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating enhanced predictions: {str(e)}")

@app.get("/api/config")
async def get_config():
    """Get current configuration"""
    return {
        "google_adk_enabled": config.GOOGLE_ADK_ENABLED,
        "use_lstm_models": config.USE_LSTM_MODELS,
        "store_search_results": config.STORE_SEARCH_RESULTS,
        "data_set_path": config.DATA_SET_PATH
    }

@app.post("/api/config/google-adk/enable")
async def enable_google_adk(api_key: str, search_engine_id: str):
    """Enable Google ADK with credentials"""
    try:
        config.enable_google_adk(api_key, search_engine_id)
        return {"message": "Google ADK enabled successfully", "status": "enabled"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error enabling Google ADK: {str(e)}")

@app.post("/api/config/google-adk/disable")
async def disable_google_adk():
    """Disable Google ADK"""
    try:
        config.disable_google_adk()
        return {"message": "Google ADK disabled successfully", "status": "disabled"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error disabling Google ADK: {str(e)}")

@app.get("/api/equipment/{equipment_id}/component-analysis")
async def get_component_analysis(equipment_id: str):
    """Get component-specific analysis for equipment"""
    try:
        # Load incident data for the equipment
        incident_df = pd.read_csv(INCIDENT_FILE)
        equipment_incidents = incident_df[incident_df['equipment_id'] == equipment_id]
        
        if len(equipment_incidents) == 0:
            return {"error": "No incidents found for this equipment"}
        
        # Get the most recent incident
        latest_incident = equipment_incidents.iloc[-1]
        description = latest_incident['description']
        root_cause = latest_incident['root_cause']
        
        # Get component-specific analysis
        analysis = pm_service.get_component_specific_analysis(equipment_id, description, root_cause)
        
        return analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating component analysis: {str(e)}")

@app.post("/api/anomalies/isolation-forest/train")
async def train_isolation_forest():
    """Train Isolation Forest model for anomaly detection"""
    try:
        print("🌲 Training Isolation Forest model...")
        results = pm_service.train_isolation_forest()
        
        if results:
            return {
                "message": "Isolation Forest model trained successfully",
                "results": results,
                "timestamp": datetime.now().isoformat()
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to train Isolation Forest model")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error training Isolation Forest: {str(e)}")

@app.get("/api/anomalies/isolation-forest")
async def get_isolation_forest_anomalies():
    """Get anomalies detected by Isolation Forest"""
    try:
        anomalies = pm_service.detect_sensor_anomalies()
        
        # Filter to only return anomalies
        detected_anomalies = [a for a in anomalies if a['is_anomaly']]
        
        return {
            "total_records": len(anomalies),
            "anomalies_detected": len(detected_anomalies),
            "anomaly_rate": len(detected_anomalies) / len(anomalies) if anomalies else 0,
            "anomalies": detected_anomalies,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error detecting anomalies: {str(e)}")

@app.get("/api/anomalies/isolation-forest/equipment/{equipment_id}")
async def get_equipment_anomalies(equipment_id: str):
    """Get anomalies for specific equipment using Isolation Forest"""
    try:
        all_anomalies = pm_service.detect_sensor_anomalies()
        equipment_anomalies = [a for a in all_anomalies if a['equipment_id'] == equipment_id and a['is_anomaly']]
        
        return {
            "equipment_id": equipment_id,
            "total_anomalies": len(equipment_anomalies),
            "anomalies": equipment_anomalies,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting equipment anomalies: {str(e)}")

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Check if data files exist
        data_files_exist = all([
            os.path.exists(EQUIPMENT_FILE),
            os.path.exists(MAINTENANCE_FILE),
            os.path.exists(INCIDENT_FILE)
        ])
        
        # Get data quality
        equipment_df = pd.read_csv(EQUIPMENT_FILE) if data_files_exist else pd.DataFrame()
        maintenance_df = pd.read_csv(MAINTENANCE_FILE) if data_files_exist else pd.DataFrame()
        incident_df = pd.read_csv(INCIDENT_FILE) if data_files_exist else pd.DataFrame()
        
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "data_files_exist": data_files_exist,
            "models_trained": pm_service.is_trained,
            "data_summary": {
                "equipment_count": len(equipment_df),
                "maintenance_records": len(maintenance_df),
                "incident_records": len(incident_df),
                "total_points": len(equipment_df) + len(maintenance_df) + len(incident_df)
            },
            "training_results": training_results
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "error": str(e)
        }

if __name__ == "__main__":
    import uvicorn
    print("🌐 Starting Sentinel2 Predictive Maintenance Server")
    print("📊 Using new historical data approach")
    print("🔗 Available at: http://127.0.0.1:8000")
    
    # Use dynamic port or default
    port = int(os.environ.get("PORT", 8000))
    
    uvicorn.run(app, host="127.0.0.1", port=port)
