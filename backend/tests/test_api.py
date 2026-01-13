#!/usr/bin/env python
"""API测试脚本"""
import sys
import time
import subprocess
import requests
import json

# 启动服务
print("🚀 启动后端服务...")
proc = subprocess.Popen(
    ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"],
    cwd="/Users/raochiyue/Documents/codes/internship/医保平台/backend",
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE
)

# 等待服务启动
time.sleep(5)

try:
    # 测试根路径
    print("\n📡 测试 GET /")
    resp = requests.get("http://localhost:8000/")
    print(f"状态码: {resp.status_code}")
    print(f"响应: {json.dumps(resp.json(), ensure_ascii=False, indent=2)}")

    # 测试健康检查
    print("\n📡 测试 GET /health")
    resp = requests.get("http://localhost:8000/health")
    print(f"状态码: {resp.status_code}")
    print(f"响应: {json.dumps(resp.json(), ensure_ascii=False, indent=2)}")

    # 测试模型列表
    print("\n📡 测试 GET /api/v1/models")
    resp = requests.get("http://localhost:8000/api/v1/models")
    print(f"状态码: {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()
        print(f"✅ 成功获取模型列表: {json.dumps(data, ensure_ascii=False, indent=2)[:200]}...")
    else:
        print(f"❌ 失败: {resp.text}")

    print("\n✅ 后端API测试完成！")

except Exception as e:
    print(f"\n❌ 测试失败: {e}")
finally:
    # 停止服务
    print("\n🛑 停止服务...")
    proc.terminate()
    proc.wait(timeout=5)
    print("✅ 服务已停止")
