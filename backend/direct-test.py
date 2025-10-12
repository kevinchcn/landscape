#!/usr/bin/env python3
"""
直接测试Canvas创建
"""
import requests
import json
import os
import sys

def test_direct_canvas():
    """直接测试Canvas创建"""
    
    print("🚀 开始直接测试Canvas创建...")
    
    # 1. 创建最简单的Canvas配置
    simple_canvas = {
        "dashboard": {
            "title": "直接测试Canvas",
            "description": "直接创建的最简单Canvas测试",
            "tags": ["test"],
            "style": "dark",
            "timezone": "browser",
            "panels": [
                {
                    "id": 1,
                    "type": "canvas",
                    "title": "测试Canvas",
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
                                "name": "hello_text",
                                "placement": {"x": 100, "y": 100, "width": 200, "height": 30},
                                "config": {
                                    "text": "Hello Canvas! 🎉",
                                    "fontSize": 18,
                                    "fontWeight": "bold",
                                    "color": "#ffffff"
                                }
                            },
                            {
                                "type": "rectangle", 
                                "name": "test_box",
                                "placement": {"x": 100, "y": 150, "width": 200, "height": 100},
                                "config": {
                                    "background": "#FF6B6B",
                                    "border": {"color": "#2C3E50", "width": 2},
                                    "cornerRadius": 8
                                }
                            },
                            {
                                "type": "text",
                                "name": "box_text",
                                "placement": {"x": 120, "y": 180, "width": 160, "height": 20},
                                "config": {
                                    "text": "这是一个测试框",
                                    "fontSize": 14,
                                    "color": "#ffffff"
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
    
    # 保存测试配置
    with open('direct_test_canvas.json', 'w', encoding='utf-8') as f:
        json.dump(simple_canvas, f, indent=2, ensure_ascii=False)
    
    print("✅ 直接测试Canvas配置已创建到 direct_test_canvas.json")
    
    # 尝试部署
    try:
        print("📤 正在部署到Grafana...")
        response = requests.post(
            "http://localhost:18000/api/deploy-to-grafana",
            json=simple_canvas,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 部署成功!")
            print(f"   📊 Dashboard URL: {result.get('url')}")
            print(f"   💡 请访问上面的URL查看Canvas")
        else:
            print(f"❌ 部署失败: {response.status_code}")
            print(f"   🔍 错误信息: {response.text}")
            
    except Exception as e:
        print(f"❌ 部署异常: {e}")

if __name__ == "__main__":
    test_direct_canvas()