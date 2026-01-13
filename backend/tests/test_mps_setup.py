"""
MPS设备验证测试

测试Apple Silicon GPU (MPS)是否可用
"""
import pytest
import torch


def test_mps_available():
    """测试MPS是否可用"""
    assert torch.backends.mps.is_available(), "MPS不可用，请检查PyTorch版本"
    print("✅ MPS可用")


def test_mps_built():
    """测试MPS是否已构建"""
    assert torch.backends.mps.is_built(), "MPS未构建"
    print("✅ MPS已构建")


def test_mps_device_creation():
    """测试MPS设备创建"""
    device = torch.device("mps")
    assert device.type == "mps", "设备类型错误"
    print(f"✅ MPS设备创建成功: {device}")


def test_simple_tensor_operation():
    """测试简单张量运算"""
    device = torch.device("mps")

    # 创建张量
    x = torch.randn(10, 10).to(device)
    y = torch.randn(10, 10).to(device)

    # 执行运算
    z = x + y
    w = torch.matmul(x, y)

    # 验证结果
    assert z.shape == (10, 10), "加法结果shape错误"
    assert w.shape == (10, 10), "乘法结果shape错误"
    assert z.device.type == "mps", "结果不在MPS设备上"

    print("✅ MPS张量运算正常")


def test_model_on_mps():
    """测试模型在MPS上运行"""
    device = torch.device("mps")

    # 创建简单模型
    model = torch.nn.Linear(10, 5)
    model.to(device)

    # 创建输入
    x = torch.randn(4, 10).to(device)

    # 前向传播
    output = model(x)

    # 验证结果
    assert output.shape == (4, 5), "输出shape错误"
    assert output.device.type == "mps", "输出不在MPS设备上"

    print("✅ MPS模型推理正常")


def test_backward_pass():
    """测试反向传播"""
    device = torch.device("mps")

    # 创建模型
    model = torch.nn.Linear(10, 5)
    model.to(device)

    # 创建输入和目标
    x = torch.randn(4, 10).to(device)
    y = torch.randn(4, 5).to(device)

    # 前向传播
    output = model(x)

    # 计算损失
    loss = torch.nn.functional.mse_loss(output, y)

    # 反向传播
    loss.backward()

    # 验证梯度存在
    assert model.weight.grad is not None, "梯度不存在"
    assert model.weight.grad.device.type == "mps", "梯度不在MPS设备上"

    print("✅ MPS反向传播正常")


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("开始MPS设备测试")
    print("=" * 50 + "\n")

    test_mps_available()
    test_mps_built()
    test_mps_device_creation()
    test_simple_tensor_operation()
    test_model_on_mps()
    test_backward_pass()

    print("\n" + "=" * 50)
    print("🎉 所有MPS测试通过！")
    print("=" * 50 + "\n")
