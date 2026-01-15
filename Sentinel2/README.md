# Industrial Sentinel - Python Version

An industrial equipment monitoring and anomaly detection system built with Python.

## Features

- **Data Ingestion**: Upload equipment sensor data in Excel format
- **Anomaly Detection**: Real-time anomaly detection using IsolationForest and rule-based thresholds
- **Failure Prediction**: Equipment failure prediction using HistGradientBoostingClassifier
- **Maintenance Scheduling**: Optimal maintenance schedule recommendations
- **Real-time Dashboard**: Live dashboard showing equipment health, anomalies, and predictions
- **Data Simulation**: Internal tools for simulating sensor and maintenance data

## Tech Stack

- **Backend**: FastAPI
- **ML**: scikit-learn (IsolationForest, HistGradientBoostingClassifier)
- **Data**: pandas, numpy
- **Visualization**: Plotly
- **Frontend**: HTML/CSS/JavaScript with Jinja2 templates

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Access the dashboard
open http://localhost:8000
```

## Project Structure

```
Sentinel2/
├── src/
│   ├── models/          # Data models and schemas
│   ├── services/        # Business logic and ML services
│   ├── api/             # API endpoints
│   ├── utils/           # Utility functions
│   └── data/            # Data generation and simulation
├── static/              # CSS, JS, images
├── templates/           # HTML templates
└── tests/               # Test files
```

## API Endpoints

- `GET /` - Main dashboard
- `GET /api/equipment` - Get all equipment
- `GET /api/sensor-data` - Get sensor readings
- `GET /api/anomalies` - Get detected anomalies
- `GET /api/maintenance` - Get maintenance schedule
- `POST /api/upload` - Upload sensor data
- `POST /api/detect-anomalies` - Run anomaly detection

## Configuration

Anomaly detection parameters can be configured through environment variables or the config file.
