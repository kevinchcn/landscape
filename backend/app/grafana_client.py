import requests
import json
import time
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class GrafanaClient:
    """Grafana API客户端 - 支持新版 Service Accounts"""
    
    def __init__(self):
        from .simple_config import settings
        self.base_url = settings.grafana_url.rstrip('/')
        self.api_key = settings.grafana_api_key
        self.prometheus_url = settings.prometheus_url
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        logger.info(f"Grafana client initialized with URL: {self.base_url}")
        
        # 验证 API Key 格式
        self._validate_api_key()
    
    def _validate_api_key(self):
        """验证 API Key 格式"""
        if not self.api_key or self.api_key in ["test-key", "your_actual_api_key_here"]:
            logger.error("Invalid API Key detected. Please set a valid GRAFANA_API_KEY in .env file")
            return False
        
        # 检查是否是 Service Account Token 格式 (glsa_ 开头)
        if not self.api_key.startswith('glsa_'):
            logger.warning("API Key doesn't look like a Grafana Service Account token (should start with 'glsa_')")
        
        return True
    
    def test_connection(self, retries: int = 3, delay: int = 5) -> bool:
        """测试Grafana连接，支持重试"""
        if not self._validate_api_key():
            return False
            
        for attempt in range(retries):
            try:
                logger.info(f"Testing Grafana connection (attempt {attempt + 1}/{retries})...")
                
                # 尝试多个端点来测试连接
                endpoints = [
                    '/api/health',
                    '/api/datasources',
                    '/api/folders'
                ]
                
                for endpoint in endpoints:
                    response = requests.get(
                        f'{self.base_url}{endpoint}',
                        headers=self.headers,
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        logger.info(f"Grafana connection test successful via {endpoint}")
                        return True
                    elif response.status_code == 401:
                        logger.error("Authentication failed - Invalid API Key or token")
                        # 提供详细的错误信息
                        self._log_auth_error_details()
                        return False
                    elif response.status_code == 403:
                        logger.error("Permission denied - Token lacks required permissions")
                        return False
                
                logger.warning(f"All endpoints returned non-200 status (attempt {attempt + 1})")
                    
            except requests.exceptions.ConnectionError as e:
                logger.warning(f"Grafana connection failed (attempt {attempt + 1}): {e}")
            except Exception as e:
                logger.error(f"Unexpected error during Grafana connection test: {e}")
            
            if attempt < retries - 1:
                logger.info(f"Waiting {delay} seconds before retry...")
                time.sleep(delay)
        
        logger.error("All Grafana connection attempts failed")
        return False
    
    def _log_auth_error_details(self):
        """记录认证错误的详细信息"""
        logger.error("=" * 50)
        logger.error("GRAFANA AUTHENTICATION ERROR")
        logger.error("=" * 50)
        logger.error("Possible causes:")
        logger.error("1. Invalid or expired API Key/Token")
        logger.error("2. Token doesn't have required permissions")
        logger.error("3. Using old API Key format (new Grafana uses Service Accounts)")
        logger.error("")
        logger.error("Solution:")
        logger.error("1. Go to Grafana -> Administration -> Service Accounts")
        logger.error("2. Create a Service Account with Admin role")
        logger.error("3. Generate a token for that Service Account")
        logger.error("4. Update GRAFANA_API_KEY in .env file with the new token")
        logger.error("=" * 50)
    
    def ensure_prometheus_datasource(self) -> bool:
        """确保Prometheus数据源存在"""
        try:
            # 检查是否已存在Prometheus数据源
            response = requests.get(
                f'{self.base_url}/api/datasources',
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data_sources = response.json()
                for ds in data_sources:
                    if ds['type'] == 'prometheus':
                        logger.info(f"Prometheus datasource already exists: {ds['name']}")
                        return True
            elif response.status_code == 401:
                logger.error("Authentication failed while checking datasources")
                return False
            elif response.status_code == 403:
                logger.error("Permission denied - cannot access datasources")
                return False
            
            # 创建Prometheus数据源
            datasource_config = {
                "name": "Prometheus",
                "type": "prometheus",
                "url": self.prometheus_url,
                "access": "proxy",
                "isDefault": True,
                "jsonData": {
                    "timeInterval": "15s"
                }
            }
            
            logger.info(f"Creating Prometheus datasource with URL: {self.prometheus_url}")
            response = requests.post(
                f'{self.base_url}/api/datasources',
                headers=self.headers,
                data=json.dumps(datasource_config),
                timeout=30
            )
            
            if response.status_code == 200:
                logger.info("Prometheus datasource created successfully")
                return True
            else:
                error_msg = f"Failed to create Prometheus datasource: {response.status_code}"
                if response.status_code == 401:
                    error_msg += " - Authentication failed"
                elif response.status_code == 403:
                    error_msg += " - Permission denied"
                else:
                    error_msg += f" - {response.text}"
                logger.error(error_msg)
                return False
                
        except Exception as e:
            logger.error(f"Error ensuring Prometheus datasource: {str(e)}")
            return False
    
    def create_dashboard(self, dashboard_config: Dict[str, Any]) -> Optional[str]:
        """创建Dashboard"""
        try:
            # 首先验证配置
            from .dashboard_validator import DashboardValidator
            errors = DashboardValidator.validate_dashboard_config(dashboard_config)
            if errors:
                error_msg = f"Dashboard配置验证失败: {', '.join(errors)}"
                logger.error(error_msg)
                raise Exception(error_msg)
            
            # 确保所有必要字段都存在
            validated_config = DashboardValidator.ensure_required_fields(dashboard_config)
            
            logger.info(f"Creating dashboard with title: '{validated_config.get('title', 'Unknown')}'")
            
            # 首先测试连接
            if not self.test_connection():
                raise Exception("Cannot connect to Grafana. Please check:\n1. API Key is valid\n2. Service Account has Admin role\n3. Grafana is accessible")
            
            # 确保数据源存在
            datasource_created = self.ensure_prometheus_datasource()
            if not datasource_created:
                logger.warning("Prometheus datasource not available, but continuing with dashboard creation")
            
            payload = {
                'dashboard': validated_config,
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
                error_msg = f"Failed to create dashboard: {response.status_code}"
                if response.status_code == 400:
                    error_msg += " - Bad Request (可能缺少标题或其他必要字段)"
                elif response.status_code == 401:
                    error_msg += " - Authentication failed"
                elif response.status_code == 403:
                    error_msg += " - Permission denied"
                elif response.status_code == 412:
                    error_msg += " - Dashboard version mismatch"
                else:
                    error_msg += f" - {response.text}"
                logger.error(error_msg)
                raise Exception(error_msg)
                
        except Exception as e:
            logger.error(f"Error calling Grafana API: {str(e)}")
            raise
    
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
            elif response.status_code == 401:
                logger.error("Authentication failed while searching datasources")
                return False
            elif response.status_code == 403:
                logger.error("Permission denied while searching datasources")
                return False
            return False
        except Exception as e:
            logger.error(f"Error searching datasources: {str(e)}")
            return False