#!/usr/bin/env python3
"""
GPT-SoVITS API v2 诊断脚本
检查API配置和依赖项
"""

import requests
import json
import os
import sys

API_BASE_URL = "http://127.0.0.1:9880"

def check_api_endpoints():
    """检查API端点"""
    print("🔍 检查API端点...")
    
    endpoints = [
        "/docs",
        "/openapi.json"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{API_BASE_URL}{endpoint}", timeout=5)
            print(f"  {endpoint}: {response.status_code}")
        except Exception as e:
            print(f"  {endpoint}: 错误 - {e}")

def check_files():
    """检查必要文件"""
    print("\n📁 检查必要文件...")
    
    files_to_check = [
        "api_v2.py",
        "GPT_SoVITS/configs/tts_infer.yaml",
        "output_test_get.wav",
        "runtime/python.exe"
    ]
    
    for file_path in files_to_check:
        if os.path.exists(file_path):
            size = os.path.getsize(file_path)
            print(f"  ✅ {file_path} ({size} bytes)")
        else:
            print(f"  ❌ {file_path} - 文件不存在")

def test_minimal_request():
    """测试最小化请求"""
    print("\n🧪 测试最小化请求...")
    
    # 最简单的请求
    data = {
        "text": "你好",
        "text_lang": "zh",
        "ref_audio_path": "output_test_get.wav",
        "prompt_lang": "zh"
    }
    
    try:
        print("发送最小化POST请求...")
        response = requests.post(
            f"{API_BASE_URL}/tts",
            json=data,
            timeout=30
        )
        
        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        
        if response.status_code == 200:
            print(f"✅ 成功 - 响应大小: {len(response.content)} bytes")
            
            # 保存音频
            with open("minimal_test.wav", "wb") as f:
                f.write(response.content)
            print("音频已保存到: minimal_test.wav")
            
        else:
            print(f"❌ 失败")
            try:
                error_info = response.json()
                print(f"错误详情: {json.dumps(error_info, indent=2, ensure_ascii=False)}")
            except:
                print(f"响应文本: {response.text}")
                
    except Exception as e:
        print(f"❌ 请求异常: {e}")

def test_get_request():
    """测试GET请求"""
    print("\n🧪 测试简单GET请求...")
    
    params = {
        "text": "测试",
        "text_lang": "zh", 
        "ref_audio_path": "output_test_get.wav",
        "prompt_lang": "zh",
        "streaming_mode": "false"
    }
    
    try:
        response = requests.get(f"{API_BASE_URL}/tts", params=params, timeout=30)
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            print(f"✅ GET请求成功 - 响应大小: {len(response.content)} bytes")
            with open("get_test.wav", "wb") as f:
                f.write(response.content)
            print("音频已保存到: get_test.wav")
        else:
            print(f"❌ GET请求失败")
            try:
                error_info = response.json()
                print(f"错误详情: {json.dumps(error_info, indent=2, ensure_ascii=False)}")
            except:
                print(f"响应文本: {response.text}")
                
    except Exception as e:
        print(f"❌ GET请求异常: {e}")

def check_audio_file():
    """检查音频文件"""
    print("\n🎵 检查参考音频文件...")
    
    audio_file = "output_test_get.wav"
    if os.path.exists(audio_file):
        size = os.path.getsize(audio_file)
        print(f"  文件存在: {audio_file}")
        print(f"  文件大小: {size} bytes")
        
        # 尝试读取音频文件头部信息
        try:
            with open(audio_file, "rb") as f:
                header = f.read(44)  # WAV文件头部通常是44字节
                if header.startswith(b'RIFF') and b'WAVE' in header:
                    print("  ✅ 有效的WAV文件格式")
                else:
                    print("  ⚠️  可能不是有效的WAV文件")
        except Exception as e:
            print(f"  ❌ 读取文件错误: {e}")
    else:
        print(f"  ❌ 音频文件不存在: {audio_file}")

def main():
    """主函数"""
    print("🔧 GPT-SoVITS API v2 诊断工具")
    print("=" * 50)
    
    # 检查API端点
    check_api_endpoints()
    
    # 检查文件
    check_files()
    
    # 检查音频文件
    check_audio_file()
    
    # 测试请求
    test_minimal_request()
    test_get_request()
    
    print("\n" + "=" * 50)
    print("诊断完成")

if __name__ == "__main__":
    main()