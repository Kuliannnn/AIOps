"""
部署管理API测试脚本
测试所有部署管理功能，确保全绿灯通过
"""
import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000/api/v1"

# 测试数据存储
test_data = {
    "model_id": None,
    "deployment_id": None,
    "access_token": None
}


def log_test(test_name, result, details=""):
    """记录测试结果"""
    status = "✅ PASS" if result else "❌ FAIL"
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {status} - {test_name}")
    if details and not result:
        print(f"    详情: {details}")
    return result


def print_separator():
    """打印分隔线"""
    print("\n" + "="*60 + "\n")


def test_health_check():
    """测试1: 健康检查"""
    print_separator()
    print("🔍 测试1: API健康检查")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        return log_test(
            "API健康检查",
            response.status_code == 200,
            f"状态码: {response.status_code}"
        )
    except Exception as e:
        return log_test("API健康检查", False, str(e))


def test_login():
    """测试2: 用户登录"""
    print_separator()
    print("🔍 测试2: 用户登录")
    try:
        # OAuth2PasswordRequestForm需要form data格式
        response = requests.post(
            f"{BASE_URL}/auth/login",
            data={
                "username": "admin",
                "password": "admin123"
            },
            timeout=5
        )

        if response.status_code == 200:
            data = response.json()
            if "access_token" in data:
                test_data["token"] = data["access_token"]
                return log_test("用户登录", True, f"获取到token: {data['access_token'][:20]}...")
            else:
                return log_test("用户登录", False, "响应中无access_token")
        else:
            return log_test(
                "用户登录",
                False,
                f"状态码: {response.status_code}, 响应: {response.text}"
            )
    except Exception as e:
        return log_test("用户登录", False, str(e))


def get_headers():
    """获取认证头"""
    return {"Authorization": f"Bearer {test_data.get('token', '')}"}


def test_list_models():
    """测试3: 获取模型列表"""
    print_separator()
    print("🔍 测试3: 获取模型列表")
    try:
        response = requests.get(
            f"{BASE_URL}/models",
            headers=get_headers(),
            timeout=5
        )

        if response.status_code == 200:
            data = response.json()
            models = data.get("items", [])
            if models and len(models) > 0:
                test_data["model_id"] = models[0]["id"]
                return log_test(
                    "获取模型列表",
                    True,
                    f"找到 {len(models)} 个模型，使用第一个模型ID: {models[0]['id']}"
                )
            else:
                return log_test("获取模型列表", False, "模型列表为空")
        else:
            return log_test(
                "获取模型列表",
                False,
                f"状态码: {response.status_code}"
            )
    except Exception as e:
        return log_test("获取模型列表", False, str(e))


def test_create_deployment():
    """测试4: 创建部署任务"""
    print_separator()
    print("🔍 测试4: 创建部署任务")
    try:
        if not test_data.get("model_id"):
            return log_test("创建部署任务", False, "无可用模型ID")

        deployment_data = {
            "deployment_name": f"测试部署_{int(time.time())}",
            "model_id": test_data["model_id"],
            "deployment_strategy": "rolling",
            "replica_count": 2,
            "cpu_limit": "2",
            "memory_limit": "4Gi",
            "gpu_limit": "1",
            "environment": "production"
        }

        response = requests.post(
            f"{BASE_URL}/deployment",
            json=deployment_data,
            headers=get_headers(),
            timeout=5
        )

        if response.status_code == 201:
            data = response.json()
            test_data["deployment_id"] = data.get("id")
            return log_test(
                "创建部署任务",
                True,
                f"部署ID: {data.get('id')}, 名称: {data.get('deployment_name')}"
            )
        else:
            return log_test(
                "创建部署任务",
                False,
                f"状态码: {response.status_code}, 响应: {response.text}"
            )
    except Exception as e:
        return log_test("创建部署任务", False, str(e))


def test_start_deployment():
    """测试5: 启动部署"""
    print_separator()
    print("🔍 测试5: 启动部署")
    try:
        if not test_data.get("deployment_id"):
            return log_test("启动部署", False, "无部署ID")

        # 等待一下让后台任务完成
        time.sleep(2)

        response = requests.post(
            f"{BASE_URL}/deployment/{test_data['deployment_id']}/start",
            headers=get_headers(),
            timeout=10
        )

        if response.status_code == 200:
            data = response.json()
            # 等待部署完成
            print(f"    等待部署完成...")
            time.sleep(3)

            # 检查部署状态
            status_response = requests.get(
                f"{BASE_URL}/deployment/{test_data['deployment_id']}",
                headers=get_headers(),
                timeout=5
            )

            if status_response.status_code == 200:
                status_data = status_response.json()
                deploy_status = status_data.get("deploy_status")
                return log_test(
                    "启动部署",
                    deploy_status in ["deploying", "running"],
                    f"当前状态: {deploy_status}"
                )
            else:
                return log_test("启动部署", False, "无法获取部署状态")
        else:
            return log_test(
                "启动部署",
                False,
                f"状态码: {response.status_code}, 响应: {response.text}"
            )
    except Exception as e:
        return log_test("启动部署", False, str(e))


