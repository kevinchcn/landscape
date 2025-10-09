import requests
import json
from typing import Dict, Any, Optional
from .config import settings

class GrafanaClient:
    """Grafana API客户端"""
    
    def __init__(self):
        self.base_url = settings.grafana_url.rstrip('/')
        self.api_key = settings.grafana_api_key
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
    
    def test_connection(self) -> bool:
        """测试Grafana连接"""
        try:
            response = requests.get(
                f'{self.base_url}/api/health',
                headers=self.headers,
                timeout=10
            )
            return response.status_code == 200
        except Exception:
            return False
    
    def create_dashboard(self, dashboard_config: Dict[str, Any]) -> Optional[str]:
        """创建Dashboard"""
        try:
            payload = {
                'dashboard': dashboard_config,
                'overwrite': True,
                'message': 'Created by Terraform Canvas Generator'
            }
            
            response = requests.post(
                f'{self.base_url}/api/dashboards/db',
                headers=self.headers,
                data=json.dumps(payload),
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return f"{self.base_url}{result.get('url', '')}"
            else:
                print(f"创建Dashboard失败: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"调用Grafana API出错: {str(e)}")
            return None
    
    def search_data_source(self) -> bool:
        """检查Prometheus数据源是否存在"""
        try:
            response = requests.get(
                f'{self.base_url}/api/datasources',
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data_sources = response.json()
                return any(ds['type'] == 'prometheus' for ds in data_sources)
            return False
        except Exception:
            return False