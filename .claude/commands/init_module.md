---
description: 初始化医保平台新模块，生成完整的项目结构和代码框架
---

# 初始化医保平台新模块

请为医保平台创建一个新的模块 `{{module_name}}`。

## 要求

请按照以下步骤创建完整的项目结构：

### 1. 分析模块需求
- 理解 `{{module_name}}` 模块的业务功能
- 确定需要的数据表和API接口
- 设计前端页面结构

### 2. 创建后端结构
```
backend/app/
├── api/v1/{{module_name}}.py       # API路由
├── models/{{module_name}}.py       # 数据库模型
├── schemas/{{module_name}}.py      # Pydantic模型
└── services/{{module_name}}.py     # 业务逻辑
```

### 3. 创建前端结构
```
frontend/src/
├── pages/{{ModuleName}}/
│   ├── index.tsx                   # 主页面
│   ├── service.ts                  # API调用
│   └── types.ts                    # 类型定义
└── components/{{ModuleName}}/
    └── {{ComponentName}}.tsx       # 组件
```

### 4. 生成数据库设计
根据 [数据库规范](../../.claude/rules/database_rule.md) 生成：
- 建表SQL
- 字段定义
- 索引设计

### 5. 生成API接口
根据 [API规范](../../.claude/rules/api_naming_rule.md) 生成：
- CRUD接口
- 请求参数
- 响应格式

### 6. 生成单元测试
- API测试
- Service测试
- 组件测试

### 7. 生成文档
- API文档（Swagger）
- 组件使用文档
- 业务流程文档

## 输出

请提供：
1. 完整的目录结构
2. 数据库建表SQL
3. 后端代码框架
4. 前端代码框架
5. API接口文档
6. 单元测试代码
7. 使用说明文档

## 注意事项
- 严格遵循医保平台的开发规范
- 确保代码安全性和合规性
- 添加完整的类型注解和注释
- 实现适当的错误处理
- 添加日志记录
