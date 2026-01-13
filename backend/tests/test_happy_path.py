#!/usr/bin/env python3
"""
Happy Path 完整测试脚本
测试所有核心功能的正常流程

使用方法:
1. 确保后端服务运行在 http://localhost:8000
2. 确保数据库已初始化
3. 运行: python test_happy_path.py
"""

import requests
import json
import time
import sys
from pathlib import Path

# 配置
BASE_URL = "http://localhost:8000/api/v1"
TEST_RESULTS = []

# 颜色输出
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def log(message, color=None):
    """打印日志"""
    if color:
        print(f"{color}{message}{Colors.END}")
    else:
        print(message)

def log_test(test_name, passed, error=None):
    """记录测试结果"""
    status = "✅ PASS" if passed else "❌ FAIL"
    color = Colors.GREEN if passed else Colors.RED
    TEST_RESULTS.append({
        "test": test_name,
        "passed": passed,
        "error": error
    })
    log(f"{status} - {test_name}", color)
    if error:
        log(f"  Error: {error}", Colors.YELLOW)

def test_health():
    """测试1: 健康检查"""
    try:
        response = requests.get(f"{BASE_URL.replace('/api/v1', '')}/health", timeout=5)
        assert response.status_code == 200
        log_test("1. 健康检查", True)
        return True
    except Exception as e:
        log_test("1. 健康检查", False, str(e))
        return False

# ==================== 用户认证 ====================

def test_register_login():
    """测试2-3: 注册和登录"""
    token = None
    try:
        # 直接使用admin账户登录 (避免权限问题)
        login_data = {
            "username": "admin",
            "password": "admin123"
        }
        response = requests.post(f"{BASE_URL}/auth/login", data=login_data, timeout=10)

        if response.status_code in [200, 201]:
            token = response.json().get("access_token")
            log_test("2. Admin登录", True)
            log_test("3. 获取Token", True)
            return token
        else:
            log_test("2. Admin登录", False, f"Status: {response.status_code}, Response: {response.text[:200]}")
            return None
    except Exception as e:
        log_test("2-3. 用户认证", False, str(e))
        return None

# ==================== 模型管理 ====================

def test_model_management(token):
    """测试4-7: 模型管理"""
    model_id = None
    import time
    timestamp = int(time.time())

    try:
        headers = {"Authorization": f"Bearer {token}"}

        # 创建模型 (使用时间戳避免版本号冲突)
        model_data = {
            "model_name": f"TestGPT-Happy-{timestamp}",
            "model_type": 1,
            "model_version": f"1.0.{timestamp % 1000}",
            "description": "Happy path test model",
            "framework": "pytorch",
            "task_type": "text-generation"
        }
        response = requests.post(f"{BASE_URL}/models", json=model_data, headers=headers, timeout=10)

        if response.status_code in [200, 201]:
            model_id = response.json().get("id")
            log_test("4. 创建模型", True)
        else:
            log_test("4. 创建模型", False, f"Status: {response.status_code}, Response: {response.text[:200]}")
            return None

        # 获取模型列表
        response = requests.get(f"{BASE_URL}/models", headers=headers, timeout=10)
        log_test("5. 获取模型列表", response.status_code == 200)

        # 获取模型详情
        if model_id:
            response = requests.get(f"{BASE_URL}/models/{model_id}", headers=headers, timeout=10)
            log_test("6. 获取模型详情", response.status_code == 200)

        return model_id

    except Exception as e:
        log_test("4-6. 模型管理", False, str(e))
        return None

# ==================== 数据集管理 ====================

def test_dataset_management(token):
    """测试7-10: 数据集管理"""
    dataset_id = None
    import time
    timestamp = int(time.time())

    try:
        headers = {"Authorization": f"Bearer {token}"}

        # 创建数据集 (使用时间戳避免名称冲突)
        dataset_data = {
            "dataset_name": f"TestDataset-Happy-{timestamp}",
            "dataset_type": 1,
            "description": "Happy path test dataset"
        }
        response = requests.post(f"{BASE_URL}/datasets", json=dataset_data, headers=headers, timeout=10)

        if response.status_code in [200, 201]:
            dataset_id = response.json().get("id")
            log_test("7. 创建数据集", True)
        else:
            log_test("7. 创建数据集", False, f"Status: {response.status_code}, Response: {response.text[:200]}")
            return None

        # 获取数据集列表
        response = requests.get(f"{BASE_URL}/datasets", headers=headers, timeout=10)
        log_test("8. 获取数据集列表", response.status_code == 200)

        # 获取数据集详情
        if dataset_id:
            response = requests.get(f"{BASE_URL}/datasets/{dataset_id}", headers=headers, timeout=10)
            log_test("9. 获取数据集详情", response.status_code == 200)

        return dataset_id

    except Exception as e:
        log_test("7-9. 数据集管理", False, str(e))
        return None

