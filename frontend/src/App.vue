<template>
  <div id="app">
    <header class="app-header">
      <h1>Terraform Canvas Generator</h1>
      <p>将Terraform配置转换为Grafana Canvas监控大屏</p>
    </header>

    <main class="app-main">
      <div class="container">
        <!-- 配置检查 -->
        <div class="config-check" v-if="healthStatus">
          <div class="status-item">
            <span>Grafana连接:</span>
            <span :class="['status', healthStatus.grafana_connected ? 'success' : 'error']">
              {{ healthStatus.grafana_connected ? '正常' : '异常' }}
            </span>
          </div>
          <div class="status-item">
            <span>Prometheus数据源:</span>
            <span :class="['status', healthStatus.prometheus_datasource ? 'success' : 'warning']">
              {{ healthStatus.prometheus_datasource ? '已配置' : '未找到' }}
            </span>
          </div>
        </div>

        <!-- Terraform上传区域 -->
        <div class="upload-section">
          <h2>1. 上传Terraform配置</h2>
          <div class="upload-area" @drop="handleDrop" @dragover="handleDragOver">
            <input 
              type="file" 
              ref="fileInput"
              @change="handleFileSelect" 
              accept=".tf,.json"
              style="display: none"
            />
            
            <div v-if="!selectedFile" class="upload-placeholder">
              <p>拖拽Terraform文件到这里，或点击选择文件</p>
              <p class="hint">支持 .tf 文件或 terraform plan -json 输出</p>
              <button @click="triggerFileInput" class="btn-primary">选择文件</button>
            </div>
            
            <div v-else class="file-info">
              <p>已选择文件: {{ selectedFile.name }}</p>
              <button @click="parseTerraform" class="btn-primary" :disabled="parsing">
                {{ parsing ? '解析中...' : '解析配置' }}
              </button>
            </div>
          </div>
        </div>

        <!-- 资源预览 -->
        <div class="resources-section" v-if="terraformData">
          <h2>2. 资源预览 ({{ terraformData.metadata.resource_count }}个资源)</h2>
          <div class="resources-grid">
            <div 
              v-for="resource in terraformData.resources" 
              :key="resource.id"
              class="resource-card"
              :class="resource.category"
            >
              <h3>{{ resource.display_name }}</h3>
              <p>{{ resource.name }}</p>
              <span class="resource-type">{{ resource.type }}</span>
            </div>
          </div>
        </div>

        <!-- 生成选项 -->
        <div class="generate-section" v-if="terraformData">
          <h2>3. 生成监控大屏</h2>
          <div class="generate-options">
            <input 
              v-model="dashboardTitle" 
              placeholder="输入监控大屏标题"
              class="title-input"
            />
            <button 
              @click="generateCanvas" 
              class="btn-primary"
              :disabled="generating"
            >
              {{ generating ? '生成中...' : '生成Canvas配置' }}
            </button>
            <button 
              @click="deployToGrafana" 
              class="btn-success"
              :disabled="!canvasConfig || deploying"
            >
              {{ deploying ? '部署中...' : '一键部署到Grafana' }}
            </button>
          </div>
        </div>

        <!-- 结果展示 -->
        <div class="result-section" v-if="deployResult">
          <h2>部署成功!</h2>
          <div class="success-message">
            <p>监控大屏已成功部署到Grafana</p>
            <a :href="deployResult.url" target="_blank" class="dashboard-link">
              点击查看监控大屏
            </a>
          </div>
        </div>

        <!-- 错误提示 -->
        <div class="error-section" v-if="errorMessage">
          <div class="error-message">
            <h3>错误</h3>
            <p>{{ errorMessage }}</p>
            <button @click="clearError" class="btn-secondary">关闭</button>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'

