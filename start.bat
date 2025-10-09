@echo off
echo Starting Terraform Canvas Generator...

docker-compose down
docker-compose up --build -d

timeout /t 10 /nobreak

echo Checking services...
docker-compose ps

echo.
echo Services should be available at:
echo Frontend: http://localhost:18001
echo Backend API: http://localhost:18000  
echo Grafana: http://localhost:18300
echo Prometheus: http://localhost:19090
echo.
echo You can check logs with: docker-compose logs -f