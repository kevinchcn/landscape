import os
from typing import List

class Settings:
    """简单的配置类，不依赖 Pydantic"""
    
    def __init__(self):
        # 从环境变量读取配置，提供默认值
        self.grafana_url = os.getenv("GRAFANA_URL", "http://host.docker.internal:18300")
        self.grafana_api_key = os.getenv("GRAFANA_API_KEY", "test-key")
        
        self.prometheus_url = os.getenv("PROMETHEUS_URL", "http://host.docker.internal:19090")
        
        self.app_host = os.getenv("APP_HOST", "0.0.0.0")
        self.app_port = int(os.getenv("APP_PORT", "8000"))
        self.debug = os.getenv("DEBUG", "true").lower() == "true"
        
        # CORS配置
        self.cors_origins = [
            "http://localhost:3000",
            "http://localhost:3001", 
            "http://localhost:5173",
            "http://localhost:18001",
            "http://127.0.0.1:18001",
            "http://localhost:80",
            "http://127.0.0.1:80"
        ]
        
        # 打印配置信息（调试用）
        print(f"Configuration loaded:")
        print(f"  Grafana URL: {self.grafana_url}")
        print(f"  Prometheus URL: {self.prometheus_url}")
        print(f"  App Host: {self.app_host}")
        print(f"  App Port: {self.app_port}")
        print(f"  Debug: {self.debug}")

# 创建全局配置实例
settings = Settings()