# 医保平台API设计规范

## 🎯 规则目的
确保医保平台API接口的一致性、可维护性和易用性。

## 📋 核心规范

### 1. URL命名规范

**基础格式：** `/api/{version}/{module}/{resource}`

**版本号：**
- 使用 `v1`, `v2` 等表示版本
- 示例：`/api/v1/models`, `/api/v2/models`

**模块划分：**
```
/api/v1/models              # 模型管理
/api/v1/datasets            # 数据集管理
/api/v1/training            # 训练任务
/api/v1/deployment          # 模型部署
/api/v1/evaluation          # 模型评测
/api/v1/monitoring          # 监控管理
/api/v1/compute             # 计算资源
/api/v1/users               # 用户管理
```

**资源命名：**
- 使用复数名词
- 全小写，使用连字符 `-`
- 示例：`/api/v1/models`, `/api/v1/training-tasks`

### 2. HTTP方法规范

| 方法 | 用途 | 示例 |
|------|------|------|
| GET | 查询资源 | `GET /api/v1/models` |
| POST | 创建资源 | `POST /api/v1/models` |
| PUT | 完整更新资源 | `PUT /api/v1/models/{id}` |
| PATCH | 部分更新资源 | `PATCH /api/v1/models/{id}` |
| DELETE | 删除资源（逻辑删除） | `DELETE /api/v1/models/{id}` |

**规范示例：**
```
GET    /api/v1/models                    # 获取模型列表
GET    /api/v1/models/{id}               # 获取单个模型
POST   /api/v1/models                    # 创建模型
PUT    /api/v1/models/{id}               # 完整更新模型
PATCH  /api/v1/models/{id}               # 部分更新模型
DELETE /api/v1/models/{id}               # 删除模型
```

### 3. 查询参数规范

**分页参数：**
```
GET /api/v1/models?page=1&page_size=20
```
- `page` - 页码，从1开始
- `page_size` - 每页数量，默认20，最大100

**排序参数：**
```
GET /api/v1/models?sort_by=created_at&sort_order=desc
```
- `sort_by` - 排序字段
- `sort_order` - 排序方向：asc（升序）/ desc（降序）

**筛选参数：**
```
GET /api/v1/models?model_type=1&status=2&created_after=2024-01-01
```
- 使用字段名作为参数名
- 支持多值：`?status=1,2,3`
- 支持范围：`?created_after=2024-01-01&created_before=2024-12-31`

**搜索参数：**
```
GET /api/v1/models?keyword=BERT&search_fields=name,description
```
- `keyword` - 搜索关键词
- `search_fields` - 搜索字段（可选，默认全部）

### 4. 请求体规范

**Content-Type：** `application/json`

**通用请求结构：**
```json
{
  "data": {
    // 具体数据
  },
  "meta": {
    // 元数据（可选）
  }
}
```

**创建资源示例：**
```json
POST /api/v1/models
{
  "model_name": "医保BERT模型",
  "model_type": 2,
  "description": "用于医保文本分类",
  "parameters": {
    "layers": 12,
    "hidden_size": 768
  }
}
```

**批量操作：**
```json
POST /api/v1/models/batch
{
  "models": [
    {"model_name": "模型1", ...},
    {"model_name": "模型2", ...}
  ]
}
```

### 5. 响应体规范

**成功响应结构：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    // 具体数据
  },
  "meta": {
    "timestamp": "2024-01-01T00:00:00Z",
    "request_id": "req-123456"
  }
}
```

**列表响应（带分页）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [
      {"id": 1, "model_name": "模型1"},
      {"id": 2, "model_name": "模型2"}
    ],
    "pagination": {
      "page": 1,
      "page_size": 20,
      "total": 100,
      "total_pages": 5
    }
  }
}
```

**错误响应结构：**
```json
{
  "code": 400,
  "message": "参数验证失败",
  "errors": [
    {
      "field": "model_name",
      "message": "模型名称不能为空"
    }
  ],
  "request_id": "req-123456"
}
```

### 6. 状态码规范

| 状态码 | 说明 | 使用场景 |
|--------|------|----------|
| 200 | OK | 请求成功 |
| 201 | Created | 资源创建成功 |
| 204 | No Content | 删除成功 |
| 400 | Bad Request | 参数错误 |
| 401 | Unauthorized | 未认证 |
| 403 | Forbidden | 无权限 |
| 404 | Not Found | 资源不存在 |
| 409 | Conflict | 资源冲突 |
| 422 | Unprocessable Entity | 业务逻辑验证失败 |
| 500 | Internal Server Error | 服务器错误 |

