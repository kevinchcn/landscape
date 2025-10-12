#!/usr/bin/env python3
"""
测试Canvas配置格式
"""
import json

def test_canvas_format():
    """测试Canvas配置格式"""
    
    # 创建一个简单的测试配置
    test_config = {
        "title": "测试Canvas",
        "description": "测试Canvas配置",
        "tags": ["test"],
        "style": "dark",
        "timezone": "browser",
        "panels": [
            {
                "id": 1,
                "type": "canvas",
                "title": "Canvas Panel",
                "gridPos": {"h": 20, "w": 24, "x": 0, "y": 0},
                "options": {
                    "inlineEditing": True,
                    "showAdvancedTypes": True
                },
                "canvas": {
                    "elements": [
                        {
                            "type": "text",
                            "name": "test_title",
                            "config": {
                                "text": "测试标题",
                                "fontSize": 24,
                                "fontWeight": "bold",
                                "color": "#ffffff"
                            },
                            "placement": {"x": 100, "y": 50, "width": 200, "height": 40}
                        },
                        {
                            "type": "rectangle",
                            "name": "test_box",
                            "config": {
                                "background": "#FF6B6B",
                                "border": {
                                    "color": "#2C3E50",
                                    "width": 2
                                },
                                "cornerRadius": 8
                            },
                            "placement": {"x": 100, "y": 120, "width": 300, "height": 150}
                        },
                        {
                            "type": "text",
                            "name": "test_content",
                            "config": {
                                "text": "这是一个测试内容",
                                "fontSize": 14,
                                "color": "#ffffff"
                            },
                            "placement": {"x": 120, "y": 140, "width": 260, "height": 20}
                        }
                    ],
                    "connections": []
                }
            }
        ],
        "time": {
            "from": "now-1h",
            "to": "now"
        },
        "refresh": "30s",
        "schemaVersion": 37,
        "version": 1
    }
    
    # 保存测试配置
    with open('test_canvas_format.json', 'w', encoding='utf-8') as f:
        json.dump(test_config, f, indent=2, ensure_ascii=False)
    
    print("测试Canvas配置已保存到 test_canvas_format.json")
    print("请手动部署此配置测试Canvas是否正常工作:")
    print("curl -X POST -H \"Content-Type: application/json\" -d @test_canvas_format.json http://localhost:18000/api/deploy-to-grafana")

if __name__ == "__main__":
    test_canvas_format()