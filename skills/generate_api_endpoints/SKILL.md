---
name: generate-api-endpoints
description: "根据业务需求生成医保平台RESTful API接口定义。当用户请求生成API接口时触发。"
---

# 生成RESTful API接口定义

## 任务描述
根据用户的业务需求，自动生成符合医保平台API规范的完整RESTful接口定义，包括请求方法、URL、参数、响应体等。

## 输入参数

| 参数名 | 类型 | 必需 | 说明 |
|--------|------|------|------|
| 业务需求描述 | 文本 | 是 | 详细描述需要实现的业务功能 |
| 资源名称 | 字符串 | 是 | API资源名称（如：models, training-tasks） |

## 执行步骤

### 步骤 1：分析业务需求

理解用户描述的业务场景，提取关键信息：
- 涉及的资源（实体）
- 需要支持的操作（CRUD）
- 业务规则和约束
- 查询和筛选条件

### 步骤 2：设计API URL结构

根据 [API设计规范](../../.claude/rules/api_naming_rule.md) 设计URL：

**URL格式：** `/api/v1/{module}/{resource}`

**RESTful设计原则：**
- 使用名词表示资源
- 使用HTTP方法表示操作
- 层级结构清晰
- 支持查询、分页、排序

### 步骤 3：定义请求参数

**路径参数：**
- 资源ID：`{id}`
- 子资源：`{sub_id}`

**查询参数：**
- 分页：`page`, `page_size`
- 排序：`sort_by`, `sort_order`
- 筛选：字段名作为参数
- 搜索：`keyword`, `search_fields`

**请求体：**
- Content-Type: application/json
- 使用对象包装数据
- 支持批量操作

### 步骤 4：定义响应结构

**成功响应：**
```json
{
  "code": 200,
  "message": "success",
  "data": {...},
  "meta": {...}
}
```

**错误响应：**
```json
{
  "code": 400,
  "message": "参数验证失败",
  "errors": [...]
}
```

### 步骤 5：生成接口文档

生成完整的接口文档，包括：
- 接口列表
- 请求示例
- 响应示例
- 错误码说明
- Swagger/OpenAPI规范

## 输出格式

### 1. 接口列表

```markdown
## 模型管理API

### 基础CRUD接口

| 接口 | 方法 | URL | 说明 |
|------|------|-----|------|
| 获取模型列表 | GET | /api/v1/models | 分页查询模型列表 |
| 获取模型详情 | GET | /api/v1/models/{id} | 查询单个模型详情 |
| 创建模型 | POST | /api/v1/models | 创建新模型 |
| 更新模型 | PUT | /api/v1/models/{id} | 完整更新模型 |
| 部分更新模型 | PATCH | /api/v1/models/{id} | 部分更新模型字段 |
| 删除模型 | DELETE | /api/v1/models/{id} | 逻辑删除模型 |

### 批量操作接口

| 接口 | 方法 | URL | 说明 |
|------|------|-----|------|
| 批量创建模型 | POST | /api/v1/models/batch | 批量创建多个模型 |
| 批量删除模型 | DELETE | /api/v1/models/batch | 批量删除多个模型 |

### 业务操作接口

| 接口 | 方法 | URL | 说明 |
|------|------|-----|------|
| 上传模型文件 | POST | /api/v1/models/{id}/upload | 上传模型权重文件 |
| 下载模型文件 | GET | /api/v1/models/{id}/download | 下载模型权重文件 |
| 获取模型版本 | GET | /api/v1/models/{id}/versions | 获取模型版本列表 |
| 复制模型 | POST | /api/v1/models/{id}/copy | 复制模型创建新版本 |
```

### 2. 接口详细设计

#### GET /api/v1/models

**接口说明：** 分页查询模型列表

**请求参数：**

| 参数名 | 类型 | 位置 | 必需 | 说明 |
|--------|------|------|------|------|
| page | Integer | Query | 否 | 页码，默认1 |
| page_size | Integer | Query | 否 | 每页数量，默认20，最大100 |
| sort_by | String | Query | 否 | 排序字段，默认created_at |
| sort_order | String | Query | 否 | 排序方向：asc/desc，默认desc |
| model_type | Integer | Query | 否 | 模型类型筛选：1=GPT 2=BERT 3=传统 |
| model_name | String | Query | 否 | 模型名称模糊查询 |
| created_after | String | Query | 否 | 创建时间起始（ISO 8601） |
| created_before | String | Query | 否 | 创建时间结束（ISO 8601） |

**请求示例：**
```bash
GET /api/v1/models?page=1&page_size=20&model_type=2&sort_by=created_at&sort_order=desc
```

