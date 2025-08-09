# GPT-SoVITS WebUI 外网访问配置指南

## 当前状态分析

根据代码分析，GPT-SoVITS的WebUI已经配置为支持外网访问：

### 1. 主WebUI (webui.py)
- **端口**: 9874 (webui_port_main)
- **绑定地址**: `server_name="0.0.0.0"` ✅ 已配置外网访问
- **共享设置**: 通过 `is_share` 环境变量控制

### 2. TTS推理WebUI (inference_webui.py)  
- **端口**: 9872 (webui_port_infer_tts)
- **绑定地址**: `server_name="0.0.0.0"` ✅ 已配置外网访问
- **共享设置**: 通过 `is_share` 环境变量控制

## 配置外网访问的方法

### 方法1: 设置环境变量 (推荐)

在启动前设置环境变量：

```bash
# Windows (PowerShell)
$env:is_share = "True"
python webui.py

# Windows (CMD)
set is_share=True
python webui.py

# Linux/Mac
export is_share=True
python webui.py
```

### 方法2: 修改config.py文件

编辑 `config.py` 文件，找到这一行：
```python
is_share_str = os.environ.get("is_share", "False")
```

将默认值改为 "True"：
```python
is_share_str = os.environ.get("is_share", "True")  # 改为True
```

### 方法3: 启动时临时设置

```python
# 在启动脚本中添加
import os
os.environ["is_share"] = "True"
```

## 访问地址

配置完成后，可以通过以下地址访问：

### 内网访问
- 主WebUI: `http://localhost:9874`
- TTS推理: `http://localhost:9872`

### 外网访问
- 主WebUI: `http://你的公网IP:9874`
- TTS推理: `http://你的公网IP:9872`

## 网络配置要求

### 1. 防火墙设置
确保以下端口在防火墙中开放：
- **9874** (主WebUI)
- **9872** (TTS推理WebUI)
- **9873** (UVR5人声分离)
- **9871** (音频标注)

#### Windows防火墙配置
```powershell
# 开放端口
netsh advfirewall firewall add rule name="GPT-SoVITS-Main" dir=in action=allow protocol=TCP localport=9874
netsh advfirewall firewall add rule name="GPT-SoVITS-TTS" dir=in action=allow protocol=TCP localport=9872
```

#### Linux防火墙配置 (ufw)
```bash
sudo ufw allow 9874
sudo ufw allow 9872
```

### 2. 路由器端口转发
如果在内网环境，需要在路由器中配置端口转发：
- 内网IP: 你的电脑IP
- 内网端口: 9874, 9872
- 外网端口: 9874, 9872

## 安全注意事项

⚠️ **重要安全提醒**：

1. **访问控制**: WebUI没有内置认证，任何人都可以访问
2. **网络安全**: 建议使用VPN或反向代理
3. **资源保护**: 限制并发连接数，防止滥用
4. **数据安全**: 不要在公网环境处理敏感音频

## 推荐的安全配置

### 使用Nginx反向代理
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    # 基础认证
    auth_basic "GPT-SoVITS Access";
    auth_basic_user_file /etc/nginx/.htpasswd;
    
    location / {
        proxy_pass http://127.0.0.1:9874;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /tts {
        proxy_pass http://127.0.0.1:9872;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 测试外网访问

### 1. 启动服务
```bash
# 设置共享模式
export is_share=True  # Linux/Mac
# 或
$env:is_share = "True"  # Windows PowerShell

# 启动主WebUI
python webui.py

# 启动TTS推理WebUI (在另一个终端)
python GPT_SoVITS/inference_webui.py
```

### 2. 验证访问
```bash
# 检查端口是否开放
netstat -an | grep :9874
netstat -an | grep :9872

# 测试外网访问
curl http://你的公网IP:9874
curl http://你的公网IP:9872
```

## 故障排除

### 常见问题

1. **无法访问**: 检查防火墙和端口转发
2. **连接超时**: 确认公网IP和端口正确
3. **访问被拒绝**: 检查is_share设置
4. **性能问题**: 考虑带宽和并发限制

### 调试命令
```bash
# 查看监听端口
netstat -tlnp | grep python

# 查看进程
ps aux | grep python

# 查看日志
tail -f logs/*.log
```

## 总结

GPT-SoVITS的WebUI已经内置了外网访问支持，只需要：

1. ✅ **设置环境变量**: `is_share=True`
2. ✅ **开放防火墙端口**: 9874, 9872
3. ✅ **配置路由器**: 端口转发 (如需要)
4. ⚠️ **注意安全**: 建议使用认证和代理

配置完成后，就可以通过 `http://你的IP:端口` 访问WebUI了！