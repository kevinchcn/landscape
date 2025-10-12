import json
from datetime import datetime
from typing import Dict, List, Any

class CanvasGenerator:
    """Grafana Canvas配置生成器"""
    
    # 监控指标映射
    METRICS_MAPPING = {
        'alicloud_instance': {
            'cpu_usage': '100 - (avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)',
            'memory_usage': '(node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes) / node_memory_MemTotal_bytes * 100',
        },
        'alicloud_slb': {
            'qps': 'rate(slb_requests_total[5m])',
            'connection_count': 'slb_active_connections',
        },
        'alicloud_db_instance': {
            'cpu_usage': 'rds_cpu_usage',
            'memory_usage': 'rds_memory_usage',
        },
        'alicloud_kvstore_instance': {
            'memory_usage': 'redis_memory_usage',
            'connected_clients': 'redis_connected_clients',
        }
    }
    
    # 颜色配置
    COLORS = {
        'alicloud_instance': '#FF6B6B',      # 红色 - 计算
        'alicloud_vpc': '#4ECDC4',           # 青色 - 网络
        'alicloud_vswitch': '#4ECDC4',       # 青色 - 网络
        'alicloud_slb': '#45B7D1',           # 蓝色 - 负载均衡
        'alicloud_db_instance': '#96CEB4',   # 绿色 - 数据库
        'alicloud_kvstore_instance': '#FECA57', # 黄色 - 缓存
        'alicloud_oss_bucket': '#FF9FF3',    # 粉色 - 存储
        'default': '#95a5a6'                 # 灰色 - 默认
    }
    
    def generate_canvas(self, terraform_data: Dict, title: str = "基础设施监控") -> Dict[str, Any]:
        """生成Canvas配置"""
        # 确保标题不为空
        if not title or title.strip() == "":
            title = "基础设施监控"
        
        resources = terraform_data['resources']
        
        print(f"Generating canvas for {len(resources)} resources with title: '{title}'")
        
        # 创建Canvas元素
        elements = self._create_canvas_elements(resources, title)
        
        # 构建完整Canvas配置
        canvas_config = {
            "title": title,
            "description": f"由Terraform配置自动生成 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "tags": ["terraform", "generated"],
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
                    "fieldConfig": {
                        "defaults": {
                            "color": {"mode": "palette-classic"}
                        }
                    },
                    "canvas": {
                        "elements": elements,
                        "connections": self._create_connections(terraform_data.get('relationships', []))
                    }
                }
            ],
            "time": {
                "from": "now-1h",
                "to": "now"
            },
            "refresh": "30s",
            "schemaVersion": 37,
            "version": 1,
            "links": []
        }
        
        print(f"Canvas config generated with {len(elements)} elements")
        return canvas_config
    
    def _create_canvas_elements(self, resources: List[Dict], title: str) -> List[Dict[str, Any]]:
        """创建所有Canvas元素"""
        elements = []
        
        # 添加主标题
        elements.append({
            "type": "text",
            "name": "main_title",
            "config": {
                "text": title,
                "fontSize": 24,
                "fontWeight": "bold",
                "color": "#ffffff"
            },
            "placement": {"x": 50, "y": 30, "width": 800, "height": 40}
        })
        
        # 为每个资源创建元素
        x_start = 50
        y_start = 100
        elements_per_row = 3
        card_width = 350
        card_height = 180
        horizontal_gap = 20
        vertical_gap = 20
        
        for i, resource in enumerate(resources):
            row = i // elements_per_row
            col = i % elements_per_row
            
            x = x_start + col * (card_width + horizontal_gap)
            y = y_start + row * (card_height + vertical_gap)
            
            resource_elements = self._create_resource_element(resource, x, y, card_width, card_height)
            elements.extend(resource_elements)
        
        return elements
    
    def _create_resource_element(self, resource: Dict, x: int, y: int, width: int, height: int) -> List[Dict[str, Any]]:
        """为单个资源创建Canvas元素"""
        elements = []
        
        # 资源主框架
        frame_id = f"frame_{resource['id']}"
        elements.append({
            "type": "rectangle",
            "name": frame_id,
            "config": {
                "background": self.COLORS.get(resource['type'], self.COLORS['default']),
                "border": {
                    "color": "#2C3E50",
                    "width": 2
                },
                "cornerRadius": 8
            },
            "placement": {"x": x, "y": y, "width": width, "height": height}
        })
        
        # 资源类型标题
        elements.append({
            "type": "text",
            "name": f"title_{resource['id']}",
            "config": {
                "text": resource['display_name'],
                "fontSize": 16,
                "fontWeight": "bold",
                "color": "#ffffff"
            },
            "placement": {"x": x + 10, "y": y + 15, "width": width - 20, "height": 20}
        })
        
        # 资源名称
        elements.append({
            "type": "text",
            "name": f"name_{resource['id']}",
            "config": {
                "text": resource['name'],
                "fontSize": 12,
                "color": "#e9ecef"
            },
            "placement": {"x": x + 10, "y": y + 40, "width": width - 20, "height": 16}
        })
        
        # 分隔线
        elements.append({
            "type": "rectangle",
            "name": f"divider_{resource['id']}",
            "config": {
                "background": "#6c757d",
                "border": {"width": 0}
            },
            "placement": {"x": x + 10, "y": y + 65, "width": width - 20, "height": 1}
        })
        
        # 添加监控指标
        metrics = self.METRICS_MAPPING.get(resource['type'], {})
        metric_items = list(metrics.items())[:3]  # 只显示前3个指标
        
        for j, (metric_key, promql) in enumerate(metric_items):
            metric_y = y + 80 + j * 30
            
            # 指标标签
            elements.append({
                "type": "text",
                "name": f"label_{resource['id']}_{metric_key}",
                "config": {
                    "text": self._get_metric_display_name(metric_key),
                    "fontSize": 11,
                    "color": "#adb5bd"
                },
                "placement": {"x": x + 15, "y": metric_y, "width": 80, "height": 14}
            })
            
            # 指标值（模拟数据）
            elements.append({
                "type": "text",
                "name": f"value_{resource['id']}_{metric_key}",
                "config": {
                    "text": f"{j * 25 + 15}%",  # 模拟数据
                    "fontSize": 12,
                    "fontWeight": "bold",
                    "color": "#ffffff"
                },
                "placement": {"x": x + 100, "y": metric_y, "width": 40, "height": 15}
            })
            
            # 进度条背景
            elements.append({
                "type": "rectangle",
                "name": f"bar_bg_{resource['id']}_{metric_key}",
                "config": {
                    "background": "#495057",
                    "border": {"width": 0},
                    "cornerRadius": 4
                },
                "placement": {"x": x + 150, "y": metric_y + 2, "width": 180, "height": 10}
            })
            
            # 进度条填充
            fill_width = (j * 25 + 15) * 1.8  # 根据模拟数据计算宽度
            elements.append({
                "type": "rectangle",
                "name": f"bar_fill_{resource['id']}_{metric_key}",
                "config": {
                    "background": self._get_progress_color(j * 25 + 15),
                    "border": {"width": 0},
                    "cornerRadius": 4
                },
                "placement": {"x": x + 150, "y": metric_y + 2, "width": fill_width, "height": 10}
            })
        
        return elements
    
    def _create_connections(self, relationships: List[Dict]) -> List[Dict[str, Any]]:
        """创建连接线"""
        connections = []
        
        for i, relationship in enumerate(relationships):
            connections.append({
                "source": {
                    "id": f"frame_{relationship['from']}",
                    "point": "right"
                },
                "target": {
                    "id": f"frame_{relationship['to']}",
                    "point": "left"
                },
                "style": {
                    "color": "#6c757d",
                    "stroke": "dashed",
                    "lineWidth": 2
                }
            })
        
        return connections
    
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
            'connection_usage': '连接使用率',
            'flow_in': '流入流量',
            'flow_out': '流出流量',
            'storage_size': '存储大小',
            'request_count': '请求数',
            'connected_clients': '客户端连接数'
        }
        return names.get(metric_key, metric_key)
    
    def _get_progress_color(self, value: int) -> str:
        """根据数值获取进度条颜色"""
        if value < 50:
            return "#28a745"  # 绿色
        elif value < 80:
            return "#ffc107"  # 黄色
        else:
            return "#dc3545"  # 红色