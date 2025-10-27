@echo off
echo Starting Voice Call Web Interface...
echo.
echo Installing dependencies...
pip install -r web_requirements.txt

echo.
echo Starting web server on http://127.0.0.1:8080
echo Press Ctrl+C to stop the server
echo.

python web_interface.py