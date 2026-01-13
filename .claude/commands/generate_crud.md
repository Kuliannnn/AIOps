---
description: 为指定资源生成完整的CRUD代码（前后端）
---

# 生成CRUD代码

请为医保平台的 `{{resource_name}}` 资源生成完整的CRUD代码。

## 资源信息

**资源名称：** `{{resource_name}}`
**中文名称：** `{{resource_cn_name}}`
**字段列表：**
```json
{{fields_json}}
```

## 要求

### 1. 后端代码
使用 FastAPI 生成：

**数据库模型（models/{{resource_name}}.py）：**
- SQLAlchemy模型定义
- 字段类型和约束
- 关系定义

**Pydantic Schema（schemas/{{resource_name}}.py）：**
- Create Schema
- Update Schema
- Response Schema
- Query Schema

**API路由（api/v1/{{resource_name}}.py）：**
- POST /api/v1/{{resource_name}} - 创建
- GET /api/v1/{{resource_name}} - 列表查询（分页、排序、筛选）
- GET /api/v1/{{resource_name}}/{id} - 详情查询
- PUT /api/v1/{{resource_name}}/{id} - 更新
- DELETE /api/v1/{{resource_name}}/{id} - 删除（逻辑删除）

**业务逻辑（services/{{resource_name}}.py）：**
- Service层封装
- 业务规则实现
- 异常处理

### 2. 前端代码
使用 React + TypeScript 生成：

**API服务（services/{{resource_name}}Service.ts）：**
- getList()
- getDetail(id)
- create(data)
- update(id, data)
- delete(id)

**类型定义（types/{{resource_name}}.ts）：**
- Interface定义
- 枚举类型

**页面组件（pages/{{ResourceName}}/index.tsx）：**
- 列表页面
- 表格组件
- 搜索表单
- 分页组件

**表单组件（components/{{ResourceName}}Form/index.tsx）：**
- 创建/编辑表单
- 表单验证
- 提交处理

### 3. 单元测试
- 后端API测试
- 前端组件测试
- Service层测试

### 4. 数据库迁移
- Alembic迁移脚本
- 建表SQL

## 输出

请提供：
1. 完整的后端代码
2. 完整的前端代码
3. 单元测试代码
4. 数据库迁移脚本
5. API文档
6. 使用示例

## 示例字段格式

```json
[
  {
    "name": "model_name",
    "type": "string",
    "length": 64,
    "required": true,
    "comment": "模型名称"
  },
  {
    "name": "model_type",
    "type": "enum",
    "values": [1, 2, 3],
    "default": 1,
    "comment": "模型类型"
  },
  {
    "name": "description",
    "type": "string",
    "length": 500,
    "required": false,
    "comment": "描述"
  }
]
```

## 注意事项
- 遵循 [数据库规范](../../.claude/rules/database_rule.md)
- 遵循 [API规范](../../.claude/rules/api_naming_rule.md)
- 遵循 [安全规范](../../.claude/rules/security_rule.md)
- 添加完整的类型注解
- 实现适当的错误处理
- 添加参数验证
- 实现权限控制
