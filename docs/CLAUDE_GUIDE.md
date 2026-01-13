# 医保平台 - Claude Code 开发指南

## 📚 文档概述

本文档说明如何使用 Claude Code + 自定义的 Skills/Commands/Rules/MCP 来高效开发医保平台。

---

## 🎯 快速开始

### 1. 确认文档结构

你的医保平台项目现在包含以下完整文档体系：

```
医保平台/
├── .claude/
│   ├── rules/              # 开发规范（4个）
│   │   ├── database_rule.md          # 数据库设计规范
│   │   ├── api_naming_rule.md        # API命名规范
│   │   ├── security_rule.md          # 安全开发规范
│   │   └── code_style_rule.md        # 代码风格规范
│   ├── commands/           # 快捷命令（4个）
│   │   ├── init_module.md            # 初始化新模块
│   │   ├── generate_crud.md          # 生成CRUD代码
│   │   ├── db_migration.md           # 数据库迁移
│   │   └── deploy_service.md         # 部署服务
│   └── mcp-scores/         # MCP服务器（3个）
│       ├── medical-insurance-api/    # 医保API连接
│       ├── gpu-monitor/              # GPU监控
│       └── model-evaluation/         # 模型评测
├── skills/                # 开发技能（5个）
│   ├── generate_database_schema/     # 生成数据库表设计
│   ├── generate_api_endpoints/       # 生成API接口
│   ├── create_module_prototype/      # 创建模块原型
│   ├── generate_unit_tests/          # 生成单元测试
│   └── review_security_compliance/   # 安全合规审查
└── docs/                  # 项目文档（需创建）
    ├── database_design.md            # 数据库设计文档
    ├── api_design.md                 # API设计文档
    └── ...
```

---

## 🚀 使用场景和示例

### 场景 1：创建新模块

**目标：** 创建"模型评测"模块

**步骤：**

1. **使用 Command 初始化模块**
```
调用命令：init_module
参数：
  module_name = "evaluation"
```

Claude Code 会：
- 创建完整的项目结构（前端+后端）
- 生成数据库设计SQL
- 生成CRUD API接口
- 生成单元测试框架
- 生成使用文档

2. **使用 Skill 生成数据库设计**
```
调用技能：generate-database-schema
参数：
  表名 = "t_evaluation_task"
  需求 = "模型评测任务表，包含评测类型、状态、分数等"
```

3. **使用 Skill 生成API接口**
```
调用技能：generate-api-endpoints
参数：
  资源名称 = "evaluations"
  需求 = "模型评测API，包括创建、启动、查询结果等"
```

**结果：** 完整的模块代码框架，包含前后端、测试、文档

---

### 场景 2：生成CRUD代码

**目标：** 为"训练任务"资源生成CRUD代码

**步骤：**

1. **调用 generate_crud Command**
```
调用命令：generate_crud
参数：
  resource_name = "training_task"
  resource_cn_name = "训练任务"
  fields_json = {
    "task_name": {"type": "string", "required": true},
    "model_id": {"type": "integer", "required": true},
    "dataset_id": {"type": "integer", "required": true},
    "status": {"type": "enum", "values": [1,2,3,4], "default": 1},
    "algorithm": {"type": "string", "required": true},
    "progress": {"type": "float", "default": 0}
  }
```

**结果：**
- 后端：Model、Schema、API、Service 完整代码
- 前端：Service、Types、页面组件、表单组件
- 测试：单元测试代码
- 数据库：迁移脚本

---

### 场景 3：代码安全审查

**目标：** 审查模型服务代码的安全性

**步骤：**

1. **调用 review_security_compliance Skill**
```
调用技能：review-security-compliance
参数：
  代码文件路径 = "app/services/model_service.py"
```

**结果：** 完整的安全审查报告，包括：
- 发现的安全问题（按严重程度分级）
- 每个问题的修复建议和代码示例
- 合规性检查结果
- 改进建议

---

### 场景 4：数据库变更

**目标：** 为模型表添加新字段

**步骤：**

1. **调用 db_migration Command**
```
调用命令：db_migration
参数：
  migration_type = "alter"
  table_name = "t_model_info"
  description = "添加模型大小和参数量字段"
  changes = [
    {"field": "model_size_mb", "type": "integer", "comment": "模型大小(MB)"},
    {"field": "parameter_count", "type": "bigint", "comment": "参数量"}
  ]
```

**结果：**
- Alembic迁移脚本（upgrade + downgrade）
- 修改表结构的SQL
- 数据验证脚本
- 影响分析报告

---

### 场景 5：部署服务

**目标：** 部署到生产环境

**步骤：**

1. **调用 deploy_service Command**
```
调用命令：deploy_service
参数：
  environment = "prod"
  service_name = "model-service"
  version = "v1.2.0"
  region = "cn-east-1"
```

**结果：**
- 完整的部署脚本
- Kubernetes配置文件
- 监控和告警配置
- 验证测试脚本
- 回滚方案

---

## 💡 最佳实践

### 1. 优先使用 Rules
所有代码都会自动遵守 [开发规范](../../.claude/rules/)，无需手动检查：
- ✅ 数据库表名自动符合规范
- ✅ API URL自动符合RESTful风格
- ✅ 代码自动符合安全要求

### 2. 善用 Commands 快速开发
使用 Commands 可以快速完成常见任务：
```
# 初始化模块（1分钟完成完整框架）
调用：init_module

# 生成CRUD（5分钟完成前后端代码）
调用：generate_crud

# 数据库迁移（2分钟完成迁移脚本）
调用：db_migration
```