def test_get_deployment_status():
    """测试6: 获取部署状态"""
    print_separator()
    print("🔍 测试6: 获取部署状态")
    try:
        if not test_data.get("deployment_id"):
            return log_test("获取部署状态", False, "无部署ID")

        response = requests.get(
            f"{BASE_URL}/deployment/{test_data['deployment_id']}/status",
            headers=get_headers(),
            timeout=5
        )

        if response.status_code == 200:
            data = response.json()
            has_required_fields = all(
                k in data for k in ["id", "deploy_status", "endpoint_url"]
            )
            return log_test(
                "获取部署状态",
                has_required_fields,
                f"状态: {data.get('deploy_status')}, 端点: {data.get('endpoint_url', 'N/A')}"
            )
        else:
            return log_test(
                "获取部署状态",
                False,
                f"状态码: {response.status_code}"
            )
    except Exception as e:
        return log_test("获取部署状态", False, str(e))


def test_scale_deployment():
    """测试7: 扩缩容"""
    print_separator()
    print("🔍 测试7: 扩缩容（副本数调整）")
    try:
        if not test_data.get("deployment_id"):
            return log_test("扩缩容", False, "无部署ID")

        response = requests.post(
            f"{BASE_URL}/deployment/{test_data['deployment_id']}/scale",
            params={"replica_count": 3},
            headers=get_headers(),
            timeout=5
        )

        if response.status_code == 200:
            data = response.json()
            success = data.get("success")
            return log_test(
                "扩缩容",
                success,
                f"消息: {data.get('message')}"
            )
        else:
            return log_test(
                "扩缩容",
                False,
                f"状态码: {response.status_code}, 响应: {response.text}"
            )
    except Exception as e:
        return log_test("扩缩容", False, str(e))


def test_restart_deployment():
    """测试8: 重启部署"""
    print_separator()
    print("🔍 测试8: 重启部署")
    try:
        if not test_data.get("deployment_id"):
            return log_test("重启部署", False, "无部署ID")

        response = requests.post(
            f"{BASE_URL}/deployment/{test_data['deployment_id']}/restart",
            headers=get_headers(),
            timeout=10
        )

        if response.status_code == 200:
            data = response.json()
            success = data.get("success")
            # 等待重启完成
            time.sleep(2)
            return log_test(
                "重启部署",
                success,
                f"消息: {data.get('message')}"
            )
        else:
            return log_test(
                "重启部署",
                False,
                f"状态码: {response.status_code}, 响应: {response.text}"
            )
    except Exception as e:
        return log_test("重启部署", False, str(e))


def test_generate_access_token():
    """测试9: 生成访问凭证"""
    print_separator()
    print("🔍 测试9: 生成访问凭证")
    try:
        if not test_data.get("deployment_id"):
            return log_test("生成访问凭证", False, "无部署ID")

        response = requests.post(
            f"{BASE_URL}/deployment/{test_data['deployment_id']}/generate-token",
            headers=get_headers(),
            timeout=5
        )

        if response.status_code == 200:
            data = response.json()
            success = data.get("success")
            if success and "api_key" in data:
                test_data["access_token"] = data.get("api_key")
                return log_test(
                    "生成访问凭证",
                    True,
                    f"API Key: {data.get('api_key')}"
                )
            else:
                return log_test("生成访问凭证", False, "响应格式错误")
        else:
            return log_test(
                "生成访问凭证",
                False,
                f"状态码: {response.status_code}, 响应: {response.text}"
            )
    except Exception as e:
        return log_test("生成访问凭证", False, str(e))


def test_get_deployment_logs():
    """测试10: 获取部署日志"""
    print_separator()
    print("🔍 测试10: 获取部署日志")
    try:
        if not test_data.get("deployment_id"):
            return log_test("获取部署日志", False, "无部署ID")

        response = requests.get(
            f"{BASE_URL}/deployment/{test_data['deployment_id']}/logs",
            params={"lines": 50},
            headers=get_headers(),
            timeout=5
        )

        if response.status_code == 200:
            data = response.json()
            success = data.get("success")
            logs = data.get("logs", "")
            return log_test(
                "获取部署日志",
                success,
                f"日志行数: {len(logs.split(chr(10)))}"
            )
        else:
            return log_test(
                "获取部署日志",
                False,
                f"状态码: {response.status_code}"
            )
    except Exception as e:
        return log_test("获取部署日志", False, str(e))


