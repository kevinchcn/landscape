#!/bin/bash

echo "Setting up Grafana with proper network configuration..."

# 等待Grafana完全启动
echo "Waiting for Grafana to start..."
until curl -s http://localhost:18300/api/health > /dev/null; do
    echo "Grafana not ready yet, waiting 5 seconds..."
    sleep 5
done

echo "Grafana is ready!"

# 创建API Key
echo "Creating Grafana API Key..."
API_RESPONSE=$(curl -s -X POST -H "Content-Type: application/json" \
  -d '{"name":"terraform-api", "role":"Admin"}' \
  http://admin:admin@localhost:18300/api/auth/keys)

echo "API Response: $API_RESPONSE"

# 提取API Key
API_KEY=$(echo $API_RESPONSE | grep -o '"key":"[^"]*' | cut -d'"' -f4)

if [ -n "$API_KEY" ]; then
  echo "Grafana API Key created: $API_KEY"
  
  # 更新.env文件
  sed -i.bak '/GRAFANA_API_KEY/d' .env
  echo "GRAFANA_API_KEY=$API_KEY" >> .env
  
  echo "API key saved to .env file"
  
  # 测试API Key
  echo "Testing API Key..."
  TEST_RESPONSE=$(curl -s -H "Authorization: Bearer $API_KEY" http://localhost:18300/api/datasources)
  if [ $? -eq 0 ]; then
    echo "✓ API Key test successful"
  else
    echo "✗ API Key test failed"
  fi
else
  echo "Failed to create API Key"
  echo "Please create one manually in Grafana:"
  echo "1. Go to http://localhost:18300"
  echo "2. Login with admin/admin"
  echo "3. Go to Configuration -> API Keys"
  echo "4. Create key with name 'terraform-api' and Admin role"
  echo "5. Update .env file with the key"
fi