import os
from pydantic import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Grafana配置
    grafana_url: str = os.getenv("GRAFANA_URL", "http://localhost:3000")
    grafana_api_key: str = os.getenv("GRAFANA_API_KEY", "")
    
    # Prometheus配置
    prometheus_url: str = os.getenv("PROMETHEUS_URL", "http://localhost:9090")
    
    # 应用配置
    app_host: str = os.getenv("APP_HOST", "0.0.0.0")
    app_port: int = int(os.getenv("APP_PORT", "8000"))
    debug: bool = bool(os.getenv("DEBUG", "True"))
    
    # CORS配置
    cors_origins: list = ["http://localhost:3000", "http://localhost:5173"]
    
    class Config:
        env_file = ".env"

settings = Settings()