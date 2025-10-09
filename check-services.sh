#!/bin/bash

echo "Checking service health..."

# 检查后端
echo "Backend health:"
curl -f http://localhost:18000/health || echo "Backend is not healthy"

echo ""
echo "Frontend:"
curl -I http://localhost:18001 || echo "Frontend is not responding"

echo ""
echo "Container status:"
docker-compose ps