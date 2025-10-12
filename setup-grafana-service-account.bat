@echo off
echo ========================================
echo Grafana Service Account Setup
echo ========================================

echo Waiting for Grafana to start...
timeout /t 10 /nobreak

echo Step 1: Creating Service Account...
curl -X POST -H "Content-Type: application/json" -d "{\"name\":\"terraform-sa\", \"role\":\"Admin\"}" http://admin:admin@localhost:18300/api/serviceaccounts > sa_response.json 2>nul

echo Step 2: Extracting Service Account ID...
for /f "tokens=2 delims=:" %%a in ('findstr "id" sa_response.json') do (
    set SA_ID=%%a
)
set SA_ID=%SA_ID:"=%
set SA_ID=%SA_ID: =%
set SA_ID=%SA_ID:,=%

if "%SA_ID%"=="" (
    echo Failed to create Service Account
    echo Response: 
    type sa_response.json
    goto :manual_setup
)

echo Service Account created with ID: %SA_ID%

echo Step 3: Creating Service Account Token...
curl -X POST -H "Content-Type: application/json" -d "{\"name\":\"terraform-token\"}" http://admin:admin@localhost:18300/api/serviceaccounts/%SA_ID%/tokens > token_response.json 2>nul

echo Step 4: Extracting Token...
for /f "tokens=2 delims=:" %%a in ('findstr "key" token_response.json') do (
    set API_TOKEN=%%a
)
set API_TOKEN=%API_TOKEN:"=%
set API_TOKEN=%API_TOKEN: =%
set API_TOKEN=%API_TOKEN:,=%

if "%API_TOKEN%"=="" (
    echo Failed to create Service Account Token
    echo Response:
    type token_response.json
    goto :manual_setup
)

echo Step 5: Saving token to .env file...
echo GRAFANA_API_KEY=%API_TOKEN% > .env
echo GRAFANA_URL=http://host.docker.internal:18300 >> .env
echo PROMETHEUS_URL=http://host.docker.internal:19090 >> .env
echo DEBUG=True >> .env

echo.
echo SUCCESS! Service Account Token created and saved to .env
echo Token: %API_TOKEN%
del sa_response.json token_response.json 2>nul
goto :success

:manual_setup
echo.
echo ========================================
echo MANUAL SETUP REQUIRED
echo ========================================
echo Please follow these steps:
echo.
echo 1. Open Grafana: http://localhost:18300
echo    Login: admin / admin
echo.
echo 2. Create Service Account:
echo    - Go to Administration -> Service Accounts
echo    - Click "Add service account"
echo    - Name: "terraform-sa"
echo    - Role: "Admin"
echo    - Click "Create"
echo.
echo 3. Create Token:
echo    - Click on the new service account
echo    - Go to "Tokens" tab
echo    - Click "Add token"
echo    - Name: "terraform-token"
echo    - Click "Generate token"
echo    - COPY the generated token (only shown once!)
echo.
echo 4. Update .env file:
echo    - Open .env file in project root
echo    - Set: GRAFANA_API_KEY=your_copied_token
echo.
pause
goto :eof

:success
echo.
echo Setup completed! You can now use the application.
echo Restarting backend to apply changes...
docker-compose restart backend
timeout /t 5
echo.
echo Test connection:
curl http://localhost:18000/health
pause