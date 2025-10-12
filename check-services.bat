@echo off
echo ========================================
echo 检查服务状态
echo ========================================

echo 1. 检查Docker容器状态...
docker-compose ps

echo.
echo 2. 检查后端服务日志...
docker-compose logs backend --tail=20

echo.
echo 3. 测试后端健康检查...
curl -s http://localhost:18000/health || echo "后端服务无法访问"

echo.
echo 4. 检查Grafana...
curl -s http://localhost:18300/api/health || echo "Grafana无法访问"

echo.
pause