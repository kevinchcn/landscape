import json
import re
from typing import Dict, List, Any, Optional
import hcl2

class TerraformParser:
    """Terraform配置解析器"""
    
    # 阿里云资源类型映射
    ALIYUN_RESOURCE_TYPES = {
        'alicloud_instance': {
            'category': 'compute',
            'display_name': 'ECS实例'
        },
        'alicloud_vpc': {
            'category': 'network', 
            'display_name': 'VPC'
        },
        'alicloud_vswitch': {
            'category': 'network',
            'display_name': '虚拟交换机'
        },
        'alicloud_slb': {
            'category': 'network',
            'display_name': '负载均衡'
        },
        'alicloud_db_instance': {
            'category': 'database',
            'display_name': 'RDS实例'
        },
        'alicloud_kvstore_instance': {
            'category': 'database', 
            'display_name': 'Redis实例'
        },
        'alicloud_oss_bucket': {
            'category': 'storage',
            'display_name': 'OSS存储桶'
        },
        'alicloud_nas_file_system': {
            'category': 'storage',
            'display_name': 'NAS文件系统'
        },
        'alicloud_security_group': {
            'category': 'security',
            'display_name': '安全组'
        }
    }
    
    def parse_terraform(self, tf_content: str) -> Dict[str, Any]:
        """解析Terraform配置"""
        try:
            # 预处理：转换Windows换行符为Unix换行符
            tf_content = self._preprocess_content(tf_content)
            
            print(f"Parsing Terraform content: {tf_content[:200]}...")  # 调试信息
            
            # 尝试解析为HCL2
            parsed = hcl2.loads(tf_content)
            print(f"Parsed HCL2 data: {json.dumps(parsed, indent=2, default=str)}")  # 调试信息
            
            return self._extract_resources_from_hcl(parsed)
        except Exception as e:
            print(f"HCL2 parsing error: {str(e)}")  # 调试信息
            # 如果HCL解析失败，尝试JSON格式
            try:
                return self._extract_resources_from_json(tf_content)
            except Exception as json_error:
                print(f"JSON parsing error: {str(json_error)}")  # 调试信息
                raise ValueError(f"无法解析Terraform配置: {str(e)}")
    
    def _preprocess_content(self, content: str) -> str:
        """预处理Terraform内容"""
        # 转换Windows换行符为Unix换行符
        content = content.replace('\r\n', '\n').replace('\r', '\n')
        
        # 移除UTF-8 BOM（如果存在）
        if content.startswith('\ufeff'):
            content = content[1:]
            
        return content
    
    def _extract_resources_from_hcl(self, hcl_data: Dict) -> Dict[str, Any]:
        """从HCL数据提取资源"""
        resources = []
        relationships = []
        
        print(f"HCL data keys: {hcl_data.keys()}")  # 调试信息
        
        # 提取资源 - hcl2 返回的是列表结构
        if 'resource' in hcl_data:
            resource_blocks = hcl_data['resource']
            print(f"Resource blocks: {resource_blocks}")  # 调试信息
            
            for resource_block in resource_blocks:
                for resource_type, resource_instances in resource_block.items():
                    print(f"Processing resource type: {resource_type}")  # 调试信息
                    
                    if resource_type in self.ALIYUN_RESOURCE_TYPES:
                        # resource_instances 是列表，包含多个资源实例
                        for instance_data in resource_instances:
                            for instance_name, config in instance_data.items():
                                print(f"Processing instance: {instance_name}")  # 调试信息
                                resource = self._create_resource_object(
                                    resource_type, instance_name, config
                                )
                                resources.append(resource)
        
        # 构建依赖关系
        relationships = self._build_dependencies(resources, hcl_data)
        
        return {
            'resources': resources,
            'relationships': relationships,
            'metadata': {
                'resource_count': len(resources),
                'resource_types': list(set(r['type'] for r in resources))
            }
        }
    
    def _extract_resources_from_json(self, json_content: str) -> Dict[str, Any]:
        """从JSON格式的terraform plan提取资源"""
        try:
            # 预处理JSON内容
            json_content = self._preprocess_content(json_content)
            plan_data = json.loads(json_content)
            resources = []
            
            # 从terraform plan输出中提取资源
            if 'planned_values' in plan_data and 'root_module' in plan_data['planned_values']:
                resources = self._extract_from_plan(plan_data['planned_values']['root_module'])
            
            return {
                'resources': resources,
                'relationships': [],
                'metadata': {
                    'resource_count': len(resources),
                    'resource_types': list(set(r['type'] for r in resources))
                }
            }
        except json.JSONDecodeError as e:
            raise ValueError(f"无效的JSON格式: {str(e)}")
    
    def _create_resource_object(self, resource_type: str, instance_name: str, config: Dict) -> Dict:
        """创建资源对象"""
        # 提取资源名称
        name = config.get('name', 
                 config.get('instance_name', 
                   config.get('tags', {}).get('name', instance_name)))
        
        # 确保配置是字典类型
        if not isinstance(config, dict):
            config = {}
        
        return {
            'id': f"{resource_type}.{instance_name}",
            'type': resource_type,
            'name': name,
            'display_name': self._get_display_name(resource_type),
            'category': self.ALIYUN_RESOURCE_TYPES.get(resource_type, 'unknown'),
            'attributes': config,
            'region': config.get('region', 'cn-beijing')
        }
    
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
    
    def _build_dependencies(self, resources: List[Dict], hcl_data: Dict) -> List[Dict]:
        """构建资源依赖关系"""
        relationships = []
        resource_refs = {r['id']: r for r in resources}
        
        for resource in resources:
            # 查找依赖引用
            dependencies = self._find_dependencies(resource['attributes'])
            for dep_ref in dependencies:
                if dep_ref in resource_refs:
                    relationships.append({
                        'from': resource['id'],
                        'to': dep_ref,
                        'type': 'dependency'
                    })
        
        return relationships
    
    def _find_dependencies(self, attributes: Dict) -> List[str]:
        """在属性中查找依赖引用"""
        dependencies = []
        
        def extract_refs(obj):
            if isinstance(obj, dict):
                for key, value in obj.items():
                    extract_refs(value)
            elif isinstance(obj, list):
                for item in obj:
                    extract_refs(item)
            elif isinstance(obj, str):
                # 提取形如 alicloud_vpc.main.id 或 ${alicloud_vpc.main.id} 的引用
                matches = re.findall(r'(?:alicloud_\w+\.\w+)', obj)
                dependencies.extend(matches)
        
        extract_refs(attributes)
        return list(set(dependencies))
    
    def _extract_from_plan(self, root_module: Dict) -> List[Dict]:
        """从terraform plan的root_module提取资源"""
        resources = []
        
        def process_module(module, prefix=""):
            if 'resources' in module:
                for resource in module['resources']:
                    if resource['type'] in self.ALIYUN_RESOURCE_TYPES:
                        resources.append({
                            'id': resource['address'],
                            'type': resource['type'],
                            'name': resource.get('name', resource['address']),
                            'display_name': self._get_display_name(resource['type']),
                            'category': self.ALIYUN_RESOURCE_TYPES.get(resource['type'], 'unknown'),
                            'attributes': resource.get('values', {}),
                            'region': resource.get('values', {}).get('region', 'cn-beijing')
                        })
            
            if 'child_modules' in module:
                for child_module in module['child_modules']:
                    process_module(child_module, f"{prefix}{module.get('address', '')}.")
        
        process_module(root_module)
        return resources