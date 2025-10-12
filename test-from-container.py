#!/usr/bin/env python3
"""
在容器内运行的测试脚本
"""
import requests
import json
import os
import time

def test_from_container():
    """在容器内测试Canvas创建"""
    
    print("🚀 在容器内测试Canvas创建...")
    
    # 在容器内，后端服务在8000端口
    backend_url = "http://backend:8000"
    print(f"后端服务URL: {backend_url}")
    
    # 首先检查后端健康状态
    try:
        health_response = requests.get(f"{backend_url}/health", timeout=10)
        print(f"✅ 后端健康状态: {health_response.status_code}")
        if health_response.status_code == 200:
            health_data = health_response.json()
            print(f"   📊 服务状态: {health_data.get('status')}")
            print(f"   🔗 Grafana连接: {health_data.get('grafana_connected')}")
    except Exception as e:
        print(f"❌ 后端健康检查失败: {e}")
        return
    
    # 创建最简单的Canvas配置
    simple_canvas = {
        "dashboard": {
            "title": "容器内测试Canvas",
            "description": "在容器内创建的Canvas测试",
            "tags": ["test", "container"],
            "style": "dark",
            "timezone": "browser",
            "panels": [
                {
                    "id": 1,
                    "type": "canvas",
                    "title": "容器测试Canvas",
                    "gridPos": {"h": 20, "w": 24, "x": 0, "y": 0},
                    "options": {
                        "inlineEditing": True,
                        "showAdvancedTypes": True
                    },
                    "fieldConfig": {
                        "defaults": {
                            "color": {"mode": "palette-classic"}
                        }
                    },
                    "canvas": {
                        "elements": [
                            {
                                "type": "text",
                                "name": "container_text",
                                "placement": {"x": 50, "y": 50, "width": 400, "height": 40},
                                "config": {
                                    "text": "在容器内创建的Canvas! 🐳",
                                    "fontSize": 22,
                                    "fontWeight": "bold",
                                    "color": "#ffffff"
                                }
                            },
                            {
                                "type": "rectangle", 
                                "name": "container_box",
                                "placement": {"x": 50, "y": 120, "width": 400, "height": 150},
                                "config": {
                                    "background": "#45B7D1",
                                    "border": {"color": "#2C3E50", "width": 3},
                                    "cornerRadius": 12
                                }
                            },
                            {
                                "type": "text",
                                "name": "status_text",
                                "placement": {"x": 80, "y": 150, "width": 340, "height": 25},
                                "config": {
                                    "text": "如果看到这个，Canvas配置是正确的!",
                                    "fontSize": 16,
                                    "fontWeight": "bold",
                                    "color": "#ffffff"
                                }
                            },
                            {
                                "type": "text",
                                "name": "instruction_text",
                                "placement": {"x": 80, "y": 190, "width": 340, "height": 60},
                                "config": {
                                    "text": "这说明:\n1. Canvas配置格式正确\n2. Grafana API工作正常\n3. 部署流程成功",
                                    "fontSize": 14,
                                    "color": "#e9ecef"
                                }
                            }
                        ],
                        "connections": []
                    }
                }
            ],
            "time": {"from": "now-1h", "to": "now"},
            "refresh": "30s",
            "schemaVersion": 37,
            "version": 1
        },
        "folderId": 0,
        "overwrite": True
    }
    
    print("✅ 测试配置已创建")
    
    # 尝试部署
    try:
        print("📤 正在部署到Grafana...")
        deploy_url = f"{backend_url}/api/deploy-to-grafana"
        print(f"部署URL: {deploy_url}")
        
        response = requests.post(
            deploy_url,
            json=simple_canvas,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 部署成功!")
            print(f"   📊 Dashboard URL: {result.get('url')}")
            print(f"   💡 消息: {result.get('message')}")
        else:
            print(f"❌ 部署失败: {response.status_code}")
            print(f"   🔍 错误信息: {response.text}")
            
    except Exception as e:
        print(f"❌ 部署异常: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_from_container()