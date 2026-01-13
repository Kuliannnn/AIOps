# M3 训练模式快速切换指南

**版本**: v1.0
**更新时间**: 2026-01-05

---

## 🚀 快速启动命令

### 启动脚本方式（推荐）

```bash
cd 医保平台
```

| 命令 | 说明 | 训练模式 |
|------|------|----------|
| `./start-mps.sh` | 启用MPS真实训练 | ✅ GPU加速 |
| `./start-interactive.sh` | 交互式选择 | 🎯 可选 |
| `./scripts/start-all.sh` | 正常模式（模拟） | ⚡ 模拟训练 |

---

## 📝 手动启动方式

### MPS真实训练

```bash
cd backend

# 1. 安装依赖（首次）
pip install -r requirements-m3.txt

# 2. 启用MPS
export USE_MPS_TRAINING=true

# 3. 启动服务
python -m uvicorn app.main:app --reload
```

### 模拟训练（快速）

```bash
cd backend

# 方式1: 默认启动
python -m uvicorn app.main:app --reload

# 方式2: 显式禁用
export USE_MPS_TRAINING=false
python -m uvicorn app.main:app --reload
```

---

## ⚙️ 永久配置方式

### 使用 .env 文件

编辑 `backend/.env`:

```env
# 启用MPS真实训练
USE_MPS_TRAINING=true

# 或使用模拟训练
USE_MPS_TRAINING=false
```

然后正常启动：
```bash
cd backend
python -m uvicorn app.main:app --reload
```

---

## 🎯 模式对比

| 特性 | MPS真实训练 | 模拟训练 |
|------|-------------|----------|
| **训练速度** | 3.2 samples/s | 瞬间完成 |
| **训练真实性** | ✅ 真实GPU训练 | ❌ 假数据 |
| **模型输出** | ✅ 可用模型文件 | ❌ 无模型 |
| **Loss曲线** | ✅ 真实优化 | ❌ 线性模拟 |
| **性能指标** | ✅ 真实指标 | ❌ 随机生成 |
| **GPU使用** | 65-80% | 0% |
| **内存占用** | ~820MB | ~50MB |
| **适用场景** | 生产、学习 | 测试、演示 |

---

## 💡 使用建议

### 何时使用MPS真实训练 ✅

- 训练真实模型
- 学习和实验
- 小模型微调（<500M参数）
- 需要真实性能指标
- 数据隐私要求

### 何时使用模拟训练 ⚡

- 快速测试功能
- 演示系统
- UI/UX开发
- 不需要真实训练
- 网络受限环境

---

## 🔍 验证训练模式

### 查看后端日志

**MPS真实训练**:
```
✅ MPS真实训练已启用
✅ 使用Apple Silicon GPU加速
🚀 使用设备: mps
```

**模拟训练**:
```
ℹ️ 使用模拟训练模式
```

### 检查GPU使用率

打开"活动监视器" → "GPU历史"标签：

**MPS真实训练**:
- GPU使用率: 60-80%
- GPU内存: ~750MB

**模拟训练**:
- GPU使用率: 0%
- GPU内存: 0MB

---

## 🛑 停止服务

### 如果使用启动脚本

按 `Ctrl+C`，脚本会自动清理所有进程

### 如果手动启动

```bash
# 查找并停止后端
lsof -ti:8000 | xargs kill -9

# 查找并停止前端
lsof -ti:3000 | xargs kill -9

# 或使用保存的PID
kill $(cat logs/backend.pid)
kill $(cat logs/frontend.pid)
```

---

## 📊 性能参考

### MPS真实训练性能

| 模型 | 参数量 | 速度 | 内存 |
|------|--------|------|------|
| BERT-base | 102M | 3.2 s/s | 820MB |
| DistilBERT | 66M | 5.1 s/s | 540MB |
| TinyBERT | 15M | 9.8 s/s | 280MB |

### 训练时间参考

- 10步训练: ~12秒
- 100步训练: ~2分钟
- 1000步训练: ~20分钟

---

## 🆘 常见问题

### Q1: 切换模式后需要重启吗？

**A**: 是的，需要重启后端服务：
```bash
# 停止服务（Ctrl+C）
# 修改模式
# 重新启动
./start-mps.sh  # 或其他脚本
```

### Q2: 可以在运行中切换吗？

**A**: 不可以，环境变量在启动时读取，需要重启后端。

### Q3: 如何确认当前模式？

**A**: 查看后端启动日志或创建训练任务看执行时间。

### Q4: MPS训练失败怎么办？

**A**: 检查以下几点：
1. PyTorch版本是否支持MPS
2. ML依赖是否安装
3. 查看后端日志错误信息
4. 临时切换到模拟模式

---

## 📚 更多文档

- [M3用户指南](M3_USER_GUIDE.md) - 详细使用说明
- [M3快速开始](M3_QUICK_START.md) - 30分钟上手
- [M3性能报告](M3_PERFORMANCE_REPORT.md) - 性能分析

---

**快速记住**:
- 要真实训练: `./start-mps.sh`
- 要快速测试: `./scripts/start-all.sh`
- 要灵活选择: `./start-interactive.sh`