### 3. 使用 Skills 自动化
Skills 可以处理复杂任务：
```
# 生成数据库设计（包含SQL、ER图、文档）
调用技能：generate-database-schema

# 生成完整API文档（Swagger、示例）
调用技能：generate-api-endpoints

# 生成单元测试（覆盖多种场景）
调用技能：generate-unit-tests
```

### 4. MCP 扩展能力
连接外部服务：
```
# 查询GPU资源
使用：gpu-monitor MCP服务器

# 调用医保API
使用：medical-insurance-api MCP服务器

# 启动模型评测
使用：model-evaluation MCP服务器
```

---

## 📋 开发工作流示例

### 完整功能开发流程

**需求：** 开发"模型训练"功能

#### 第1步：初始化模块（1分钟）
```
调用：init_module
参数：module_name = "training"
```
✅ 获得：完整的项目结构

#### 第2步：设计数据库（3分钟）
```
调用技能：generate-database-schema
参数：
  表名 = "t_training_task"
  需求 = "训练任务表，包含任务配置、状态、进度等"
```
✅ 获得：建表SQL、索引设计、ER图

#### 第3步：生成API（5分钟）
```
调用技能：generate-api-endpoints
参数：
  资源名称 = "training-tasks"
  需求 = "训练任务管理API"
```
✅ 获得：API文档、请求响应示例

#### 第4步：生成CRUD代码（5分钟）
```
调用命令：generate_crud
参数：
  resource_name = "training_task"
  字段定义 = [...]
```
✅ 获得：前后端完整代码

#### 第5步：生成单元测试（3分钟）
```
调用技能：generate-unit-tests
参数：代码文件 = "training_task"
```
✅ 获得：测试代码

#### 第6步：安全审查（2分钟）
```
调用技能：review-security-compliance
参数：代码路径 = "app/training"
```
✅ 获得：安全审查报告

#### 第7步：创建原型（5分钟）
```
调用技能：create-module-prototype
参数：模块名称 = "训练任务管理"
```
✅ 获得：页面原型、组件设计

**总计：** 约25分钟完成完整功能框架！

---

## 🎓 技能组合示例

### 示例 1：快速开发CRUD功能
```
1. init_module          # 初始化模块结构
2. generate_database_schema  # 设计数据库
3. generate_api_endpoints    # 设计API
4. generate_crud             # 生成代码
5. generate_unit_tests       # 生成测试
```

### 示例 2：代码审查和优化
```
1. review_security_compliance  # 安全审查
2. generate_unit_tests         # 补充测试
3. 人工审查代码
```

### 示例 3：数据库变更流程
```
1. db_migration      # 生成迁移脚本
2. review_security_compatibility  # 安全检查
3. deploy_service    # 部署
```

---

## 🔧 自定义和扩展

### 添加新的 Skill

1. 创建技能目录：
```
skills/your-skill-name/SKILL.md
```

2. 编写技能文档（参考现有技能格式）：
```markdown
---
name: your-skill-name
description: "技能描述"
---

# 技能说明

## 输入参数
...

## 执行步骤
...

## 输出格式
...
```

3. 使用技能：
```
调用技能：your-skill-name
```

### 添加新的 Command

1. 创建命令文件：
```
.claude/commands/your-command.md
```

2. 编写命令文档：
```markdown
---
description: "命令描述"
---

# 命令说明

请执行...
```

### 添加新的 Rule

规则会自动应用，创建后立即生效：

```
.claude/rules/your-rule.md
```

---

## 📖 相关资源

### 项目文档
- [需求文档](../简化版需求.docx)
- [数据库设计文档](../docs/database_design.md) (待创建)
- [API设计文档](../docs/api_design.md) (待创建)

### 开发规范
- [数据库规范](../../.claude/rules/database_rule.md)
- [API规范](../../.claude/rules/api_naming_rule.md)
- [安全规范](../../.claude/rules/security_rule.md)
- [代码风格规范](../../.claude/rules/code_style_rule.md)

### Claude Code 文档
- [Claude Code 官方文档](https://github.com/anthropics/claude-code)
- [Skills 开发指南](https://docs.anthropic.com/claude-code/skills)
- [MCP 协议规范](https://modelcontextprotocol.io/)

---

## ✅ 检查清单

在开始开发前，确认：

- [ ] 已阅读开发规范（Rules）
- [ ] 已了解可用的 Commands
- [ ] 已掌握 Skills 的使用方法
- [ ] 已配置 MCP 服务器（如需要）
- [ ] 已创建项目文档目录

---

## 🆘 常见问题

### Q: 如何选择合适的 Skill？
A: 根据任务类型：
- 数据库设计 → `generate-database-schema`
- API设计 → `generate-api-endpoints`
- 代码生成 → `generate_crud`
- 测试生成 → `generate_unit_tests`
- 安全审查 → `review-security-compliance`

### Q: Rules 是如何工作的？
A: Rules 会自动应用，所有生成的代码都会遵守规范，无需手动调用。

### Q: MCP 服务器是必须的吗？
A: 不是必须的。只有需要连接外部系统时才需要配置。

### Q: 如何调试生成的代码？
A: 建议流程：
1. 运行单元测试
2. 使用安全审查 Skill
3. 人工审查关键代码
4. 集成测试

---

## 🎉 总结

通过这套完整的文档体系，你可以：

✅ **10倍提升开发效率**
- 使用 Commands 快速完成常见任务
- 使用 Skills 自动化复杂工作
- Rules 保证代码质量

✅ **确保代码质量**
- 自动遵守所有开发规范
- 自动进行安全审查
- 自动生成单元测试

✅ **降低学习成本**
- 清晰的文档说明
- 丰富的示例代码
- 最佳实践指导

**开始使用，享受高效开发！** 🚀