export default {
  name: 'App',
  setup() {
    // 响应式数据
    const selectedFile = ref(null)
    const terraformData = ref(null)
    const canvasConfig = ref(null)
    const deployResult = ref(null)
    const healthStatus = ref(null)
    const errorMessage = ref('')

    const parsing = ref(false)
    const generating = ref(false)
    const deploying = ref(false)

    const dashboardTitle = ref('基础设施监控')
    const fileInput = ref(null)

    // API基础URL
    const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:18000'

    // 生命周期
    onMounted(async () => {
      await checkHealth()
    })

    // 方法
    const checkHealth = async () => {
      try {
        console.log('Checking health at:', `${API_BASE}/health`)
        const response = await fetch(`${API_BASE}/health`)
        if (!response.ok) {
          throw new Error(`Health check failed: ${response.statusText}`)
        }
        healthStatus.value = await response.json()
      } catch (error) {
        console.error('健康检查失败:', error)
        errorMessage.value = `无法连接到后端服务: ${error}`
      }
    }

    const triggerFileInput = () => {
      fileInput.value?.click()
    }

    const handleFileSelect = (event) => {
      const target = event.target
      if (target.files && target.files[0]) {
        selectedFile.value = target.files[0]
      }
    }

    const handleDragOver = (event) => {
      event.preventDefault()
    }

    const handleDrop = (event) => {
      event.preventDefault()
      if (event.dataTransfer?.files) {
        selectedFile.value = event.dataTransfer.files[0]
      }
    }

    const parseTerraform = async () => {
      if (!selectedFile.value) return

      parsing.value = true
      errorMessage.value = ''

      try {
        const formData = new FormData()
        formData.append('file', selectedFile.value)

        console.log('Sending request to:', `${API_BASE}/api/parse-terraform`)
        
        const response = await fetch(`${API_BASE}/api/parse-terraform`, {
          method: 'POST',
          body: formData
        })

        if (!response.ok) {
          const errorText = await response.text()
          throw new Error(`解析失败: ${response.status} - ${errorText}`)
        }

        terraformData.value = await response.json()
        canvasConfig.value = null
        deployResult.value = null

      } catch (error) {
        console.error('Parse error:', error)
        errorMessage.value = error.message
      } finally {
        parsing.value = false
      }
    }

    const generateCanvas = async () => {
      if (!terraformData.value) return

      generating.value = true
      errorMessage.value = ''

      try {
        const payload = {
          terraform_data: terraformData.value,
          title: dashboardTitle.value || '基础设施监控'
        }

        console.log('Generating canvas with payload:', payload)
        
        const response = await fetch(`${API_BASE}/api/generate-canvas`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(payload)
        })

        if (!response.ok) {
          throw new Error(`生成Canvas失败: ${response.statusText}`)
        }

        canvasConfig.value = await response.json()
        console.log('Canvas generated successfully')

      } catch (error) {
        errorMessage.value = error.message
      } finally {
        generating.value = false
      }
    }

    const deployToGrafana = async () => {
      if (!canvasConfig.value) return

      deploying.value = true
      errorMessage.value = ''

      try {
        console.log('Deploying to Grafana...')
        
        const response = await fetch(`${API_BASE}/api/deploy-to-grafana`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(canvasConfig.value)
        })

        if (!response.ok) {
          throw new Error(`部署失败: ${response.statusText}`)
        }

        const result = await response.json()
        deployResult.value = result
        console.log('Deployment successful:', result)

      } catch (error) {
        errorMessage.value = error.message
      } finally {
        deploying.value = false
      }
    }

    const clearError = () => {
      errorMessage.value = ''
    }

    return {
      selectedFile,
      terraformData,
      canvasConfig,
      deployResult,
      healthStatus,
      errorMessage,
      parsing,
      generating,
      deploying,
      dashboardTitle,
      fileInput,
      triggerFileInput,
      handleFileSelect,
      handleDragOver,
      handleDrop,
      parseTerraform,
      generateCanvas,
      deployToGrafana,
      clearError
    }
  }
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  line-height: 1.6;
  color: #333;
  background-color: #f8f9fa;
}

.app-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 2rem 0;
  text-align: center;
}

.app-header h1 {
  margin-bottom: 0.5rem;
  font-size: 2.5rem;
}

.app-header p {
  opacity: 0.9;
  font-size: 1.1rem;
}

.app-main {
  padding: 2rem 0;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 1rem;
}

.config-check {
  display: flex;
  gap: 2rem;
  margin-bottom: 2rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #dee2e6;
}

.status-item {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}

.status {
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.875rem;
  font-weight: bold;
}

.status.success {
  background: #d4edda;
  color: #155724;
}

.status.error {
  background: #f8d7da;
  color: #721c24;
}

.status.warning {
  background: #fff3cd;
  color: #856404;
}

.upload-section, .resources-section, .generate-section, .result-section {
  margin-bottom: 2rem;
  padding: 1.5rem;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.upload-area {
  border: 2px dashed #dee2e6;
  border-radius: 8px;
  padding: 3rem;
  text-align: center;
  cursor: pointer;
  transition: border-color 0.3s;
}

.upload-area:hover {
  border-color: #667eea;
}

.upload-placeholder .hint {
  color: #6c757d;
  font-size: 0.875rem;
  margin-top: 0.5rem;
}

.file-info {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
}

.resources-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 1rem;
  margin-top: 1rem;
}

.resource-card {
  padding: 1rem;
  border-radius: 6px;
  border-left: 4px solid #6c757d;
  background: white;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.resource-card.compute {
  border-left-color: #FF6B6B;
}

.resource-card.network {
  border-left-color: #4ECDC4;
}

.resource-card.database {
  border-left-color: #45B7D1;
}

.resource-card.storage {
  border-left-color: #96CEB4;
}

.resource-type {
  background: #e9ecef;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  color: #495057;
}

.generate-options {
  display: flex;
  gap: 1rem;
  align-items: center;
  flex-wrap: wrap;
}

.title-input {
  padding: 0.5rem;
  border: 1px solid #ced4da;
  border-radius: 4px;
  flex: 1;
  min-width: 200px;
}

.btn-primary, .btn-success, .btn-secondary {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
  transition: background-color 0.3s;
}

.btn-primary {
  background: #007bff;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background: #0056b3;
}

.btn-success {
  background: #28a745;
  color: white;
}

.btn-success:hover:not(:disabled) {
  background: #1e7e34;
}

.btn-secondary {
  background: #6c757d;
  color: white;
}

.btn-secondary:hover {
  background: #545b62;
}

button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.success-message {
  text-align: center;
  padding: 2rem;
  background: #d4edda;
  border: 1px solid #c3e6cb;
  border-radius: 6px;
  color: #155724;
}

.dashboard-link {
  display: inline-block;
  margin-top: 1rem;
  padding: 0.5rem 1rem;
  background: #28a745;
  color: white;
  text-decoration: none;
  border-radius: 4px;
}

.error-message {
  padding: 1rem;
  background: #f8d7da;
  border: 1px solid #f5c6cb;
  border-radius: 6px;
  color: #721c24;
}
</style>