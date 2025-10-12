@echo off
echo ========================================
echo Complete Fix for Grafana API Key Issues
echo ========================================

echo Step 1: Stopping services...
docker-compose down

echo Step 2: Starting services...
docker-compose up -d

echo Step 3: Waiting for Grafana to start...
timeout /t 20

echo Step 4: Setting up API Key...
echo Please follow the manual setup process...
call setup-grafana-simple.bat

echo Step 5: Testing configuration...
call check-grafana.bat

echo Step 6: Restarting backend to pick up new API Key...
docker-compose restart backend

echo.
echo Fix completed! Try deploying again.
pause