"""
检查并创建测试模型
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

# 登录获取token
login_response = requests.post(
    f"{BASE_URL}/auth/login",
    data={
        "username": "admin",
        "password": "admin123"
    }
)

if login_response.status_code != 200:
    print("❌ 登录失败")
    exit(1)

token = login_response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# 检查模型列表
models_response = requests.get(f"{BASE_URL}/models", headers=headers)

print(f"\n模型列表状态码: {models_response.status_code}")
print(f"响应: {models_response.text[:500]}")

if models_response.status_code == 200:
    models = models_response.json()
    print(f"\n找到 {len(models)} 个模型")

    if len(models) == 0:
        print("\n❌ 没有模型，需要创建一个测试模型")

        # 创建一个测试模型
        model_data = {
            "model_name": "test-model",
            "model_version": "1.0",
            "framework": "pytorch",
            "task_type": "文本生成",
            "parameter_count": "7B",
            "model_path": "/tmp/test-model",
            "description": "测试模型"
        }

        create_response = requests.post(
            f"{BASE_URL}/models",
            json=model_data,
            headers=headers
        )

        print(f"\n创建模型状态码: {create_response.status_code}")
        if create_response.status_code == 201:
            print(f"✅ 模型创建成功: {create_response.json()}")
        else:
            print(f"❌ 模型创建失败: {create_response.text}")
    else:
        print(f"\n✅ 第一个模型ID: {models[0]['id']}")