**响应示例：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 1,
        "model_name": "医保BERT模型",
        "model_type": 2,
        "model_version": "v1.0.0",
        "description": "用于医保文本分类",
        "parameters": {
          "layers": 12,
          "hidden_size": 768
        },
        "created_at": "2024-01-01T10:00:00Z",
        "created_by": {
          "id": 100,
          "username": "zhang_san"
        }
      },
      {
        "id": 2,
        "model_name": "医保GPT模型",
        "model_type": 1,
        "model_version": "v1.0.0",
        "description": "用于医保问答",
        "parameters": {
          "layers": 32,
          "hidden_size": 4096
        },
        "created_at": "2024-01-02T10:00:00Z",
        "created_by": {
          "id": 101,
          "username": "li_si"
        }
      }
    ],
    "pagination": {
      "page": 1,
      "page_size": 20,
      "total": 100,
      "total_pages": 5
    }
  },
  "meta": {
    "timestamp": "2024-01-01T10:00:00Z",
    "request_id": "req-123456789"
  }
}
```

#### POST /api/v1/models

**接口说明：** 创建新模型

**请求头：**
```
Content-Type: application/json
Authorization: Bearer {token}
```

**请求体：**
```json
{
  "model_name": "医保BERT模型",
  "model_type": 2,
  "model_version": "v1.0.0",
  "base_model_id": null,
  "description": "用于医保文本分类",
  "parameters": {
    "layers": 12,
    "hidden_size": 768,
    "attention_heads": 12,
    "vocab_size": 30522
  }
}
```

**请求参数说明：**

| 参数名 | 类型 | 必需 | 说明 | 约束 |
|--------|------|------|------|------|
| model_name | String | 是 | 模型名称 | 1-64字符 |
| model_type | Integer | 是 | 模型类型 | 1=GPT 2=BERT 3=传统 |
| model_version | String | 是 | 模型版本号 | 符合semver规范 |
| base_model_id | Integer | 否 | 基础模型ID | 如果是微调模型 |
| description | String | 否 | 模型描述 | 最多500字符 |
| parameters | Object | 否 | 模型参数配置 | JSON对象 |

**响应示例：**
```json
{
  "code": 201,
  "message": "创建成功",
  "data": {
    "id": 1,
    "model_name": "医保BERT模型",
    "model_type": 2,
    "model_version": "v1.0.0",
    "created_at": "2024-01-01T10:00:00Z"
  },
  "meta": {
    "timestamp": "2024-01-01T10:00:00Z",
    "request_id": "req-123456789"
  }
}
```

**错误响应示例：**
```json
{
  "code": 400,
  "message": "参数验证失败",
  "errors": [
    {
      "field": "model_name",
      "message": "模型名称不能为空"
    },
    {
      "field": "model_version",
      "message": "模型版本号格式错误"
    }
  ],
  "meta": {
    "timestamp": "2024-01-01T10:00:00Z",
    "request_id": "req-123456789"
  }
}
```

### 3. Swagger/OpenAPI 规范

生成 OpenAPI 3.0 规范的 YAML/JSON 文档：

```yaml
openapi: 3.0.0
info:
  title: 医保平台API
  version: 1.0.0
  description: 医保大模型管理与服务平台API文档

servers:
  - url: https://api.medical-ai.com/api/v1
    description: 生产环境
  - url: https://api-staging.medical-ai.com/api/v1
    description: 测试环境

paths:
  /models:
    get:
      summary: 获取模型列表
      tags:
        - 模型管理
      parameters:
        - name: page
          in: query
          schema:
            type: integer
            default: 1
        - name: page_size
          in: query
          schema:
            type: integer
            default: 20
            maximum: 100
      responses:
        '200':
          description: 成功
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ModelListResponse'

    post:
      summary: 创建模型
      tags:
        - 模型管理
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/ModelCreateRequest'
      responses:
        '201':
          description: 创建成功
        '400':
          description: 参数错误

components:
  schemas:
    ModelCreateRequest:
      type: object
      required:
        - model_name
        - model_type
        - model_version
      properties:
        model_name:
          type: string
          minLength: 1
          maxLength: 64
        model_type:
          type: integer
          enum: [1, 2, 3]
        model_version:
          type: string
        description:
          type: string
          maxLength: 500

    ModelListResponse:
      type: object
      properties:
        code:
          type: integer
        message:
          type: string
        data:
          type: object
          properties:
            items:
              type: array
              items:
                $ref: '#/components/schemas/Model'
            pagination:
              $ref: '#/components/schemas/Pagination'

    Model:
      type: object
      properties:
        id:
          type: integer
        model_name:
          type: string
        model_type:
          type: integer
        model_version:
          type: string
        created_at:
          type: string
          format: date-time
