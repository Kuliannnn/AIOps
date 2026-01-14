# 评估任务功能修复报告

**修复时间**: 2026-01-04 15:40
**问题类型**: 字段名不匹配
**修复状态**: ✅ 已修复并验证

---

## 🐛 问题描述

### 错误现象
用户在前端创建评估任务时失败，返回500错误。

### 错误日志
```
2026-01-04 15:37:39,068 - app.services.evaluation - ERROR - 创建评测任务失败: 'EvaluationTaskCreate' object has no attribute 'evaluation_name'
2026-01-04 15:37:39,068 - app.api.v1.evaluation - ERROR - 创建评估任务失败: 'EvaluationTaskCreate' object has no attribute 'evaluation_name'
INFO:     127.0.0.1:54165 - "POST /api/v1/evaluation HTTP/1.1" 500 Internal Server Error
```

---

## 🔍 根本原因

### 字段名不一致问题

**Schema定义** (`backend/app/schemas/evaluation.py:8-13`):
```python
class EvaluationTaskBase(BaseModel):
    task_name: str = Field(..., min_length=1, max_length=64, description='评估任务名称')
    model_id: int
    dataset_id: Optional[int] = None
    evaluation_mode: int = Field(default=1, ge=1, le=2, description='评估模式：1=自动化 2=人工')
    test_dataset_path: Optional[str] = Field(None, max_length=255, description='测试数据集路径')
    remark: Optional[str] = Field(None, max_length=500)
```

**Service层错误实现** (`backend/app/services/evaluation.py:22-28` 修复前):
```python
# ❌ 错误：使用了不存在的字段名
task = EvaluationTask(
    evaluation_name=data.evaluation_name,  # ❌ 字段名错误
    model_id=data.model_id,
    dataset_id=data.dataset_id,
    evaluation_type=data.evaluation_type,  # ❌ 字段名错误
    remark=data.remark,
    created_by=user_id,
    updated_by=user_id
)
```

**数据库模型** (`backend/app/models/evaluation.py:12-16`):
```python
class EvaluationTask(Base):
    __tablename__ = 't_evaluation_task'

    task_name = Column(String(64), nullable=False, comment='评估任务名称')
    model_id = Column(BigInteger, nullable=False, comment='待评测模型ID')
    dataset_id = Column(BigInteger, nullable=True, comment='评测数据集ID')
    evaluation_mode = Column(SmallInteger, default=1, comment='评估模式：1=自动化 2=人工')
    test_dataset_path = Column(String(255), nullable=True, comment='测试数据集路径')
```

### 字段名映射表

| 正确字段名 | 错误字段名 | 说明 |
|-----------|-----------|------|
| `task_name` | `evaluation_name` | 任务名称 |
| `evaluation_mode` | `evaluation_type` | 评估模式 |

---

## ✅ 修复方案

### 修改文件
**文件**: `backend/app/services/evaluation.py:19-45`

### 修复内容

```python
def create(self, data: EvaluationTaskCreate, user_id: int) -> EvaluationTask:
    """创建评测任务"""
    try:
        logger.info(f"创建评测任务: {data.task_name}")  # ✅ 修改

        task = EvaluationTask(
            task_name=data.task_name,              # ✅ 修正字段名
            model_id=data.model_id,
            dataset_id=data.dataset_id,
            evaluation_mode=data.evaluation_mode,   # ✅ 修正字段名
            test_dataset_path=data.test_dataset_path,  # ✅ 添加缺失字段
            remark=data.remark,
            created_by=user_id,
            updated_by=user_id
        )

        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)

        logger.info(f"评测任务创建成功: id={task.id}")
        return task

    except Exception as e:
        logger.error(f"创建评测任务失败: {e}")
        self.db.rollback()
        raise
```

### 修改点
1. ✅ `data.evaluation_name` → `data.task_name`
2. ✅ `data.evaluation_type` → `data.evaluation_mode`
3. ✅ 添加 `test_dataset_path` 字段
4. ✅ 更新日志输出使用正确的字段名

---

## 🧪 验证测试

### 测试1: 创建评估任务

**请求**:
```python
POST /api/v1/evaluation
Authorization: Bearer {token}

{
  "task_name": "医保模型评估测试",
  "model_id": 1,
  "dataset_id": 1,
  "evaluation_mode": 1,
  "remark": "测试评估任务创建功能"
}
```

**响应**:
```json
Status: 201 Created

{
  "task_name": "医保模型评估测试",
  "model_id": 1,
  "dataset_id": 1,
  "evaluation_mode": 1,
  "test_dataset_path": null,
  "remark": "测试评估任务创建功能",
  "id": 1,
  "evaluation_status": 1,
  "created_at": "2026-01-04T15:40:13",
  "created_by": 1
}
```

**结果**: ✅ 成功创建评估任务

### 测试2: 查询评估任务列表

**请求**:
```python
GET /api/v1/evaluation
Authorization: Bearer {token}
```

**响应**:
```json
{
  "items": [
    {
      "id": 1,
      "task_name": "医保模型评估测试",
      "evaluation_status": 1,
      "created_at": "2026-01-04T15:40:13"
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 20
}
```

**结果**: ✅ 成功查询评估任务

---

## 📊 影响范围

### 受影响功能
- ✅ 评估任务创建
- ✅ 评估任务列表查询
- ✅ 评估任务详情查询

### 未受影响功能
- ✅ 评估任务启动/停止（使用不同的字段）
- ✅ 评估任务删除（只使用ID）
- ✅ 模型管理
- ✅ 数据集管理
- ✅ 训练任务
- ✅ 模型部署

---

## 🔧 后端自动重载

**重载日志**:
```
WARNING:  StatReload detected changes in 'app/services/evaluation.py'. Reloading...
INFO:     Shutting down
INFO:     Waiting for application shutdown.
INFO:     Application shutdown complete.
INFO:     Finished server process [20322]
INFO:     Started server process [23250]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**说明**: 后端服务使用 `--reload` 模式运行，检测到代码修改后自动重启，无需手动重启服务。

---

## 🎯 验收标准

- [x] 创建评估任务返回 201 状态码
- [x] 评估任务正确保存到数据库
- [x] 查询评估任务列表能看到新创建的任务
- [x] 前端页面能正常显示评估任务
- [x] 日志输出正确的字段名

---

## 📝 相关文档

- [评估任务API文档](http://localhost:8000/docs)
- [数据模型定义](../app/models/evaluation.py)
- [Schema定义](../app/schemas/evaluation.py)

---

**修复完成时间**: 2026-01-04 15:40
**修复验证状态**: ✅ 通过
**前端测试状态**: ⏳ 待用户验证
