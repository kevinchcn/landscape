<template>
  <div class="terraform-editor">
    <h3>Terraform 编辑器</h3>
    <div class="editor-actions">
      <button @click="loadExample('simple')" class="btn-secondary">加载完整示例</button>
      <button @click="loadExample('minimal')" class="btn-secondary">加载最小示例</button>
      <button @click="clearEditor" class="btn-secondary">清空编辑器</button>
    </div>
    <textarea 
      v-model="terraformCode" 
      placeholder="在此粘贴您的Terraform代码，或使用上面的按钮加载示例"
      class="code-editor"
      rows="20"
    ></textarea>
    <div class="editor-actions">
      <button @click="validateCode" class="btn-primary">验证代码</button>
      <button @click="submitCode" class="btn-success">提交解析</button>
    </div>
    
    <div v-if="validationResult" class="validation-result">
      <h4>验证结果:</h4>
      <div v-if="validationResult.warnings.length" class="warnings">
        <strong>警告:</strong>
        <ul>
          <li v-for="warning in validationResult.warnings" :key="warning">{{ warning }}</li>
        </ul>
      </div>
      <div v-if="validationResult.resource_count" class="resources">
        <strong>发现的资源:</strong>
        <ul>
          <li v-for="resource in validationResult.resource_types" :key="resource">{{ resource }}</li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const terraformCode = ref('')
const validationResult = ref<any>(null)

const simpleExample = `# 完整基础设施示例
resource "alicloud_vpc" "main" {
  name       = "main-vpc"
  cidr_block = "10.1.0.0/21"
}

resource "alicloud_vswitch" "main" {
  name              = "main-vswitch"
  vpc_id            = alicloud_vpc.main.id
  cidr_block        = "10.1.1.0/24"
  availability_zone = "cn-beijing-a"
}

resource "alicloud_instance" "web" {
  instance_name = "web-server"
  instance_type = "ecs.n4.small"
  vswitch_id    = alicloud_vswitch.main.id
}`

const minimalExample = `# 最小化示例
resource "alicloud_vpc" "demo" {
  name       = "demo-vpc"
  cidr_block = "10.1.0.0/21"
}

resource "alicloud_instance" "demo" {
  instance_name = "demo-server"
  instance_type = "ecs.n4.small"
}`

const loadExample = (type: string) => {
  if (type === 'simple') {
    terraformCode.value = simpleExample
  } else if (type === 'minimal') {
    terraformCode.value = minimalExample
  }
}

const clearEditor = () => {
  terraformCode.value = ''
  validationResult.value = null
}

const validateCode = () => {
  // 简单的客户端验证
  const warnings = []
  
  if (!terraformCode.value.trim()) {
    warnings.push('代码为空')
  }
  
  if (!terraformCode.value.includes('resource ')) {
    warnings.push('未找到resource块')
  }
  
  const resourceMatches = terraformCode.value.match(/resource\s+"(alicloud_\w+)"/g) || []
  const resourceTypes = resourceMatches.map((r: string) => r.replace('resource "', '').replace('"', ''))
  
  validationResult.value = {
    warnings,
    resource_count: resourceTypes.length,
    resource_types: resourceTypes
  }
}

const submitCode = () => {
  // 创建文件对象并触发上传
  const blob = new Blob([terraformCode.value], { type: 'text/plain' })
  const file = new File([blob], 'terraform.tf', { type: 'text/plain' })
  
  // 触发父组件的文件上传
  const event = new Event('change', { bubbles: true })
  const input = document.createElement('input')
  input.type = 'file'
  input.files = [file]
  input.dispatchEvent(event)
}
</script>

<style scoped>
.code-editor {
  width: 100%;
  font-family: 'Courier New', monospace;
  font-size: 14px;
  border: 1px solid #ccc;
  border-radius: 4px;
  padding: 10px;
  margin: 10px 0;
}

.editor-actions {
  margin: 10px 0;
}

.validation-result {
  margin-top: 15px;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.warnings {
  color: #856404;
  background-color: #fff3cd;
  padding: 10px;
  border-radius: 4px;
  margin: 5px 0;
}

.resources {
  color: #155724;
  background-color: #d4edda;
  padding: 10px;
  border-radius: 4px;
  margin: 5px 0;
}
</style>