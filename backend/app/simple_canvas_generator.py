import json
from datetime import datetime
from typing import Dict, List, Any

class SimpleCanvasGenerator:
    """简单但可工作的Canvas生成器"""
    
    def generate_canvas(self, terraform_data: Dict, title: str = "基础设施监控") -> Dict[str, Any]:
        """生成最简单的Canvas配置"""
        
        resources = terraform_data.get('resources', [])
        print(f"Generating simple canvas for {len(resources)} resources")
        
        # 创建最简单的Canvas元素
        elements = []
        
        # 1. 添加标题
        elements.append({
            "type": "text",
            "name": "main_title",
            "placement": {
                "x": 50,
                "y": 50,
                "width": 500,
                "height": 40
            },
            "config": {
                "text": title,
                "fontSize": 24,
                "fontWeight": "bold",
                "color": "#ffffff"
            }
        })
        
        # 2. 为每个资源添加简单的框和文本
        y_offset = 120
        for i, resource in enumerate(resources):
            # 资源框
            elements.append({
                "type": "rectangle",
                "name": f"box_{i}",
                "placement": {
                    "x": 50,
                    "y": y_offset + i * 80,
                    "width": 400,
                    "height": 60
                },
                "config": {
                    "background": self._get_color(i),
                    "border": {
                        "color": "#2C3E50",
                        "width": 2
                    },
                    "cornerRadius": 5
                }
            })
            
            # 资源类型
            elements.append({
                "type": "text",
                "name": f"type_{i}",
                "placement": {
                    "x": 70,
                    "y": y_offset + i * 80 + 15,
                    "width": 200,
                    "height": 20
                },
                "config": {
                    "text": resource.get('display_name', resource.get('type', 'Unknown')),
                    "fontSize": 14,
                    "fontWeight": "bold",
                    "color": "#ffffff"
                }
            })
            
            # 资源名称
            elements.append({
                "type": "text",
                "name": f"name_{i}",
                "placement": {
                    "x": 70,
                    "y": y_offset + i * 80 + 40,
                    "width": 200,
                    "height": 15
                },
                "config": {
                    "text": resource.get('name', 'Unnamed'),
                    "fontSize": 12,
                    "color": "#e9ecef"
                }
            })
        
        # 构建Dashboard配置
        dashboard_config = {
            "dashboard": {
                "title": title,
                "description": f"由Terraform配置自动生成 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                "tags": ["terraform", "canvas"],
                "style": "dark",
                "timezone": "browser",
                "panels": [
                    {
                        "id": 1,
                        "type": "canvas",
                        "title": "Canvas",
                        "gridPos": {
                            "h": 20,
                            "w": 24, 
                            "x": 0,
                            "y": 0
                        },
                        "options": {
                            "inlineEditing": True,
                            "showAdvancedTypes": True
                        },
                        "fieldConfig": {
                            "defaults": {
                                "color": {
                                    "mode": "palette-classic"
                                }
                            },
                            "overrides": []
                        },
                        "transformations": [],
                        "canvas": {
                            "elements": elements,
                            "connections": [],
                            "root": {
                                "type": "frame",
                                "name": "root",
                                "elements": elements
                            }
                        }
                    }
                ],
                "time": {
                    "from": "now-1h",
                    "to": "now"
                },
                "timepicker": {},
                "refresh": "30s",
                "schemaVersion": 37,
                "version": 1,
                "links": []
            },
            "folderId": 0,
            "overwrite": True
        }
        
        print(f"Generated canvas with {len(elements)} elements")
        return dashboard_config
    
    def _get_color(self, index: int) -> str:
        """根据索引获取颜色"""
        colors = [
            "#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", 
            "#FECA57", "#FF9FF3", "#54A0FF", "#5F27CD"
        ]
        return colors[index % len(colors)]