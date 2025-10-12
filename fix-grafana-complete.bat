@echo off
echo ========================================
echo Complete Grafana Fix
echo ========================================

echo Step 1: Stopping services...
docker-compose down

echo Step 2: Starting fresh...
docker-compose up -d

echo Step 3: Waiting for services to start...
timeout /t 20

echo Step 4: Setting up Grafana Service Account...
call setup-grafana-service-account.bat

if %errorlevel% neq 0 (
    echo Automated setup failed, using manual method...
    call manual-grafana-setup.bat
)

echo Step 5: Final test...
curl http://localhost:18000/health

echo.
echo ========================================
echo SETUP COMPLETE
echo ========================================
echo If you see "grafana_connected": true above,
echo then the setup was successful!
echo.
echo You can now use the application at:
echo http://localhost:18001
pause