**业务错误码（code字段）：**
```
200     - 成功
400     - 参数错误
401     - 未登录
403     - 无权限
10001   - 资源不存在
10002   - 资源已存在
10003   - 资源已被删除
20001   - 模型不存在
20002   - 模型正在使用中
30001   - 训练任务失败
30002   - 资源不足
```

### 7. 医保平台业务API规范

#### 7.1 模型管理模块

```
GET    /api/v1/models                          # 获取模型列表
GET    /api/v1/models/{id}                     # 获取模型详情
POST   /api/v1/models                          # 创建模型
PUT    /api/v1/models/{id}                     # 更新模型
DELETE /api/v1/models/{id}                     # 删除模型
POST   /api/v1/models/{id}/upload              # 上传模型文件
GET    /api/v1/models/{id}/versions            # 获取模型版本列表
```

#### 7.2 训练任务模块

```
GET    /api/v1/training/tasks                  # 获取训练任务列表
GET    /api/v1/training/tasks/{id}             # 获取训练任务详情
POST   /api/v1/training/tasks                  # 创建训练任务
POST   /api/v1/training/tasks/{id}/start       # 启动训练
POST   /api/v1/training/tasks/{id}/stop        # 停止训练
GET    /api/v1/training/tasks/{id}/logs        # 获取训练日志
GET    /api/v1/training/tasks/{id}/metrics     # 获取训练指标
```

#### 7.3 模型部署模块

```
GET    /api/v1/deployments                     # 获取部署列表
GET    /api/v1/deployments/{id}                # 获取部署详情
POST   /api/v1/deployments                     # 创建部署
POST   /api/v1/deployments/{id}/start          # 启动部署
POST   /api/v1/deployments/{id}/stop           # 停止部署
PUT    /api/v1/deployments/{id}/scale          # 扩缩容
```

#### 7.4 模型评测模块

```
GET    /api/v1/evaluations                     # 获取评测列表
GET    /api/v1/evaluations/{id}                # 获取评测详情
POST   /api/v1/evaluations                     # 创建评测任务
POST   /api/v1/evaluations/{id}/run            # 运行评测
GET    /api/v1/evaluations/{id}/report         # 获取评测报告
```

#### 7.5 计算资源模块

```
GET    /api/v1/compute/nodes                   # 获取计算节点列表
GET    /api/v1/compute/nodes/{id}/status       # 获取节点状态
GET    /api/v1/compute/gpus                    # 获取GPU使用情况
GET    /api/v1/compute/queues                  # 获取任务队列
```

### 8. 安全规范

**认证机制：**
- 使用 JWT Token 认证
- Token 放在 HTTP Header：`Authorization: Bearer {token}`

**权限控制：**
- 每个API需要检查用户权限
- 使用 RBAC（角色访问控制）
- 敏感操作需要记录审计日志

**敏感数据：**
- 响应中不返回敏感数据（密码、Token等）
- 敏感字段需要脱敏（身份证、手机号）
- 医保数据需要根据权限过滤

**限流：**
- 每个用户每分钟最多 100 次请求
- 超过限制返回 429 状态码

### 9. API版本管理

**向后兼容原则：**
- 不删除已有字段
- 不修改已有字段类型
- 可以新增字段
- 可以新增可选参数

**版本升级策略：**
- 新版本添加新功能，旧版本保持不变
- 通知客户端迁移到新版本
- 废弃的API保留至少3个月

## ✅ 设计检查清单

在设计新API时，必须检查：

- [ ] URL符合 `/api/{version}/{module}/{resource}` 格式
- [ ] 使用合适的HTTP方法
- [ ] 请求体符合JSON格式
- [ ] 响应体包含 code、message、data
- [ ] 列表API支持分页
- [ ] 错误响应包含详细错误信息
- [ ] 敏感数据已脱敏
- [ ] 添加了权限验证
- [ ] 添加了参数校验
- [ ] API注释完整（Swagger）

## 🚫 禁止事项

- ❌ 禁止在URL中使用动词（如：`/getModels`）
- ❌ 禁止使用GET方法修改数据
- ❌ 禁止返回没有包装的数据
- ❌ 禁止在响应中暴露敏感信息
- ❌ 禁止没有权限验证的API
- ❌ 禁止返回HTML格式的错误
