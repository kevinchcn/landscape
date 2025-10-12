#!/usr/bin/env python3
"""
测试网络连接
"""

import requests
import os
import sys

def test_connections():
    """测试各种连接方式"""
    
    test_urls = [
        "http://localhost:18300/api/health",
        "http://host.docker.internal:18300/api/health", 
        "http://grafana:3000/api/health",
        "http://localhost:19090/api/v1/query?query=up",
        "http://host.docker.internal:19090/api/v1/query?query=up",
        "http://prometheus:9090/api/v1/query?query=up"
    ]
    
    print("Testing network connections from within backend container...")
    
    for url in test_urls:
        try:
            response = requests.get(url, timeout=5)
            print(f"✓ {url} - Status: {response.status_code}")
        except Exception as e:
            print(f"✗ {url} - Error: {e}")

if __name__ == "__main__":
    test_connections()