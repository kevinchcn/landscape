import os
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Grafana配置
    grafana_url: str = os.getenv("GRAFANA_URL", "http://localhost:3000")
    grafana_api_key: str = os.getenv("GRAFANA_API_KEY", "")
    
    # Prometheus配置
    prometheus_url: str = os.getenv("PROMETHEUS_URL", "http://localhost:9090")
    
    # 应用配置
    app_host: str = os.getenv("APP_HOST", "0.0.0.0")
    app_port: int = int(os.getenv("APP_PORT", "8000"))
    debug: bool = os.getenv("DEBUG", "true").lower() == "true"
    
    # CORS配置 - 允许所有前端端口
    cors_origins: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001", 
        "http://localhost:5173",
        "http://localhost:18001",
        "http://127.0.0.1:18001",
        "http://localhost:80",
        "http://127.0.0.1:80"
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()