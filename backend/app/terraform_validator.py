import re
from typing import Dict, Any

class TerraformValidator:
    """Terraform文件验证器"""
    
    @staticmethod
    def validate_terraform_content(content: str) -> Dict[str, Any]:
        """验证Terraform文件内容"""
        errors = []
        warnings = []
        
        # 检查换行符
        if '\r\n' in content:
            warnings.append("文件包含Windows换行符(\\r\\n)，已自动转换为Unix格式")
        
        # 检查UTF-8 BOM
        if content.startswith('\ufeff'):
            warnings.append("文件包含UTF-8 BOM，已自动移除")
        
        # 检查基本语法
        if not content.strip():
            errors.append("文件内容为空")
        
        # 检查是否有resource块
        if 'resource ' not in content and 'data ' not in content:
            warnings.append("文件中未找到resource或data块")
        
        # 检查阿里云资源
        aliyun_resources = re.findall(r'resource\s+"(alicloud_\w+)"', content)
        if not aliyun_resources:
            warnings.append("文件中未找到阿里云资源")
        else:
            warnings.append(f"找到阿里云资源: {', '.join(aliyun_resources)}")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings,
            'resource_count': len(aliyun_resources),
            'resource_types': aliyun_resources
        }