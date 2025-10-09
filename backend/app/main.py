from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Optional
import uvicorn

from .config import settings
from .terraform_parser import TerraformParser
from .canvas_generator import CanvasGenerator
from .grafana_client import GrafanaClient

app = FastAPI(
    title="Terraform Canvas Generator",
    description="将Terraform配置转换为Grafana Canvas监控大屏",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化组件
terraform_parser = TerraformParser()
canvas_generator = CanvasGenerator()
grafana_client = GrafanaClient()

@app.get("/")
async def root():
    return {"message": "Terraform Canvas Generator API"}

@app.get("/health")
async def health_check():
    """健康检查"""
    grafana_healthy = grafana_client.test_connection()
    return {
        "status": "healthy",
        "grafana_connected": grafana_healthy,
        "prometheus_datasource": grafana_client.search_data_source() if grafana_healthy else False
    }

@app.post("/api/parse-terraform")
async def parse_terraform(file: UploadFile = File(...)):
    """解析Terraform配置"""
    try:
        content = await file.read()
        tf_content = content.decode('utf-8')
        
        result = terraform_parser.parse_terraform(tf_content)
        return JSONResponse(content=result)
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"解析失败: {str(e)}")

@app.post("/api/generate-canvas")
async def generate_canvas(
    terraform_data: dict,
    title: str = Form("基础设施监控")
):
    """生成Canvas配置"""
    try:
        canvas_config = canvas_generator.generate_canvas(terraform_data, title)
        return JSONResponse(content=canvas_config)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"生成Canvas失败: {str(e)}")

@app.post("/api/deploy-to-grafana")
async def deploy_to_grafana(canvas_config: dict):
    """部署到Grafana"""
    try:
        # 测试Grafana连接
        if not grafana_client.test_connection():
            raise HTTPException(status_code=503, detail="无法连接到Grafana")
        
        # 创建Dashboard
        dashboard_url = grafana_client.create_dashboard(canvas_config)
        
        if dashboard_url:
            return {"success": True, "url": dashboard_url}
        else:
            raise HTTPException(status_code=500, detail="创建Dashboard失败")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"部署失败: {str(e)}")

@app.post("/api/process-and-deploy")
async def process_and_deploy(
    file: UploadFile = File(...),
    title: str = Form("基础设施监控")
):
    """一站式处理：解析Terraform并部署到Grafana"""
    try:
        # 1. 解析Terraform
        content = await file.read()
        tf_content = content.decode('utf-8')
        terraform_data = terraform_parser.parse_terraform(tf_content)
        
        # 2. 生成Canvas
        canvas_config = canvas_generator.generate_canvas(terraform_data, title)
        
        # 3. 部署到Grafana
        dashboard_url = grafana_client.create_dashboard(canvas_config)
        
        return {
            "success": True,
            "url": dashboard_url,
            "resource_count": len(terraform_data['resources']),
            "resource_types": terraform_data['metadata']['resource_types']
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"处理失败: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug
    )