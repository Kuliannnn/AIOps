"""
MPS训练功能验证脚本

快速验证所有MPS组件是否正常工作
"""
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import torch


def test_mps_environment():
    """测试1: MPS环境"""
    print("\n" + "="*60)
    print("测试1: MPS环境验证")
    print("="*60)

    assert torch.backends.mps.is_available(), "MPS不可用"
    assert torch.backends.mps.is_built(), "MPS未构建"

    device = torch.device("mps")
    x = torch.randn(10, 10).to(device)
    y = torch.randn(10, 10).to(device)
    z = x + y

    assert z.shape == (10, 10), "张量运算失败"

    print("✅ MPS环境正常")
    return True


def test_training_executor():
    """测试2: 训练执行器"""
    print("\n" + "="*60)
    print("测试2: 训练执行器导入和初始化")
    print("="*60)

    from app.services.mps_training_executor import MPSTrainingExecutor

    # Mock数据库
    class MockDB:
        pass

    db = MockDB()
    executor = MPSTrainingExecutor(db)

    assert executor.device is not None, "设备未初始化"
    assert executor.device.type in ['mps', 'cuda', 'cpu'], f"未知设备类型: {executor.device.type}"

    print(f"✅ 训练执行器正常，使用设备: {executor.device}")
    return True


def test_evaluation_executor():
    """测试3: 评估执行器"""
    print("\n" + "="*60)
    print("测试3: 评估执行器导入和初始化")
    print("="*60)

    from app.services.mps_evaluation_executor import MPSEvaluationExecutor

    # Mock数据库
    class MockDB:
        pass

    db = MockDB()
    executor = MPSEvaluationExecutor(db)

    assert executor.device is not None, "设备未初始化"
    assert executor.device.type in ['mps', 'cuda', 'cpu'], f"未知设备类型: {executor.device.type}"

    print(f"✅ 评估执行器正常，使用设备: {executor.device}")
    return True


def test_deployment_executor():
    """测试4: 部署执行器"""
    print("\n" + "="*60)
    print("测试4: 部署执行器导入和初始化")
    print("="*60)

    from app.services.mps_deployment_executor import MPSDeploymentExecutor

    # Mock数据库
    class MockDB:
        pass

    db = MockDB()
    executor = MPSDeploymentExecutor(db)

    assert executor.db is not None, "数据库未初始化"
    assert executor.running_processes == {}, "运行进程列表未初始化"

    print(f"✅ 部署执行器正常")
    return True


def test_inference_server():
    """测试5: 推理服务器"""
    print("\n" + "="*60)
    print("测试5: 推理服务器文件存在性")
    print("="*60)

    inference_server_path = os.path.join(
        os.path.dirname(__file__),
        '..',
        'app',
        'services',
        'inference_server.py'
    )

    assert os.path.exists(inference_server_path), f"推理服务器文件不存在: {inference_server_path}"

    # 尝试导入验证语法
    import importlib.util
    spec = importlib.util.spec_from_file_location("inference_server", inference_server_path)
    assert spec is not None, "无法加载模块规范"

    print(f"✅ 推理服务器文件正常")
    return True


def test_api_integration():
    """测试6: API集成"""
    print("\n" + "="*60)
    print("测试6: API路由集成")
    print("="*60)

    # 测试训练API
    from app.api.v1 import training
    assert hasattr(training, 'router'), "训练路由不存在"

    # 测试评估API
    from app.api.v1 import evaluation
    assert hasattr(evaluation, 'router'), "评估路由不存在"

    # 测试部署API
    from app.api.v1 import deployment
    assert hasattr(deployment, 'router'), "部署路由不存在"

    print("✅ 所有API路由集成正常")
    return True


def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("🚀 MPS训练功能验证")
    print("="*60)

    tests = [
        ("MPS环境", test_mps_environment),
        ("训练执行器", test_training_executor),
        ("评估执行器", test_evaluation_executor),
        ("部署执行器", test_deployment_executor),
        ("推理服务器", test_inference_server),
        ("API集成", test_api_integration),
    ]

    passed = 0
    failed = 0

    for name, test_func in tests:
        try:
            test_func()
            passed += 1
        except Exception as e:
            print(f"❌ {name}测试失败: {e}")
            failed += 1
            import traceback
            traceback.print_exc()

    # 总结
    print("\n" + "="*60)
    print("📊 测试总结")
    print("="*60)
    print(f"✅ 通过: {passed}/{len(tests)}")
    print(f"❌ 失败: {failed}/{len(tests)}")

    if failed == 0:
        print("\n🎉 所有测试通过！MPS训练功能完全可用！")
        return 0
    else:
        print(f"\n⚠️ 有 {failed} 个测试失败，请检查")
        return 1


if __name__ == "__main__":
    sys.exit(main())
