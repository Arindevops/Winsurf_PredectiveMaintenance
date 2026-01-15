@echo off
echo Starting Sentinel2 UI in Production Mode...
echo.

REM Navigate to project directory
cd /d "c:\Users\Arindam\Code\CascadeProjects\windsurf-project\Sentinel\Sentinel2"

REM Start server in production mode (no reload, more stable)
echo Starting server on http://127.0.0.1:8000
echo Press Ctrl+C to stop the server
echo.

c:\Users\Arindam\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0\LocalCache\local-packages\Python313\Scripts\uvicorn.exe src.main:app --host 127.0.0.1 --port 8000 --workers 1

pause
