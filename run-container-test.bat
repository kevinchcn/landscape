@echo off
echo ========================================
echo 在容器内运行Canvas测试
echo ========================================

echo 1. 检查服务状态...
docker-compose ps

echo.
echo 2. 复制测试脚本到容器...
docker cp test-from-container.py terraform-canvas-generator-backend-1:/app/test-from-container.py

echo.
echo 3. 在容器内运行测试...
docker-compose exec backend python test-from-container.py

echo.
pause