@echo off
echo Checking Grafana configuration...

echo 1. Testing Grafana connectivity...
curl -s http://localhost:18300/api/health
if %errorlevel% neq 0 (
    echo ERROR: Cannot connect to Grafana
    echo Make sure Grafana is running on http://localhost:18300
    goto :error
)

echo.
echo 2. Checking API Key in .env file...
if not exist .env (
    echo ERROR: .env file not found
    goto :error
)

set /p API_KEY=<.env
echo Current API Key: %API_KEY%

echo.
echo 3. Testing API Key...
curl -s -H "Authorization: Bearer %GRAFANA_API_KEY%" http://localhost:18300/api/datasources > test_response.json
if %errorlevel% neq 0 (
    echo ERROR: API Key test failed
    goto :error
)

echo SUCCESS: Grafana configuration is correct!
del test_response.json 2>nul
goto :eof

:error
echo.
echo Please run setup-grafana-simple.bat to configure the API Key
pause