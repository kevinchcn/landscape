# 使用简单的配置类
from .simple_config import settings

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Optional
import uvicorn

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
    return {"message": "Terraform Canvas Generator API", "status": "healthy"}

@app.get("/health")
async def health_check():
    """健康检查"""
    try:
        grafana_healthy = grafana_client.test_connection(retries=2, delay=3)
        prometheus_ds = False
        
        if grafana_healthy:
            prometheus_ds = grafana_client.search_data_source()
        
        return {
            "status": "healthy",
            "service": "terraform-canvas-generator",
            "version": "1.0.0",
            "grafana_connected": grafana_healthy,
            "prometheus_datasource": prometheus_ds,
            "grafana_url": settings.grafana_url,
            "prometheus_url": settings.prometheus_url
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "grafana_url": settings.grafana_url,
            "prometheus_url": settings.prometheus_url
        }

@app.post("/api/parse-terraform")
async def parse_terraform(file: UploadFile = File(...)):
    """解析Terraform配置"""
    try:
        # 检查文件类型
        if not file.filename or not (file.filename.endswith('.tf') or file.filename.endswith('.json')):
            raise HTTPException(status_code=400, detail="只支持 .tf 或 .json 文件")
        
        content = await file.read()
        tf_content = content.decode('utf-8')
        
        print(f"Received Terraform file: {file.filename}")  # 调试信息
        
        # 首先尝试使用主解析器
        try:
            result = terraform_parser.parse_terraform(tf_content)
            print("Primary parser succeeded")  # 调试信息
        except Exception as primary_error:
            print(f"Primary parser failed: {primary_error}")  # 调试信息
            # 主解析器失败时使用备用解析器
            try:
                from .terraform_regex_parser import TerraformRegexParser
                regex_parser = TerraformRegexParser()
                result = regex_parser.parse_terraform(tf_content)
                print("Fallback parser succeeded")  # 调试信息
                result['parser_used'] = 'regex_fallback'
            except Exception as fallback_error:
                print(f"Fallback parser also failed: {fallback_error}")  # 调试信息
                raise ValueError(f"所有解析方法都失败: {primary_error}")
        
        return JSONResponse(content=result)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"解析失败: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")

@app.post("/api/generate-canvas")
async def generate_canvas(request_data: dict):
    """生成Canvas配置"""
    try:
        terraform_data = request_data.get('terraform_data', {})
        title = request_data.get('title', '基础设施监控')
        
        # 确保标题不为空
        if not title or title.strip() == "":
            title = "基础设施监控"
        
        print(f"Generating canvas with title: '{title}'")
        print(f"Terraform data resources: {len(terraform_data.get('resources', []))}")
        
        if not terraform_data:
            raise HTTPException(status_code=400, detail="缺少 terraform_data")
            
        canvas_config = canvas_generator.generate_canvas(terraform_data, title)
        
        # 调试信息
        print(f"Canvas generated successfully")
        print(f"  Title: {canvas_config.get('title')}")
        print(f"  Panels: {len(canvas_config.get('panels', []))}")
        if canvas_config.get('panels'):
            panel = canvas_config['panels'][0]
            print(f"  Panel type: {panel.get('type')}")
            if 'canvas' in panel:
                print(f"  Elements: {len(panel['canvas'].get('elements', []))}")
        
        return JSONResponse(content=canvas_config)
    except Exception as e:
        print(f"Error generating canvas: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"生成Canvas失败: {str(e)}")
    
@app.post("/api/deploy-to-grafana")
async def deploy_to_grafana(canvas_config: dict):
    """部署到Grafana"""
    try:
        # 测试Grafana连接
        if not grafana_client.test_connection():
            raise HTTPException(
                status_code=503, 
                detail="无法连接到Grafana。请检查：\n1. Grafana是否运行在 http://localhost:18300\n2. API Key是否正确配置\n3. 网络连接是否正常"
            )
        
        # 创建Dashboard
        dashboard_url = grafana_client.create_dashboard(canvas_config)
        
        if dashboard_url:
            return {
                "success": True, 
                "url": dashboard_url,
                "message": "监控大屏部署成功"
            }
        else:
            raise HTTPException(
                status_code=500, 
                detail="创建Dashboard失败。请检查Grafana API Key权限和网络连接"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"部署失败: {str(e)}\n请检查Grafana配置和API Key"
        )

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
            "resource_types": terraform_data['metadata']['resource_types'],
            "message": "Terraform配置解析并部署成功"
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