def test_stop_deployment():
    """测试11: 停止部署"""
    print_separator()
    print("🔍 测试11: 停止部署")
    try:
        if not test_data.get("deployment_id"):
            return log_test("停止部署", False, "无部署ID")

        response = requests.post(
            f"{BASE_URL}/deployment/{test_data['deployment_id']}/stop",
            headers=get_headers(),
            timeout=5
        )

        if response.status_code == 200:
            data = response.json()
            return log_test(
                "停止部署",
                True,
                f"部署状态: {data.get('deploy_status')}"
            )
        else:
            return log_test(
                "停止部署",
                False,
                f"状态码: {response.status_code}, 响应: {response.text}"
            )
    except Exception as e:
        return log_test("停止部署", False, str(e))


def test_list_deployments():
    """测试12: 获取部署列表"""
    print_separator()
    print("🔍 测试12: 获取部署列表")
    try:
        response = requests.get(
            f"{BASE_URL}/deployment",
            headers=get_headers(),
            timeout=5
        )

        if response.status_code == 200:
            return log_test(
                "获取部署列表",
                True,
                f"成功获取部署列表"
            )
        else:
            return log_test(
                "获取部署列表",
                False,
                f"状态码: {response.status_code}"
            )
    except Exception as e:
        return log_test("获取部署列表", False, str(e))


def test_edge_cases():
    """测试13: 边界情况测试"""
    print_separator()
    print("🔍 测试13: 边界情况测试")

    results = []

    # 测试13.1: 扩缩容 - 副本数超出范围
    try:
        if test_data.get("deployment_id"):
            response = requests.post(
                f"{BASE_URL}/deployment/{test_data['deployment_id']}/scale",
                params={"replica_count": 15},  # 超过最大值10
                headers=get_headers(),
                timeout=5
            )
            # 应该返回400错误
            results.append(log_test(
                "边界测试：副本数超出范围",
                response.status_code == 400,
                f"预期400，实际{response.status_code}"
            ))
    except Exception as e:
        results.append(log_test("边界测试：副本数超出范围", False, str(e)))

    # 测试13.2: 扩缩容 - 副本数为负数
    try:
        if test_data.get("deployment_id"):
            response = requests.post(
                f"{BASE_URL}/deployment/{test_data['deployment_id']}/scale",
                params={"replica_count": -1},
                headers=get_headers(),
                timeout=5
            )
            # 应该返回400错误
            results.append(log_test(
                "边界测试：副本数为负数",
                response.status_code == 400,
                f"预期400，实际{response.status_code}"
            ))
    except Exception as e:
        results.append(log_test("边界测试：副本数为负数", False, str(e)))

    # 测试13.3: 访问不存在的部署
    try:
        response = requests.get(
            f"{BASE_URL}/deployment/99999/status",
            headers=get_headers(),
            timeout=5
        )
        # 应该返回404错误
        results.append(log_test(
            "边界测试：访问不存在的部署",
            response.status_code == 404,
            f"预期404，实际{response.status_code}"
        ))
    except Exception as e:
        results.append(log_test("边界测试：访问不存在的部署", False, str(e)))

    return all(results)


def main():
    """主测试函数"""
    print("\n" + "🚀"*30)
    print("部署管理API完整测试")
    print("🚀"*30)

    tests = [
        ("API健康检查", test_health_check),
        ("用户登录", test_login),
        ("获取模型列表", test_list_models),
        ("创建部署任务", test_create_deployment),
        ("启动部署", test_start_deployment),
        ("获取部署状态", test_get_deployment_status),
        ("扩缩容", test_scale_deployment),
        ("重启部署", test_restart_deployment),
        ("生成访问凭证", test_generate_access_token),
        ("获取部署日志", test_get_deployment_logs),
        ("停止部署", test_stop_deployment),
        ("获取部署列表", test_list_deployments),
        ("边界情况测试", test_edge_cases),
    ]

    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ 测试异常: {test_name}")
            print(f"    异常信息: {str(e)}")
            results.append((test_name, False))

    # 打印测试总结
    print_separator()
    print("📊 测试结果总结")
    print_separator()

    passed = sum(1 for _, result in results if result)
    total = len(results)
    pass_rate = (passed / total * 100) if total > 0 else 0

    print(f"\n总测试数: {total}")
    print(f"通过数: {passed}")
    print(f"失败数: {total - passed}")
    print(f"通过率: {pass_rate:.1f}%")

    print("\n详细结果:")
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {test_name}")

    print_separator()

    if pass_rate == 100:
        print("🎉🎉🎉 所有测试通过！全绿灯！🎉🎉🎉\n")
    elif pass_rate >= 80:
        print(f"✅ 测试大部分通过 ({pass_rate:.1f}%)，仍有少数问题需要修复\n")
    else:
        print(f"❌ 测试失败率较高 ({pass_rate:.1f}%)，需要重点检查\n")

    return pass_rate == 100


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
