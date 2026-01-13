# M3 本地训练快速开始

**目标**: 30分钟内在 M3 MacBook Pro 上完成第一次真实训练

---

## 🚀 5步快速开始

### 步骤1: 安装依赖 (5分钟)

```bash
cd backend
source venv/bin/activate
pip install --upgrade torch torchvision transformers datasets accelerate
```

**验证MPS可用**:
```bash
python3 -c "import torch; print(f'MPS可用: {torch.backends.mps.is_available()}')"
# 应该输出: MPS可用: True
```

---

### 步骤2: 测试MPS设备 (2分钟)

```bash
python tests/test_mps_setup.py
```

**预期输出**:
```
✅ MPS可用
✅ MPS已构建
✅ MPS设备创建成功: mps
✅ MPS张量运算正常

🎉 所有MPS测试通过！
```

---

### 步骤3: 创建小规模训练任务 (1分钟)

通过前端界面或API：

```json
{
  "task_name": "M3测试训练",
  "model_id": 1,
  "dataset_id": 1,
  "hyperparameters": {
    "epochs": 1,
    "batch_size": 4,
    "max_steps": 50,
    "learning_rate": 5e-5
  }
}
```

---

### 步骤4: 启动训练 (15分钟)

点击"开始训练"按钮，或调用API：

```bash
curl -X POST http://localhost:8000/api/v1/training/1/start \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**观察训练日志**:
```
🚀 使用设备: mps
🎯 开始训练任务: M3测试训练
📊 加载数据集 ID=1
🤖 加载模型 ID=1
🏋️ 开始训练...
Step 10: Loss=2.1234, Progress=20%
Step 20: Loss=1.8765, Progress=40%
Step 30: Loss=1.6543, Progress=60%
Step 40: Loss=1.4321, Progress=80%
Step 50: Loss=1.2109, Progress=100%
✅ 训练完成！模型保存在: ./models/training_1
```

---

### 步骤5: 验证结果 (2分钟)

查看训练结果：
- 训练状态: ✅ 已完成
- 最终Loss: ~1.2
- 模型路径: `./models/training_1`
- Loss曲线: 完整记录

---

## 📊 性能预期

| 指标 | 数值 |
|------|------|
| **训练速度** | ~20 samples/sec (M3 GPU) |
| **一个epoch时间** | ~10分钟 (1000 samples) |
| **内存占用** | ~4GB |
| **功耗** | ~15W |

---

## 🎯 下一步

完成第一次训练后：

1. **调整超参数** - 尝试不同的学习率、batch size
2. **增加训练步数** - 从50步增加到1000步
3. **使用自己的数据** - 加载你数据库中的96,999条医保数据
4. **评估模型** - 运行评估任务查看准确率
5. **部署模型** - 启动推理服务进行实际预测

---

## ❓ 遇到问题?

### MPS不可用
```bash
# 更新PyTorch
pip install --upgrade torch
```

### 内存溢出
```json
{
  "hyperparameters": {
    "batch_size": 2  // 减小batch size
  }
}
```

### 训练太慢
```json
{
  "hyperparameters": {
    "max_steps": 20  // 减少训练步数
  }
}
```

---

## 📚 完整文档

查看详细实施指南：
- [M3本地训练路线图](M3_MLS_TRAINING_ROADMAP.md) - 完整的5天实施计划
- [执行引擎升级指南](EXECUTION_ENGINE_UPGRADE_GUIDE.md) - 技术细节

---

**快速开始时间**: 30分钟
**难度**: ⭐⭐ (适合初学者)
**硬件要求**: M3 MacBook Pro (任何型号)
