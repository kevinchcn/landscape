#!/usr/bin/env python3
"""
调试Canvas配置生成
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend', 'app'))

from terraform_parser import TerraformParser
from canvas_generator import CanvasGenerator

def debug_canvas_generation():
    """调试Canvas生成过程"""
    
    # 测试Terraform内容
    test_tf = """
resource "alicloud_vpc" "test" {
  name       = "test-vpc"
  cidr_block = "10.1.0.0/21"
}

resource "alicloud_instance" "test" {
  instance_name = "test-ecs"
  instance_type = "ecs.n4.small"
}
"""
    
    print("Testing Canvas generation...")
    
    # 解析Terraform
    parser = TerraformParser()
    try:
        terraform_data = parser.parse_terraform(test_tf)
        print(f"✓ Parsed {len(terraform_data['resources'])} resources")
        for resource in terraform_data['resources']:
            print(f"  - {resource['type']}.{resource['name']}")
    except Exception as e:
        print(f"✗ Parse failed: {e}")
        return
    
    # 生成Canvas
    generator = CanvasGenerator()
    try:
        canvas_config = generator.generate_canvas(terraform_data, "测试监控")
        print(f"✓ Canvas generated with {len(canvas_config['panels'][0]['canvas']['elements'])} elements")
        
        # 检查关键字段
        print("\nCanvas配置检查:")
        print(f"  Title: {canvas_config.get('title')}")
        print(f"  SchemaVersion: {canvas_config.get('schemaVersion')}")
        print(f"  Panels count: {len(canvas_config.get('panels', []))}")
        
        if canvas_config.get('panels'):
            panel = canvas_config['panels'][0]
            print(f"  Panel type: {panel.get('type')}")
            if 'canvas' in panel:
                print(f"  Canvas elements: {len(panel['canvas'].get('elements', []))}")
                print(f"  Canvas connections: {len(panel['canvas'].get('connections', []))}")
        
        # 保存配置用于检查
        with open('debug_canvas.json', 'w', encoding='utf-8') as f:
            json.dump(canvas_config, f, indent=2, ensure_ascii=False)
        print(f"✓ Canvas config saved to debug_canvas.json")
        
    except Exception as e:
        print(f"✗ Canvas generation failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_canvas_generation()