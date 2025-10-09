import json
from typing import Dict, List, Any
from datetime import datetime

class CanvasGenerator:
    """Grafana Canvas配置生成器"""
    
    # 监控指标映射
    METRICS_MAPPING = {
        'alicloud_instance': {
            'cpu_usage': 'aliyun_ecs_cpu_utilization{instance_id="$instanceId"}',
            'memory_usage': 'aliyun_ecs_memory_utilization{instance_id="$instanceId"}',
            'disk_usage': 'aliyun_ecs_disk_utilization{instance_id="$instanceId"}',
            'network_in': 'aliyun_ecs_network_in_rate{instance_id="$instanceId"}',
            'network_out': 'aliyun_ecs_network_out_rate{instance_id="$instanceId"}'
        },
        'alicloud_slb': {
            'qps': 'aliyun_slb_qps{instance_id="$instanceId"}',
            'connection_count': 'aliyun_slb_connection_count{instance_id="$instanceId"}',
            'backend_health': 'aliyun_slb_backend_health_status{instance_id="$instanceId"}'
        },
        'alicloud_db_instance': {
            'cpu_usage': 'aliyun_rds_cpu_utilization{instance_id="$instanceId"}',
            'memory_usage': 'aliyun_rds_memory_utilization{instance_id="$instanceId"}',
            'connection_usage': 'aliyun_rds_connection_usage{instance_id="$instanceId"}',
            'disk_usage': 'aliyun_rds_disk_usage{instance_id="$instanceId"}'
        },
        'alicloud_kvstore_instance': {
            'memory_usage': 'aliyun_redis_memory_usage{instance_id="$instanceId"}',
            'connected_clients': 'aliyun_redis_connected_clients{instance_id="$instanceId"}',
            'qps': 'aliyun_redis_qps{instance_id="$instanceId"}'
        }
    }
    
    # 颜色配置
    COLORS = {
        'compute': '#FF6B6B',
        'network': '#4ECDC4', 
        'database': '#45B7D1',
        'storage': '#96CEB4',
        'unknown': '#FECA57'
    }
    
    def generate_canvas(self, terraform_data: Dict, title: str = "基础设施监控") -> Dict[str, Any]:
        """生成Canvas配置"""
        resources = terraform_data['resources']
        relationships = terraform_data['relationships']
        
        # 生成布局
        layout = self._generate_layout(resources)
        
        # 创建Canvas元素
        elements = []
        
        # 添加标题
        elements.append(self._create_title_element(title))
        
        # 为每个资源创建元素
        for resource in resources:
            resource_elements = self._create_resource_elements(resource, layout[resource['id']])
            elements.extend(resource_elements)
        
        # 添加连接线
        for relationship in relationships:
            if relationship['from'] in layout and relationship['to'] in layout:
                connection = self._create_connection_element(
                    relationship['from'], 
                    relationship['to'],
                    layout[relationship['from']],
                    layout[relationship['to']]
                )
                elements.append(connection)
        
        # 构建完整Canvas配置
        canvas_config = {
            "schemaVersion": 36,
            "description": f"由Terraform配置自动生成 - {datetime.now().isoformat()}",
            "model": {
                "background": {
                    "color": "transparent"
                },
                "root": {
                    "type": "frame",
                    "name": "root",
                    "elements": elements
                }
            },
            "connections": []
        }
        
        return canvas_config
    
    def _generate_layout(self, resources: List[Dict]) -> Dict[str, Dict]:
        """生成资源布局"""
        layout = {}
        
        # 按类别分组
        categories = {}
        for resource in resources:
            category = resource['category']
            if category not in categories:
                categories[category] = []
            categories[category] = resources
        
        # 计算布局位置
        y_offset = 100
        for category, category_resources in categories.items():
            # 添加类别标题
            y_offset += 60
            
            # 网格布局类别内资源
            cols = min(3, len(category_resources))
            for i, resource in enumerate(category_resources):
                row = i // cols
                col = i % cols
                
                layout[resource['id']] = {
                    'x': 100 + col * 400,
                    'y': y_offset + row * 250,
                    'width': 380,
                    'height': 200
                }
            
            y_offset += (len(category_resources) + cols - 1) // cols * 250 + 20
        
        return layout
    
    def _create_title_element(self, title: str) -> Dict[str, Any]:
        """创建标题元素"""
        return {
            "type": "text",
            "name": "title",
            "text": title,
            "fontSize": 24,
            "fontWeight": "bold",
            "placement": {
                "x": 50,
                "y": 30,
                "width": 1200,
                "height": 40
            }
        }
    
    def _create_resource_elements(self, resource: Dict, position: Dict) -> List[Dict[str, Any]]:
        """为资源创建所有Canvas元素"""
        elements = []
        
        # 主容器框架
        frame_id = f"frame_{resource['id']}"
        elements.append({
            "type": "frame",
            "name": frame_id,
            "config": {
                "background": self.COLORS.get(resource['category'], '#FECA57'),
                "border": {
                    "color": "#2C3E50",
                    "width": 2
                }
            },
            "placement": position
        })
        
        # 资源名称标题
        elements.append({
            "type": "text",
            "name": f"title_{resource['id']}",
            "text": resource['display_name'],
            "fontSize": 14,
            "fontWeight": "bold",
            "placement": {
                "x": position['x'] + 10,
                "y": position['y'] + 10,
                "width": position['width'] - 20,
                "height": 20
            }
        })
        
        elements.append({
            "type": "text",
            "name": f"name_{resource['id']}",
            "text": resource['name'],
            "fontSize": 12,
            "placement": {
                "x": position['x'] + 10,
                "y": position['y'] + 30,
                "width": position['width'] - 20,
                "height": 16
            }
        })
        
        # 添加监控指标面板
        metric_panels = self._create_metric_panels(resource, position)
        elements.extend(metric_panels)
        
        return elements
    
    def _create_metric_panels(self, resource: Dict, position: Dict) -> List[Dict[str, Any]]:
        """创建指标监控面板"""
        panels = []
        metrics = self.METRICS_MAPPING.get(resource['type'], {})
        
        # 只显示前4个指标
        metric_items = list(metrics.items())[:4]
        
        for i, (metric_key, promql_template) in enumerate(metric_items):
            panel_x = position['x'] + 10
            panel_y = position['y'] + 60 + i * 35
            panel_width = position['width'] - 20
            panel_height = 30
            
            # 构建实际的PromQL查询
            promql = self._build_promql_query(promql_template, resource)
            
            # 指标名称显示
            panels.append({
                "type": "text",
                "name": f"metric_label_{resource['id']}_{metric_key}",
                "text": self._get_metric_display_name(metric_key),
                "fontSize": 10,
                "placement": {
                    "x": panel_x,
                    "y": panel_y,
                    "width": panel_width * 0.4,
                    "height": 12
                }
            })
            
            # 指标值显示（统计面板）
            panels.append({
                "type": "stat",
                "name": f"metric_{resource['id']}_{metric_key}",
                "config": {
                    "graph": {
                        "queries": [
                            {
                                "query": promql,
                                "datasource": {
                                    "type": "prometheus",
                                    "uid": "prometheus"
                                },
                                "refId": "A"
                            }
                        ],
                        "type": "stat",
                        "fieldConfig": {
                            "defaults": {
                                "color": {
                                    "mode": "thresholds"
                                },
                                "thresholds": {
                                    "mode": "absolute",
                                    "steps": [
                                        {"color": "green", "value": None},
                                        {"color": "red", "value": 80}
                                    ]
                                },
                                "unit": self._get_metric_unit(metric_key)
                            }
                        }
                    }
                },
                "placement": {
                    "x": panel_x + panel_width * 0.4,
                    "y": panel_y,
                    "width": panel_width * 0.6,
                    "height": panel_height
                }
            })
        
        return panels
    
    def _build_promql_query(self, template: str, resource: Dict) -> str:
        """构建实际的PromQL查询"""
        # 这里简化处理，实际应该根据资源属性替换变量
        instance_id = resource.get('attributes', {}).get('id', resource['name'])
        return template.replace('$instanceId', f'"{instance_id}"')
    
    def _get_metric_display_name(self, metric_key: str) -> str:
        """获取指标显示名称"""
        names = {
            'cpu_usage': 'CPU使用率',
            'memory_usage': '内存使用率', 
            'disk_usage': '磁盘使用率',
            'network_in': '网络流入',
            'network_out': '网络流出',
            'qps': 'QPS',
            'connection_count': '连接数',
            'backend_health': '后端健康',
            'connection_usage': '连接使用率'
        }
        return names.get(metric_key, metric_key)
    
    def _get_metric_unit(self, metric_key: str) -> str:
        """获取指标单位"""
        if 'usage' in metric_key or 'health' in metric_key:
            return 'percent'
        elif 'network' in metric_key:
            return 'bytes'
        elif 'qps' in metric_key:
            return 'cps'
        else:
            return 'short'
    
    def _create_connection_element(self, from_id: str, to_id: str, from_pos: Dict, to_pos: Dict) -> Dict[str, Any]:
        """创建连接线元素"""
        return {
            "type": "connection",
            "name": f"conn_{from_id}_{to_id}",
            "config": {
                "source": {
                    "id": f"frame_{from_id}",
                    "point": "right"
                },
                "target": {
                    "id": f"frame_{to_id}", 
                    "point": "left"
                },
                "style": {
                    "color": "#95a5a6",
                    "stroke": "dashed",
                    "lineWidth": 2
                }
            }
        }