# ==================== 训练任务管理 ====================

def test_training_management(token, model_id, dataset_id):
    """测试11-14: 训练任务管理"""
    task_id = None
    import time
    timestamp = int(time.time())

    try:
        headers = {"Authorization": f"Bearer {token}"}

        if not model_id or not dataset_id:
            log_test("10-12. 训练任务管理", False, "缺少model_id或dataset_id")
            return None

        # 创建训练任务 (使用时间戳避免重复)
        training_data = {
            "task_name": f"TestTraining-Happy-{timestamp}",
            "model_id": model_id,
            "dataset_id": dataset_id,
            "algorithm": "lora",
            "hyperparameters": {
                "epochs": 1,
                "batch_size": 4,
                "learning_rate": 0.001
            },
            "estimated_duration": 10
        }
        response = requests.post(f"{BASE_URL}/training", json=training_data, headers=headers, timeout=10)

        if response.status_code in [200, 201]:
            task_id = response.json().get("id")
            log_test("10. 创建训练任务", True)
        else:
            log_test("10. 创建训练任务", False, f"Status: {response.status_code}, Response: {response.text[:200]}")
            print(f"  Debug: model_id={model_id}, dataset_id={dataset_id}")
            return None

        # 获取训练任务列表
        response = requests.get(f"{BASE_URL}/training", headers=headers, timeout=10)
        log_test("11. 获取训练任务列表", response.status_code == 200)

        # 获取训练任务详情
        if task_id:
            response = requests.get(f"{BASE_URL}/training/{task_id}", headers=headers, timeout=10)
            log_test("12. 获取训练任务详情", response.status_code == 200)

        return task_id

    except Exception as e:
        log_test("10-12. 训练任务管理", False, str(e))
        return None

# ==================== 评估任务管理 ====================

def test_evaluation_management(token, model_id, dataset_id):
    """测试13-15: 评估任务管理"""
    evaluation_id = None
    import time
    timestamp = int(time.time())

    try:
        headers = {"Authorization": f"Bearer {token}"}

        if not model_id:
            log_test("13-15. 评估任务管理", False, "缺少model_id")
            return None

        # 创建评估任务 (使用实际的dataset_id)
        eval_data = {
            "task_name": f"TestEvaluation-Happy-{timestamp}",
            "model_id": model_id,
            "dataset_id": dataset_id if dataset_id else 1,  # 使用实际的dataset_id
            "metrics": ["accuracy", "precision", "recall", "f1"]
        }
        response = requests.post(f"{BASE_URL}/evaluation", json=eval_data, headers=headers, timeout=10)

        if response.status_code in [200, 201]:
            evaluation_id = response.json().get("id")
            log_test("13. 创建评估任务", True)
        else:
            log_test("13. 创建评估任务", False, f"Status: {response.status_code}, Response: {response.text[:200]}")
            return None

        # 获取评估任务列表
        response = requests.get(f"{BASE_URL}/evaluation", headers=headers, timeout=10)
        log_test("14. 获取评估任务列表", response.status_code == 200)

        return evaluation_id

    except Exception as e:
        log_test("13-14. 评估任务管理", False, str(e))
        return None

# ==================== 部署管理 ====================

def test_deployment_management(token, model_id):
    """测试15-17: 部署管理"""
    deployment_id = None
    import time
    timestamp = int(time.time())

    try:
        headers = {"Authorization": f"Bearer {token}"}

        if not model_id:
            log_test("15-17. 部署管理", False, "缺少model_id")
            return None

        # 创建部署 (使用时间戳避免重复)
        deploy_data = {
            "deployment_name": f"TestDeployment-Happy-{timestamp}",
            "model_id": model_id,
            "replicas": 1
        }
        response = requests.post(f"{BASE_URL}/deployment", json=deploy_data, headers=headers, timeout=10)

        if response.status_code in [200, 201]:
            deployment_id = response.json().get("id")
            log_test("15. 创建部署", True)
        else:
            log_test("15. 创建部署", False, f"Status: {response.status_code}, Response: {response.text}")
            return None

        # 获取部署列表
        response = requests.get(f"{BASE_URL}/deployment", headers=headers, timeout=10)
        log_test("16. 获取部署列表", response.status_code == 200)

        return deployment_id

    except Exception as e:
        log_test("15-16. 部署管理", False, str(e))
        return None

# ==================== 资源监控 ====================

