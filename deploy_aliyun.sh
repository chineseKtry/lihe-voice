#!/bin/bash

# GPT-SoVITS 阿里云部署脚本
# 适用于Ubuntu 20.04 LTS

set -e

echo "🚀 开始部署 GPT-SoVITS 到阿里云..."

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查是否为root用户
check_root() {
    if [[ $EUID -eq 0 ]]; then
        log_error "请不要使用root用户运行此脚本"
        exit 1
    fi
}

# 更新系统
update_system() {
    log_info "更新系统包..."
    sudo apt update && sudo apt upgrade -y
    sudo apt install -y curl wget git vim htop
}

# 安装Docker
install_docker() {
    log_info "安装Docker..."
    
    if command -v docker &> /dev/null; then
        log_warn "Docker已安装，跳过..."
        return
    fi
    
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
    rm get-docker.sh
    
    log_info "Docker安装完成"
}

# 安装Docker Compose
install_docker_compose() {
    log_info "安装Docker Compose..."
    
    if command -v docker-compose &> /dev/null; then
        log_warn "Docker Compose已安装，跳过..."
        return
    fi
    
    sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
    
    log_info "Docker Compose安装完成"
}

# 安装NVIDIA Container Toolkit
install_nvidia_docker() {
    log_info "安装NVIDIA Container Toolkit..."
    
    # 检查是否有NVIDIA GPU
    if ! command -v nvidia-smi &> /dev/null; then
        log_warn "未检测到NVIDIA GPU，跳过NVIDIA Docker安装"
        return
    fi
    
    distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
    curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
    curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list
    
    sudo apt-get update && sudo apt-get install -y nvidia-docker2
    sudo systemctl restart docker
    
    log_info "NVIDIA Container Toolkit安装完成"
}

# 创建项目目录结构
setup_directories() {
    log_info "创建项目目录结构..."
    
    mkdir -p models/{pretrained_models,asr_models,uvr5_weights}
    mkdir -p logs
    mkdir -p ssl
    
    log_info "目录结构创建完成"
}

# 配置防火墙
configure_firewall() {
    log_info "配置防火墙..."
    
    # 检查是否安装了ufw
    if command -v ufw &> /dev/null; then
        sudo ufw allow 22/tcp
        sudo ufw allow 80/tcp
        sudo ufw allow 443/tcp
        sudo ufw allow 9880/tcp
        sudo ufw --force enable
        log_info "防火墙配置完成"
    else
        log_warn "未安装ufw，请手动配置防火墙开放端口: 22, 80, 443, 9880"
    fi
}

# 下载模型文件（可选）
download_models() {
    log_info "是否下载预训练模型？(y/n)"
    read -r response
    
    if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        log_info "开始下载模型文件..."
        
        # 这里可以添加模型下载逻辑
        # 由于模型文件较大，建议用户手动下载或使用阿里云OSS
        log_warn "请手动下载模型文件到 models/pretrained_models/ 目录"
        log_warn "模型下载地址请参考项目文档"
    fi
}

# 生成SSL证书（自签名，生产环境请使用正式证书）
generate_ssl_cert() {
    log_info "生成SSL证书..."
    
    if [[ ! -f ssl/cert.pem ]]; then
        openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
            -keyout ssl/key.pem \
            -out ssl/cert.pem \
            -subj "/C=CN/ST=State/L=City/O=Organization/CN=localhost"
        log_info "SSL证书生成完成"
    else
        log_warn "SSL证书已存在，跳过生成"
    fi
}

# 启动服务
start_services() {
    log_info "启动GPT-SoVITS服务..."
    
    # 检查docker-compose-aliyun.yaml是否存在
    if [[ ! -f docker-compose-aliyun.yaml ]]; then
        log_error "docker-compose-aliyun.yaml文件不存在"
        exit 1
    fi
    
    # 启动服务
    docker-compose -f docker-compose-aliyun.yaml up -d
    
    log_info "服务启动完成"
    log_info "API地址: http://localhost:9880"
    log_info "HTTPS地址: https://localhost"
}

# 显示部署信息
show_deployment_info() {
    echo ""
    echo "🎉 部署完成！"
    echo ""
    echo "📋 服务信息:"
    echo "  - API端口: 9880"
    echo "  - HTTP端口: 80"
    echo "  - HTTPS端口: 443"
    echo ""
    echo "🔧 管理命令:"
    echo "  - 查看日志: docker-compose -f docker-compose-aliyun.yaml logs -f"
    echo "  - 停止服务: docker-compose -f docker-compose-aliyun.yaml down"
    echo "  - 重启服务: docker-compose -f docker-compose-aliyun.yaml restart"
    echo ""
    echo "📖 API文档:"
    echo "  - TTS接口: POST http://your-server:9880/tts"
    echo "  - 控制接口: GET http://your-server:9880/control"
    echo ""
    echo "⚠️  注意事项:"
    echo "  - 请确保模型文件已正确放置在 models/ 目录下"
    echo "  - 生产环境请使用正式的SSL证书"
    echo "  - 建议配置阿里云负载均衡器和CDN"
}

# 主函数
main() {
    echo "🎵 GPT-SoVITS 阿里云部署脚本"
    echo "================================"
    
    check_root
    update_system
    install_docker
    install_docker_compose
    install_nvidia_docker
    setup_directories
    configure_firewall
    download_models
    generate_ssl_cert
    
    # 获取公网IP
    PUBLIC_IP=$(curl -s ifconfig.me || curl -s ipinfo.io/ip || echo "未获取到公网IP")
    log_info "检测到公网IP: $PUBLIC_IP"
    
    log_info "选择部署模式："
    echo "1) 直接公网访问 (端口9880)"
    echo "2) Nginx代理访问 (端口80/443)"
    read -p "请选择 [1-2]: " deploy_mode
    
    case $deploy_mode in
        1)
            log_info "启动直接公网访问模式..."
            docker-compose -f docker-compose-aliyun.yaml up -d gpt-sovits-public
            echo ""
            echo "🎉 部署完成！"
            echo "🌐 API访问地址: http://$PUBLIC_IP:9880"
            echo "📖 TTS接口: POST http://$PUBLIC_IP:9880/tts"
            echo "🔧 控制接口: GET http://$PUBLIC_IP:9880/control"
            ;;
        2)
            log_info "启动Nginx代理模式..."
            docker-compose -f docker-compose-aliyun.yaml --profile nginx up -d
            echo ""
            echo "🎉 部署完成！"
            echo "🌐 HTTP访问: http://$PUBLIC_IP"
            echo "🔒 HTTPS访问: https://$PUBLIC_IP"
            echo "📖 TTS接口: POST http://$PUBLIC_IP/tts"
            ;;
        *)
            log_info "环境配置完成，可以手动启动服务："
            echo "# 直接访问模式:"
            echo "docker-compose -f docker-compose-aliyun.yaml up -d gpt-sovits-public"
            echo ""
            echo "# Nginx代理模式:"
            echo "docker-compose -f docker-compose-aliyun.yaml --profile nginx up -d"
            ;;
    esac
}

# 运行主函数
main "$@"