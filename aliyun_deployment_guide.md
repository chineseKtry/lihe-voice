# GPT-SoVITS 阿里云公网部署指南

## 方案一：ECS + 公网IP直接访问（推荐）

### 1. 创建ECS实例
- **实例规格**: 选择GPU实例（如ecs.gn6i-c4g1.xlarge）
- **镜像**: Ubuntu 20.04 LTS
- **存储**: 至少100GB SSD
- **网络**: 
  - 分配公网IP（弹性公网IP）
  - 配置安全组开放端口：22, 80, 443, 9880
  - 带宽建议5Mbps以上

### 2. 安装Docker和NVIDIA Container Toolkit

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# 安装NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update && sudo apt-get install -y nvidia-docker2
sudo systemctl restart docker
```

### 3. 部署GPT-SoVITS

```bash
# 克隆项目
git clone https://github.com/RVC-Boss/GPT-SoVITS.git
cd GPT-SoVITS

# 使用Docker Compose启动
docker-compose up -d GPT-SoVITS-CU126
```

### 4. 配置阿里云负载均衡器（可选）
- 创建应用型负载均衡器
- 配置监听器监听80/443端口
- 转发到ECS实例的9880端口

## 方案二：容器服务ACK部署

### 1. 创建ACK集群
- 选择GPU节点池
- 配置自动伸缩

### 2. 部署配置文件

```yaml
# gpt-sovits-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: gpt-sovits
spec:
  replicas: 1
  selector:
    matchLabels:
      app: gpt-sovits
  template:
    metadata:
      labels:
        app: gpt-sovits
    spec:
      containers:
      - name: gpt-sovits
        image: xxxxrt666/gpt-sovits:latest-cu126
        ports:
        - containerPort: 9880
        resources:
          limits:
            nvidia.com/gpu: 1
          requests:
            nvidia.com/gpu: 1
        env:
        - name: is_half
          value: "true"
---
apiVersion: v1
kind: Service
metadata:
  name: gpt-sovits-service
spec:
  selector:
    app: gpt-sovits
  ports:
  - port: 80
    targetPort: 9880
  type: LoadBalancer
```

### 3. 部署到ACK

```bash
kubectl apply -f gpt-sovits-deployment.yaml
```

## 方案三：函数计算FC部署（轻量级）

### 1. 创建函数计算服务
- 运行时：Custom Container
- 镜像：xxxxrt666/gpt-sovits:latest-cu126-lite

### 2. 配置函数

```python
# index.py
import subprocess
import os

def handler(event, context):
    # 启动API服务
    cmd = ["python", "api_v2.py", "-a", "0.0.0.0", "-p", "9000"]
    subprocess.Popen(cmd)
    
    return {
        'statusCode': 200,
        'body': 'GPT-SoVITS API started'
    }
```

## 启动API服务

### 启动api_v2.py（推荐）

```bash
# 在容器内或ECS上执行
python api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml
```

### 启动api.py

```bash
# 需要指定默认参考音频
python api.py -dr "reference.wav" -dt "参考文本" -dl "zh" -a 0.0.0.0 -p 9880
```

## 性能优化建议

1. **使用SSD存储**：提高模型加载速度
2. **配置GPU实例**：加速推理过程
3. **启用半精度**：设置环境变量 `is_half=true`
4. **负载均衡**：使用阿里云SLB分发请求
5. **CDN加速**：对音频文件使用CDN加速

## 监控和日志

1. **云监控**：监控ECS资源使用情况
2. **日志服务SLS**：收集应用日志
3. **健康检查**：配置负载均衡器健康检查

## 安全配置

1. **安全组**：只开放必要端口
2. **SSL证书**：配置HTTPS访问
3. **访问控制**：使用RAM控制访问权限

## 成本优化

1. **按量付费**：根据使用情况选择计费方式
2. **预留实例**：长期使用可购买预留实例
3. **自动伸缩**：根据负载自动调整实例数量