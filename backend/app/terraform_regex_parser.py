import re
from typing import Dict, List, Any

class TerraformRegexParser:
    """使用正则表达式解析Terraform配置的备用方案"""
    
    def parse_terraform(self, tf_content: str) -> Dict[str, Any]:
        """使用正则表达式解析Terraform配置"""
        resources = []
        
        # 预处理内容
        tf_content = self._preprocess_content(tf_content)
        
        # 匹配 resource 块的正则表达式
        resource_pattern = r'resource\s+"([^"]+)"\s+"([^"]+)"\s*{([^}]*)}'
        
        matches = re.findall(resource_pattern, tf_content, re.DOTALL)
        
        for resource_type, resource_name, resource_body in matches:
            if resource_type.startswith('alicloud_'):
                attributes = self._parse_resource_body(resource_body)
                resource = {
                    'id': f"{resource_type}.{resource_name}",
                    'type': resource_type,
                    'name': attributes.get('name', resource_name),
                    'display_name': self._get_display_name(resource_type),
                    'category': self._get_category(resource_type),
                    'attributes': attributes,
                    'region': attributes.get('region', 'cn-beijing')
                }
                resources.append(resource)
        
        return {
            'resources': resources,
            'relationships': self._build_relationships(resources, tf_content),
            'metadata': {
                'resource_count': len(resources),
                'resource_types': list(set(r['type'] for r in resources))
            }
        }
    
    def _preprocess_content(self, content: str) -> str:
        """预处理内容"""
        content = content.replace('\r\n', '\n').replace('\r', '\n')
        if content.startswith('\ufeff'):
            content = content[1:]
        return content
    
    def _parse_resource_body(self, body: str) -> Dict[str, Any]:
        """解析resource块内的属性"""
        attributes = {}
        
        # 匹配键值对
        kv_pattern = r'(\w+)\s*=\s*([^\n]+)'
        matches = re.findall(kv_pattern, body)
        
        for key, value in matches:
            value = value.strip()
            
            # 处理字符串值
            if value.startswith('"') and value.endswith('"'):
                attributes[key] = value[1:-1]
            # 处理列表值
            elif value.startswith('[') and value.endswith(']'):
                items = [item.strip().strip('"') for item in value[1:-1].split(',')]
                attributes[key] = items
            # 处理引用值
            elif re.match(r'^\w+\.\w+\.\w+$', value) or re.match(r'^\$\{\w+\.\w+\.\w+\}$', value):
                attributes[key] = value
            else:
                attributes[key] = value
        
        return attributes
    
    def _get_display_name(self, resource_type: str) -> str:
        """获取资源显示名称"""
        display_names = {
            'alicloud_instance': 'ECS实例',
            'alicloud_vpc': 'VPC',
            'alicloud_vswitch': '虚拟交换机',
            'alicloud_slb': '负载均衡',
            'alicloud_db_instance': 'RDS实例',
            'alicloud_kvstore_instance': 'Redis实例',
            'alicloud_oss_bucket': 'OSS存储桶',
            'alicloud_nas_file_system': 'NAS文件系统',
            'alicloud_security_group': '安全组'
        }
        return display_names.get(resource_type, resource_type)
    
    def _get_category(self, resource_type: str) -> str:
        """获取资源类别"""
        categories = {
            'alicloud_instance': 'compute',
            'alicloud_vpc': 'network',
            'alicloud_vswitch': 'network',
            'alicloud_slb': 'network',
            'alicloud_db_instance': 'database',
            'alicloud_kvstore_instance': 'database',
            'alicloud_oss_bucket': 'storage',
            'alicloud_nas_file_system': 'storage',
            'alicloud_security_group': 'security'
        }
        return categories.get(resource_type, 'unknown')
    
    def _build_relationships(self, resources: List[Dict], tf_content: str) -> List[Dict]:
        """构建资源关系"""
        relationships = []
        resource_ids = [r['id'] for r in resources]
        
        for resource in resources:
            for attr_name, attr_value in resource['attributes'].items():
                if isinstance(attr_value, str):
                    # 查找对其他资源的引用
                    ref_matches = re.findall(r'(alicloud_\w+\.\w+)', attr_value)
                    for ref in ref_matches:
                        if ref in resource_ids:
                            relationships.append({
                                'from': resource['id'],
                                'to': ref,
                                'type': 'dependency'
                            })
        
        return relationships