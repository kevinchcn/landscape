#!/bin/bash

echo "Starting Terraform Canvas Generator..."

# 停止现有容器
docker-compose down

# 构建并启动服务
docker-compose up --build -d

echo "Waiting for services to start..."
sleep 10

# 检查服务状态
echo "Checking services..."
docker-compose ps

echo ""
echo "Services should be available at:"
echo "Frontend: http://localhost:18001"
echo "Backend API: http://localhost:18000"
echo "Grafana: http://localhost:18300"
echo "Prometheus: http://localhost:19090"
echo ""
echo "You can check logs with: docker-compose logs -f"