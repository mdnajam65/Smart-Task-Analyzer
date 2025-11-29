@echo off
REM START FRONTEND SERVER
echo.
echo ============================================================
echo Task Analyzer - Frontend Server
echo ============================================================
echo.
echo Starting HTTP server for frontend...
echo Open in browser: http://localhost:8001
echo.
echo Keep this window open while using the application
echo Press Ctrl+C to stop the server
echo.
cd /d "%~dp0"
python -m http.server 8001
pause
