"""
测试单个部署API端点
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

# 登录
login_response = requests.post(
    f"{BASE_URL}/auth/login",
    data={"username": "admin", "password": "admin123"}
)
token = login_response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# 获取模型
models_response = requests.get(f"{BASE_URL}/models", headers=headers)
model_id = models_response.json()["items"][0]["id"]

# 创建部署
deployment_response = requests.post(
    f"{BASE_URL}/deployment",
    json={
        "deployment_name": "测试部署",
        "model_id": model_id,
        "deployment_strategy": "rolling",
        "replica_count": 2,
        "cpu_limit": "2",
        "memory_limit": "4Gi"
    },
    headers=headers
)

print(f"\n创建部署: {deployment_response.status_code}")
if deployment_response.status_code == 201:
    deployment = deployment_response.json()
    deployment_id = deployment["id"]
    print(f"部署ID: {deployment_id}")

    # 启动部署
    import time
    start_response = requests.post(
        f"{BASE_URL}/deployment/{deployment_id}/start",
        headers=headers
    )
    print(f"\n启动部署: {start_response.status_code}")
    print(f"响应: {json.dumps(start_response.json(), indent=2, ensure_ascii=False)}")

    time.sleep(3)

    # 检查状态
    get_response = requests.get(
        f"{BASE_URL}/deployment/{deployment_id}"
    )
    print(f"\n获取部署详情: {get_response.status_code}")
    if get_response.status_code == 200:
        data = get_response.json()
        print(f"部署状态: {data.get('deploy_status')}")
        print(f"端点URL: {data.get('endpoint_url')}")

    # 测试状态端点
    status_response = requests.get(
        f"{BASE_URL}/deployment/{deployment_id}/status",
        headers=headers
    )
    print(f"\n状态端点: {status_response.status_code}")
    print(f"响应: {json.dumps(status_response.text, indent=2, ensure_ascii=False)}")
