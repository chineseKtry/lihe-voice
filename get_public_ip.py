import requests

def get_public_ip():
    """
    获取本机的公网 IP 地址
    :return: 公网 IP 地址（字符串），如果获取失败则返回 None
    """
    # 支持的 IP 查询 API 列表（备用服务）
    ip_services = [
        'https://api.ipify.org?format=json',
        'https://httpbin.org/ip',
        'https://ipapi.co/json/',
    ]

    for service_url in ip_services:
        try:
            print(f"尝试从 {service_url} 获取公网 IP...")
            response = requests.get(service_url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                # 根据不同 API 的响应格式提取 IP
                if 'ipify.org' in service_url:
                    return data.get('ip')
                elif 'httpbin.org' in service_url:
                    return data.get('origin')
                elif 'ipapi.co' in service_url:
                    return data.get('ip')
            else:
                print(f"从 {service_url} 获取 IP 失败，状态码: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"请求 {service_url} 异常: {e}")

    print("所有 IP 查询服务均失败")
    return None

if __name__ == "__main__":
    public_ip = get_public_ip()
    if public_ip:
        print(f"本机公网 IP 地址: {public_ip}")
    else:
        print("无法获取公网 IP 地址")