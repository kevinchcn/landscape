import requests
import json
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class GrafanaClient:
    """Grafana API客户端"""
    
    def __init__(self):
        from .config import settings
        self.base_url = settings.grafana_url.rstrip('/')
        self.api_key = settings.grafana_api_key
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        logger.info(f"Grafana client initialized with URL: {self.base_url}")
    
    def test_connection(self) -> bool:
        """测试Grafana连接"""
        try:
            response = requests.get(
                f'{self.base_url}/api/health',
                headers=self.headers,
                timeout=10
            )
            if response.status_code == 200:
                logger.info("Grafana connection test successful")
                return True
            else:
                logger.warning(f"Grafana health check failed: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Grafana connection test failed: {str(e)}")
            return False
    
    def create_dashboard(self, dashboard_config: Dict[str, Any]) -> Optional[str]:
        """创建Dashboard"""
        try:
            payload = {
                'dashboard': dashboard_config,
                'overwrite': True,
                'message': 'Created by Terraform Canvas Generator'
            }
            
            logger.info("Creating dashboard in Grafana...")
            response = requests.post(
                f'{self.base_url}/api/dashboards/db',
                headers=self.headers,
                data=json.dumps(payload),
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                dashboard_url = f"{self.base_url}{result.get('url', '')}"
                logger.info(f"Dashboard created successfully: {dashboard_url}")
                return dashboard_url
            else:
                logger.error(f"Failed to create dashboard: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error calling Grafana API: {str(e)}")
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
                has_prometheus = any(ds['type'] == 'prometheus' for ds in data_sources)
                logger.info(f"Prometheus datasource found: {has_prometheus}")
                return has_prometheus
            return False
        except Exception as e:
            logger.error(f"Error searching datasources: {str(e)}")
            return False