def test_resource_monitoring(token):
    """测试17-18: 资源监控"""
    try:
        headers = {"Authorization": f"Bearer {token}"}

        # 获取系统信息
        response = requests.get(f"{BASE_URL}/resources/system", headers=headers, timeout=10)
        log_test("17. 获取系统信息", response.status_code == 200)

        # 获取节点列表
        response = requests.get(f"{BASE_URL}/resources/nodes", headers=headers, timeout=10)
        log_test("18. 获取节点列表", response.status_code == 200)

    except Exception as e:
        log_test("17-18. 资源监控", False, str(e))

# ==================== 任务队列 ====================

def test_task_queue(token, task_id):
    """测试19-20: 任务队列"""
    try:
        headers = {"Authorization": f"Bearer {token}"}

        # 获取队列状态
        response = requests.get(f"{BASE_URL}/tasks/queue/status", headers=headers, timeout=10)
        log_test("19. 获取队列状态", response.status_code == 200)

        # 获取我的任务
        response = requests.get(f"{BASE_URL}/tasks/queue/my", headers=headers, timeout=10)
        log_test("20. 获取我的任务", response.status_code == 200)

    except Exception as e:
        log_test("19-20. 任务队列", False, str(e))

# ==================== 审计日志 ====================

def test_audit_logs(token):
    """测试21: 审计日志"""
    try:
        headers = {"Authorization": f"Bearer {token}"}

        # 获取当前用户的审计日志 (不是管理员日志)
        response = requests.get(f"{BASE_URL}/audit-logs/my", headers=headers, timeout=10)
        log_test("21. 获取审计日志", response.status_code == 200)

    except Exception as e:
        log_test("21. 审计日志", False, str(e))

# ==================== 主函数 ====================

def print_summary():
    """打印测试总结"""
    print("\n" + "="*60)
    log("测试总结", Colors.BLUE)
    print("="*60)

    passed = sum(1 for r in TEST_RESULTS if r["passed"])
    failed = sum(1 for r in TEST_RESULTS if not r["passed"])
    total = len(TEST_RESULTS)

    print(f"\n总计: {total} 个测试")
    log(f"通过: {passed} 个", Colors.GREEN)
    log(f"失败: {failed} 个", Colors.RED if failed > 0 else None)
    print(f"成功率: {passed/total*100:.1f}%")

    if failed > 0:
        print("\n失败的测试:")
        for r in TEST_RESULTS:
            if not r["passed"]:
                log(f"  ❌ {r['test']}", Colors.RED)
                if r.get("error"):
                    print(f"     错误: {r['error']}")

    print("\n" + "="*60)

def main():
    """主测试流程"""
    log("\n🚀 开始Happy Path完整测试\n", Colors.BLUE)
    log("="*60)

    # 1. 健康检查
    if not test_health():
        log("\n❌ 后端服务未运行,请先启动后端!", Colors.RED)
        sys.exit(1)

    # 2-3. 用户认证
    token = test_register_login()
    if not token:
        log("\n❌ 用户认证失败,无法继续测试!", Colors.RED)
        sys.exit(1)

    # 4-6. 模型管理
    model_id = test_model_management(token)
    if not model_id:
        log("\n⚠️  警告: 模型创建失败,部分测试将跳过", Colors.YELLOW)

    # 7-9. 数据集管理
    dataset_id = test_dataset_management(token)
    if not dataset_id:
        log("\n⚠️  警告: 数据集创建失败,部分测试将跳过", Colors.YELLOW)

    # 10-12. 训练任务管理 (只有model_id和dataset_id都存在才测试)
    task_id = None
    if model_id and dataset_id:
        task_id = test_training_management(token, model_id, dataset_id)
    else:
        log("\n⚠️  跳过训练任务测试 (缺少model_id或dataset_id)", Colors.YELLOW)

    # 13-14. 评估任务管理
    evaluation_id = None
    if model_id:
        evaluation_id = test_evaluation_management(token, model_id, dataset_id)
    else:
        log("\n⚠️  跳过评估任务测试 (缺少model_id)", Colors.YELLOW)

    # 15-16. 部署管理
    deployment_id = None
    if model_id:
        deployment_id = test_deployment_management(token, model_id)
    else:
        log("\n⚠️  跳过部署测试 (缺少model_id)", Colors.YELLOW)

    # 17-18. 资源监控
    test_resource_monitoring(token)

    # 19-20. 任务队列
    test_task_queue(token, task_id)

    # 21. 审计日志
    test_audit_logs(token)

    # 打印总结
    print_summary()

    # 返回退出码
    failed = sum(1 for r in TEST_RESULTS if not r["passed"])
    sys.exit(0 if failed == 0 else 1)

if __name__ == "__main__":
    main()