```

### 4. 错误码说明

```markdown
## 错误码说明

| 错误码 | 说明 | 示例 |
|--------|------|------|
| 200 | 成功 | 请求成功 |
| 201 | 创建成功 | 资源创建成功 |
| 400 | 参数错误 | 参数验证失败 |
| 401 | 未认证 | Token无效或过期 |
| 403 | 无权限 | 没有访问此资源的权限 |
| 404 | 资源不存在 | 模型不存在 |
| 409 | 资源冲突 | 模型版本号已存在 |
| 422 | 业务错误 | 业务逻辑验证失败 |
| 500 | 服务器错误 | 服务器内部错误 |

## 业务错误码

| 错误码 | 说明 | 解决方案 |
|--------|------|----------|
| 10001 | 资源不存在 | 检查资源ID是否正确 |
| 10002 | 资源已存在 | 修改资源名称或标识 |
| 10003 | 资源已被删除 | 资源已被删除，无法操作 |
| 20001 | 模型不存在 | 检查模型ID是否正确 |
| 20002 | 模型正在使用中 | 模型正在训练或部署，无法删除 |
| 20003 | 模型文件损坏 | 重新上传模型文件 |
| 30001 | 训练任务失败 | 检查训练日志和资源状态 |
| 30002 | 资源不足 | GPU资源不足，请稍后重试 |
```

### 5. 接口使用示例

提供多种编程语言的调用示例：

**cURL:**
```bash
curl -X GET https://api.medical-ai.com/api/v1/models \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json"
```

**JavaScript (Axios):**
```javascript
const axios = require('axios');

const response = await axios.get('https://api.medical-ai.com/api/v1/models', {
  headers: {
    'Authorization': 'Bearer YOUR_TOKEN'
  },
  params: {
    page: 1,
    page_size: 20,
    model_type: 2
  }
});

console.log(response.data);
```

**Python (requests):**
```python
import requests

headers = {
    'Authorization': 'Bearer YOUR_TOKEN',
    'Content-Type': 'application/json'
}

params = {
    'page': 1,
    'page_size': 20,
    'model_type': 2
}

response = requests.get(
    'https://api.medical-ai.com/api/v1/models',
    headers=headers,
    params=params
)

print(response.json())
```

## 使用示例

### 示例 1：生成训练任务管理API

**用户输入：**
```
我需要训练任务管理的API，包括创建训练任务、启动训练、停止训练、查询训练状态、获取训练日志等
```

**输出：**
- 完整的CRUD接口
- 训练控制接口（启动、停止）
- 训练监控接口（日志、指标）
- Swagger文档

### 示例 2：生成模型部署API

**用户输入：**
```
生成模型部署相关的API，需要支持创建部署、启动停止服务、扩缩容、获取服务状态等
```

**输出：**
- 部署管理接口
- 服务控制接口
- 监控查询接口

## 注意事项

1. **遵循规范：** 严格遵循 [API设计规范](../../.claude/rules/api_naming_rule.md)
2. **安全性：** 所有接口需要认证和授权
3. **参数验证：** 完整的参数校验规则
4. **错误处理：** 清晰的错误信息和错误码
5. **文档完整：** 提供完整的请求响应示例
6. **版本管理：** 考虑API版本的向后兼容性

## 相关规则

- [API设计规范](../../.claude/rules/api_naming_rule.md)
- [安全开发规范](../../.claude/rules/security_rule.md)

## 扩展功能

### 生成Mock数据

根据接口定义生成Mock数据，用于前端开发：

```javascript
// Mock数据示例
export const mockModels = [
  {
    id: 1,
    model_name: "医保BERT模型",
    model_type: 2,
    model_version: "v1.0.0",
    created_at: "2024-01-01T10:00:00Z"
  },
  {
    id: 2,
    model_name: "医保GPT模型",
    model_type: 1,
    model_version: "v1.0.0",
    created_at: "2024-01-02T10:00:00Z"
  }
];
```

### 生成前端SDK

根据API定义生成前端调用SDK：

```typescript
// services/modelService.ts
import api from './api';

export const modelService = {
  getList: (params: ModelQueryParams) => {
    return api.get('/models', { params });
  },

  getDetail: (id: number) => {
    return api.get(`/models/${id}`);
  },

  create: (data: ModelCreateData) => {
    return api.post('/models', data);
  },

  update: (id: number, data: ModelUpdateData) => {
    return api.put(`/models/${id}`, data);
  },

  delete: (id: number) => {
    return api.delete(`/models/${id}`);
  }
};
```
