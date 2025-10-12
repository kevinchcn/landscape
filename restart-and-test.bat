@echo off
echo ========================================
echo 重启服务并测试
echo ========================================

echo 1. 停止服务...
docker-compose down

echo.
echo 2. 启动服务...
docker-compose up -d

echo.
echo 3. 等待服务启动...
timeout /t 10 /nobreak

echo.
echo 4. 检查服务状态...
docker-compose ps

echo.
echo 5. 测试后端连接...
curl -s http://localhost:18000/health && echo " ✅ 后端服务正常" || echo " ❌ 后端服务异常"

echo.
echo 6. 运行测试...
call run-container-test.bat

echo.
pause