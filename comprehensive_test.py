#!/usr/bin/env python3
"""
GPT-SoVITS API v2 综合测试
使用正确的参考音频文件路径
"""

import requests
import json
import time
import os
from urllib.parse import urlencode

# API配置
API_BASE_URL = "http://127.0.0.1:9880"

# 使用正确的参考音频文件
REF_AUDIO_FILE = "output/slicer_opt/867 颈动脉斑块.MP3_0000000000_0000146560.wav"

def check_api_status():
    """检查API状态"""
    try:
        response = requests.get(f"{API_BASE_URL}/docs", timeout=5)
        return response.status_code == 200
    except:
        return False

def test_basic_tts():
    """测试基本TTS功能"""
    print("🧪 测试基本TTS功能...")
    
    # 检查参考音频文件
    if not os.path.exists(REF_AUDIO_FILE):
        print(f"❌ 参考音频文件不存在: {REF_AUDIO_FILE}")
        return False
    
    print(f"✅ 参考音频文件存在: {REF_AUDIO_FILE}")
    print(f"   文件大小: {os.path.getsize(REF_AUDIO_FILE)} bytes")
    
    # 测试数据
    data = {
        "text": "先帝创业未半而中道崩殂，今天下三分，益州疲弊，此诚危急存亡之秋也。",
        "text_lang": "zh",
        "ref_audio_path": REF_AUDIO_FILE,
        "prompt_lang": "zh",
        "prompt_text": "我是「罗浮」云骑将军景元。不必拘谨，「将军」只是一时的身份，你称呼我景元便可",
        "text_split_method": "cut5",
        "batch_size": 1,
        "media_type": "wav",
        "streaming_mode": False
    }
    
    try:
        print("发送POST请求...")
        response = requests.post(
            f"{API_BASE_URL}/tts",
            json=data,
            timeout=60
        )
        
        print(f"响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            # 保存音频文件
            output_file = "test_output_1_867 颈动脉斑块.wav"
            with open(output_file, "wb") as f:
                f.write(response.content)
            
            print(f"✅ TTS成功！")
            print(f"   输出文件: {output_file}")
            print(f"   文件大小: {len(response.content)} bytes")
            return True
        else:
            print(f"❌ TTS失败: {response.status_code}")
            try:
                error_info = response.json()
                print(f"   错误信息: {json.dumps(error_info, indent=2, ensure_ascii=False)}")
            except:
                print(f"   响应内容: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 请求异常: {e}")
        return False

def test_get_request():
    """测试GET请求"""
    print("\n🧪 测试GET请求...")
    
    params = {
        "text": "血糖大于5.6就是高血糖？",
        "text_lang": "zh",
        "ref_audio_path": "output/slicer_opt/869 血糖大于5.6就是高血糖？.MP3_0000000000_0000209280.wav",
        "prompt_lang": "zh",
        "prompt_text": "血糖大于5.6就是高血糖？",
        "text_split_method": "cut5",
        "batch_size": 1,
        "media_type": "wav",
        "streaming_mode": False
    }
    
    try:
        response = requests.get(f"{API_BASE_URL}/tts", params=params, timeout=60)
        
        if response.status_code == 200:
            output_file = "test_output_2_869 血糖大于5.6就是高血糖？.wav"
            with open(output_file, "wb") as f:
                f.write(response.content)
            
            print(f"✅ GET请求成功！")
            print(f"   输出文件: {output_file}")
            print(f"   文件大小: {len(response.content)} bytes")
            return True
        else:
            print(f"❌ GET请求失败: {response.status_code}")
            try:
                error_info = response.json()
                print(f"   错误信息: {json.dumps(error_info, indent=2, ensure_ascii=False)}")
            except:
                print(f"   响应内容: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ GET请求异常: {e}")
        return False

def test_streaming_mode():
    """测试流式模式"""
    print("\n🧪 测试流式模式...")
    
    data = {
        "text": "为什么刚跟我说没事，转头病历就写上了很高危",
        "text_lang": "zh",
        "ref_audio_path": "output/slicer_opt/870 为什么刚跟我说没事，转头病历就写上了\"很高危\".MP3_0000000000_0000194880.wav",
        "prompt_lang": "zh",
        "prompt_text": "为什么刚跟我说没事，转头病历就写上了很高危",
        "streaming_mode": True,
        "media_type": "wav"
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/tts",
            json=data,
            stream=True,
            timeout=60
        )
        
        if response.status_code == 200:
            output_file = "test_output_3_870 为什么刚跟我说没事，转头病历就写上了\"很高危\".wav"
            total_size = 0
            
            with open(output_file, "wb") as f:
                for chunk in response.iter_content(chunk_size=1024):
                    if chunk:
                        f.write(chunk)
                        total_size += len(chunk)
            
            print(f"✅ 流式请求成功！")
            print(f"   输出文件: {output_file}")
            print(f"   总大小: {total_size} bytes")
            return True
        else:
            print(f"❌ 流式请求失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 流式请求异常: {e}")
        return False

def test_parameter_variations():
    """测试参数变化"""
    print("\n🧪 测试参数变化...")
    
    test_cases = [
        {
            "name": "默认参数",
            "params": {
                "text": "血压130/80，算高血压吗？",
                "text_lang": "zh",
                "ref_audio_path": "output/slicer_opt/871 血压13080，算高血压吗？.MP3_0000000000_0000203520.wav",
                "prompt_lang": "zh",
                "prompt_text": "血压130/80，算高血压吗？",
                "media_type": "wav"
            },
            "output": "param_test_1_默认参数.wav"
        },
        {
            "name": "高创造性",
            "params": {
                "text": "吃药和生活方式的选择很重要。",
                "text_lang": "zh",
                "ref_audio_path": "output/slicer_opt/872 吃药和生活方式的选择.MP3_0000000000_0000146880.wav",
                "prompt_lang": "zh",
                "prompt_text": "吃药和生活方式的选择。",
                "temperature": 1.5,
                "top_p": 0.8,
                "media_type": "wav"
            },
            "output": "param_test_2_高创造性.wav"
        },
        {
            "name": "低创造性",
            "params": {
                "text": "他汀伤肝，那肝不好的人能吃吗？",
                "text_lang": "zh",
                "ref_audio_path": "output/slicer_opt/873 他汀伤肝，那肝不好的人能吃吗？.MP3_0000000000_0000307840.wav",
                "prompt_lang": "zh",
                "prompt_text": "他汀伤肝，那肝不好的人能吃吗？",
                "temperature": 0.5,
                "top_p": 0.9,
                "media_type": "wav"
            },
            "output": "param_test_3_低创造性.wav"
        },
        {
            "name": "快速语速",
            "params": {
                "text": "有了颈动脉斑块，会在几年内心梗脑梗？",
                "text_lang": "zh",
                "ref_audio_path": "output/slicer_opt/874 有了颈动脉斑块，会在几年内心梗脑梗？.MP3_0000000000_0000222080.wav",
                "prompt_lang": "zh",
                "prompt_text": "有了颈动脉斑块，会在几年内心梗脑梗？",
                "speed_factor": 1.5,
                "media_type": "wav"
            },
            "output": "param_test_4_快速语速.wav"
        },
        {
            "name": "慢速语速",
            "params": {
                "text": "慢性食物过敏，真的可怕吗？",
                "text_lang": "zh",
                "ref_audio_path": "output/slicer_opt/875 慢性食物过敏，真的可怕吗？.MP3_0000000000_0000029120.wav",
                "prompt_lang": "zh",
                "prompt_text": "慢性食物过敏，真的可怕吗？",
                "speed_factor": 0.7,
                "media_type": "wav"
            },
            "output": "param_test_5_慢速语速.wav"
        }
    ]
    
    results = []
    for i, test_case in enumerate(test_cases, 1):
        print(f"  测试 {i}/{len(test_cases)}: {test_case['name']}")
        
        try:
            response = requests.post(
                f"{API_BASE_URL}/tts",
                json=test_case["params"],
                timeout=60
            )
            
            if response.status_code == 200:
                with open(test_case["output"], "wb") as f:
                    f.write(response.content)
                print(f"    ✅ 成功 - {test_case['output']} ({len(response.content)} bytes)")
                results.append(True)
            else:
                print(f"    ❌ 失败 - {response.status_code}")
                results.append(False)
                
        except Exception as e:
            print(f"    ❌ 异常 - {e}")
            results.append(False)
    
    success_count = sum(results)
    print(f"\n参数测试结果: {success_count}/{len(test_cases)} 成功")
    return success_count == len(test_cases)

def main():
    """主函数"""
    print("🚀 GPT-SoVITS API v2 综合测试")
    print("=" * 50)
    
    # 检查API状态
    if not check_api_status():
        print("❌ API服务未运行，请先启动服务:")
        print("runtime\\python api_v2.py -a 127.0.0.1 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml")
        return
    
    print("✅ API服务正在运行")
    
    # 运行测试
    tests = [
        ("基本TTS功能", test_basic_tts),
        ("GET请求", test_get_request),
        ("流式模式", test_streaming_mode),
        ("参数变化", test_parameter_variations)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        result = test_func()
        results.append((test_name, result))
    
    # 显示结果
    print(f"\n{'='*50}")
    print("📊 测试结果汇总:")
    print("=" * 50)
    
    passed = 0
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name:12} : {status}")
        if result:
            passed += 1
    
    print("=" * 50)
    print(f"总体结果: {passed}/{len(results)} 测试通过")
    
    if passed == len(results):
        print("🎉 所有测试通过！API工作正常")
    else:
        print("⚠️  部分测试失败，请检查API配置")

if __name__ == "__main__":
    main()