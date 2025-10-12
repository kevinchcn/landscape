#!/usr/bin/env python3
"""
调试后端服务
"""
import requests
import time

def debug_backend():
    print("🔧 调试后端服务...")
    
    # 测试多个可能的URL
    urls = [
        "http://localhost:18000/health",
        "http://backend:8000/health",
        "http://127.0.0.1:18000/health"
    ]
    
    for url in urls:
        print(f"测试 {url} ...")
        try:
            response = requests.get(url, timeout=5)
            print(f"✅ {url} - 状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"   服务状态: {data}")
                return True
        except Exception as e:
            print(f"❌ {url} - 错误: {e}")
    
    print("\n💡 建议:")
    print("1. 运行: docker-compose up -d")
    print("2. 运行: docker-compose logs backend")
    print("3. 检查端口18000是否被占用")
    return False

if __name__ == "__main__":
    debug_backend()