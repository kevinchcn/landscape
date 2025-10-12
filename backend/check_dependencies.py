#!/usr/bin/env python3
"""
检查依赖版本
"""
import pkg_resources

def check_versions():
    dependencies = [
        'fastapi',
        'uvicorn', 
        'pydantic',
        'python-hcl2',
        'requests'
    ]
    
    print("Checking dependency versions:")
    for package in dependencies:
        try:
            version = pkg_resources.get_distribution(package).version
            print(f"✓ {package}: {version}")
        except pkg_resources.DistributionNotFound:
            print(f"✗ {package}: NOT INSTALLED")

if __name__ == "__main__":
    check_versions()