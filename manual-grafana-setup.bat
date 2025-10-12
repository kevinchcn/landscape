@echo off
echo ========================================
echo Manual Grafana Setup Instructions
echo ========================================

echo 1. Please open Grafana in your browser:
echo    http://localhost:18300
echo    Username: admin
echo    Password: admin
echo.
echo 2. Create a Service Account:
echo    - Click "Administration" (gear icon)
echo    - Select "Service Accounts"
echo    - Click "Add service account"
echo    - Name: terraform-sa
echo    - Role: Admin
echo    - Click "Create"
echo.
echo 3. Create a Token:
echo    - Click on the "terraform-sa" service account
echo    - Go to "Tokens" tab
echo    - Click "Add token"
echo    - Name: terraform-token
echo    - Click "Generate token"
echo    - *** COPY THE TOKEN *** (it will only show once!)
echo.
echo 4. Enter the token below:
set /p GRAFANA_TOKEN="Paste the token here: "

if "%GRAFANA_TOKEN%"=="" (
    echo Error: No token provided
    pause
    exit /b 1
)

echo Saving token to .env file...
echo GRAFANA_API_KEY=%GRAFANA_TOKEN% > .env
echo GRAFANA_URL=http://host.docker.internal:18300 >> .env
echo PROMETHEUS_URL=http://host.docker.internal:19090 >> .env
echo DEBUG=True >> .env

echo.
echo SUCCESS! Token saved to .env file
echo Restarting backend service...
docker-compose restart backend

echo.
echo Waiting for backend to restart...
timeout /t 5

echo Testing connection...
curl http://localhost:18000/health

echo.
echo If you see "grafana_connected": true, setup is successful!
pause