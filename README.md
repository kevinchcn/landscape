# Terraform to Grafana Canvas Generator

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![Vue](https://img.shields.io/badge/Vue-3.0-green.svg)](https://vuejs.org)
[![Grafana](https://img.shields.io/badge/Grafana-Canvas-orange.svg)](https://grafana.com)

Automatically generate beautiful Grafana Canvas monitoring dashboards from your Terraform configurations. Supports Alibaba Cloud (Apsara) resources with customizable Prometheus metrics.

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Grafana instance with Prometheus datasource
- Terraform configurations for Alibaba Cloud

### 1. Clone & Configure
```bash
git clone https://github.com/yourusername/terraform-canvas-generator.git
cd terraform-canvas-generator

# Set your Grafana API key
echo "GRAFANA_API_KEY=your_grafana_api_key" > .env
```

### 2. Update Configuration
Edit .env file with your infrastructure details:
```bash
GRAFANA_URL=http://your-grafana-host:3000
GRAFANA_API_KEY=your_grafana_api_key
PROMETHEUS_URL=http://your-prometheus-host:9090
```

### 3. Deploy
```bash
docker-compose up -d
```

Access the application at: http://localhost:3001

## 🎯 How It Works

### Architecture
```mermaid
graph LR
    A[Terraform Files] --> B[Parser]
    B --> C[Canvas Generator]
    C --> D[Grafana API]
    D --> E[Live Dashboard]
    F[Prometheus] --> E
```

### Demo
<img width="800" height="600" alt="image" src="https://github.com/user-attachments/assets/b206cfbc-a5b6-433e-8e24-ee2cdcb71bc9" />
<img width="800" height="600" alt="image" src="https://github.com/user-attachments/assets/6807a6a1-4fea-495d-8793-145dbd60a5f4" />

