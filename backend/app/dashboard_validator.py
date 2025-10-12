import json
from typing import Dict, Any, List

class DashboardValidator:
    """Dashboard配置验证器"""
    
    @staticmethod
    def validate_dashboard_config(config: Dict[str, Any]) -> List[str]:
        """验证Dashboard配置"""
        errors = []
        
        # 检查标题
        if not config.get('title'):
            errors.append("Dashboard标题不能为空")
        
        # 检查schemaVersion
        if 'schemaVersion' not in config:
            errors.append("缺少schemaVersion字段")
        
        # 检查panels
        if 'panels' not in config or not isinstance(config['panels'], list):
            errors.append("缺少panels数组")
        elif len(config['panels']) == 0:
            errors.append("panels数组为空")
        else:
            # 检查第一个panel是否是canvas类型
            first_panel = config['panels'][0]
            if first_panel.get('type') != 'canvas':
                errors.append("第一个panel不是canvas类型")
            if 'canvas' not in first_panel:
                errors.append("canvas panel缺少canvas配置")
            elif 'elements' not in first_panel['canvas']:
                errors.append("canvas配置缺少elements")
        
        return errors
    
    @staticmethod
    def ensure_required_fields(config: Dict[str, Any]) -> Dict[str, Any]:
        """确保配置包含所有必要字段"""
        validated_config = config.copy()
        
        # 确保标题存在
        if not validated_config.get('title'):
            validated_config['title'] = "基础设施监控"
        
        # 确保schemaVersion存在
        if 'schemaVersion' not in validated_config:
            validated_config['schemaVersion'] = 37
        
        # 确保时间范围存在
        if 'time' not in validated_config:
            validated_config['time'] = {
                "from": "now-1h",
                "to": "now"
            }
        
        # 确保时区存在
        if 'timezone' not in validated_config:
            validated_config['timezone'] = "browser"
        
        # 确保panels数组存在且正确
        if 'panels' not in validated_config or not validated_config['panels']:
            validated_config['panels'] = [{
                "id": 1,
                "type": "canvas",
                "title": validated_config['title'],
                "gridPos": {"h": 20, "w": 24, "x": 0, "y": 0},
                "canvas": {
                    "elements": [],
                    "connections": []
                }
            }]
        
        # 确保tags存在
        if 'tags' not in validated_config:
            validated_config['tags'] = ["terraform", "generated"]
        
        # 确保description存在
        if 'description' not in validated_config:
            from datetime import datetime
            validated_config['description'] = f"由Terraform配置自动生成 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        return validated_config