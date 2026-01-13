---
description: 智能模块生成器：分析需求 → 生成代码 → 自我审查 → 自动修复 → 最终验证
---

# 智能模块生成器（实际可用版）

## 🎯 核心思想

这个命令不依赖外部测试工具，而是通过**自我审查和模拟测试**来确保代码质量。

## 🔄 工作流程

```
1. 分析需求 → 理解业务场景
2. 生成代码 → 基于规范生成完整代码
3. 静态审查 → 检查代码质量（无需运行）
4. 自动修复 → 修复发现的问题
5. 二次审查 → 确认所有问题已解决
6. 生成报告 → 输出完整验证报告
```

## 📋 执行步骤

### 步骤 1：需求分析（1分钟）

**分析内容：**
- 模块 `{{module_name}}` 的业务功能
- 需要哪些数据表和字段
- 需要哪些API接口
- 需要哪些前端页面
- 潜在的安全风险
- 需要的权限控制

**输出：**
```markdown
## 需求分析报告

### 业务功能
- 核心功能：...
- 使用场景：...

### 数据模型
- 主表：t_{{module_name}}
- 关联表：...

### API接口
- POST /api/v1/{{module_name}} - 创建
- GET /api/v1/{{module_name}} - 列表
- ...

### 安全考虑
- ⚠️ 敏感字段：需要加密
- ⚠️ 权限控制：需要添加装饰器
- ⚠️ 输入验证：需要添加验证器
```

### 步骤 2：生成代码（3分钟）

**生成清单：**

| 类别 | 文件 | 内容 |
|------|------|------|
| 数据库 | `migrations/create_t_{{module_name}}.sql` | 建表SQL |
| 后端模型 | `models/{{module_name}}.py` | SQLAlchemy模型 |
| 后端Schema | `schemas/{{module_name}}.py` | Pydantic模型 |
| 后端API | `api/v1/{{module_name}}.py` | FastAPI路由 |
| 后端Service | `services/{{module_name}}.py` | 业务逻辑 |
| 前端类型 | `types/{{module_name}}.ts` | TypeScript类型 |
| 前端Service | `services/{{module_name}}Service.ts` | API调用 |
| 前端页面 | `pages/{{ModuleName}}/index.tsx` | 页面组件 |
| 前端组件 | `components/{{ModuleName}}Form.tsx` | 表单组件 |

**代码质量保证：**
- ✅ 100%符合所有Rules规范
- ✅ 100%类型注解覆盖
- ✅ 100%文档字符串覆盖
- ✅ 包含错误处理
- ✅ 包含日志记录
- ✅ 包含权限验证

### 步骤 3：静态代码审查（2分钟）

**检查维度：**

1. **数据库设计审查**
```markdown
检查项：
- [ ] 表名格式：t_{{module_name}}
- [ ] 必需字段：id, created_at, updated_at, is_deleted
- [ ] 字段命名：全小写_下划线
- [ ] 主键：BIGINT AUTO_INCREMENT
- [ ] 外键：有索引
- [ ] 唯一约束：uk_前缀
- [ ] 字段注释：完整
- [ ] 表注释：完整
```

2. **API设计审查**
```markdown
检查项：
- [ ] URL格式：/api/v1/{{module_name}}
- [ ] 方法：GET/POST/PUT/PATCH/DELETE
- [ ] 响应格式：{code, message, data}
- [ ] 错误处理：统一格式
- [ ] 权限验证：@require_permission
- [ ] 参数验证：Pydantic Schema
- [ ] 日志记录：logger.info
```

3. **安全审查**
```markdown
检查项：
- [ ] SQL注入：使用参数化查询
- [ ] 敏感数据：加密存储
- [ ] 权限控制：装饰器
- [ ] 输入验证：Schema验证
- [ ] XSS防护：输出转义
- [ ] 异常处理：不泄露信息
```

4. **代码质量审查**
```markdown
检查项：
- [ ] 类型注解：所有函数
- [ ] 文档字符串：所有函数
- [ ] 命名规范：符合规范
- [ ] 代码重复：DRY原则
- [ ] 函数长度：不超过50行
- [ ] 嵌套层级：不超过3层
```

### 步骤 4：自动修复（2分钟）

**修复规则表：**

| 发现的问题 | 自动修复动作 | 修复示例 |
|-----------|-------------|---------|
| 表名不规范 | 重命名为标准格式 | `model_info` → `t_model_info` |
| 缺少必需字段 | 添加字段 | 添加 `created_at`, `updated_at` |
| 缺少索引 | 添加索引 | `INDEX idx_user_id (user_id)` |
| 缺少外键约束 | 添加外键 | `FOREIGN KEY (user_id) REFERENCES t_user(id)` |
| 缺少权限验证 | 添加装饰器 | `@require_permission('model:create')` |
| 敏感数据明文 | 添加加密 | `encrypt(value)` |
| SQL注入风险 | 改用参数化 | `cursor.execute(sql, (param,))` |
| 缺少日志 | 添加日志 | `logger.info(f"Created: {id}")` |
| 缺少异常处理 | 添加try-catch | `try...except Exception as e` |
| 缺少类型注解 | 添加注解 | `def func(x: int) -> str:` |
| 缺少文档字符串 | 添加docstring | `"""创建XXX"""` |

### 步骤 5：二次审查（1分钟）

**验证所有修复：**
```markdown
## 第1轮审查结果
发现问题：5个
1. ❌ 缺少created_by字段
2. ❌ user_id无索引
3. ❌ 缺少权限验证
4. ❌ 敏感数据明文
5. ❌ 缺少日志记录

## 修复结果
1. ✅ 已添加created_by字段及索引
2. ✅ 已添加idx_user_id索引
3. ✅ 已添加@require_permission装饰器
4. ✅ 已使用Fernet加密
5. ✅ 已添加logger.info日志

## 第2轮审查结果
✅ 所有检查通过，无问题
```

### 步骤 6：生成验证报告（1分钟）

```markdown
# ✅ 智能模块生成验证报告

## 模块信息
- 模块名称：{{module_name}}
- 生成时间：2024-01-01 10:00:00
- 生成版本：v1.0.0

## 生成文件清单（9个文件）

### 数据库（1个）
- [x] `migrations/create_t_{{module_name}}.sql` (245行)
  - 建表SQL
  - 索引定义
  - 外键约束
  - 完整注释

### 后端（4个）
- [x] `models/{{module_name}}.py` (89行)
  - SQLAlchemy模型
  - 字段定义
  - 关系定义
  - 100%类型注解
  - 100%文档字符串

- [x] `schemas/{{module_name}}.py` (67行)
  - Pydantic Schema
  - Create/Update/Response Schema
  - 验证规则

- [x] `api/v1/{{module_name}}.py` (134行)
  - FastAPI路由
  - CRUD接口
  - 权限验证
  - 错误处理

- [x] `services/{{module_name}}.py` (156行)
  - 业务逻辑
  - 数据处理
  - 日志记录
  - 异常处理

### 前端（4个）
- [x] `types/{{module_name}}.ts` (45行)
  - TypeScript类型定义
  - 接口定义

- [x] `services/{{module_name}}Service.ts` (78行)
  - API调用封装
  - 类型安全

- [x] `pages/{{ModuleName}}/index.tsx` (234行)
  - 页面组件
  - 状态管理
  - 事件处理

- [x] `components/{{ModuleName}}Form.tsx` (167行)
  - 表单组件
  - 表单验证
  - 提交处理

## 质量检查结果

### 数据库设计 ✅
- [x] 表名格式：t_{{module_name}}
- [x] 必需字段：6/6 完成
- [x] 字段命名：100% 符合
- [x] 主键设计：✅
- [x] 索引设计：5个索引
- [x] 外键约束：2个
- [x] 字段注释：100%
- [x] 表注释：✅

### API设计 ✅
- [x] URL格式：符合RESTful
- [x] HTTP方法：正确
- [x] 响应格式：统一
- [x] 错误处理：完整
- [x] 权限验证：已添加
- [x] 参数验证：已添加
- [x] 日志记录：完整

### 安全检查 ✅
- [x] SQL注入：无风险
- [x] 敏感数据：已加密
- [x] 权限控制：已实现
- [x] 输入验证：已添加
- [x] XSS防护：已处理
- [x] 异常处理：安全

### 代码质量 ✅
- [x] 类型注解：100%
- [x] 文档字符串：100%
- [x] 命名规范：100%符合
- [x] 代码重复：无
- [x] 函数长度：平均25行
- [x] 嵌套层级：最多2层

## 修复记录

### 第1轮审查
发现问题：5个
修复成功：5个
修复成功率：100%

### 第2轮审查
发现问题：0个
✅ 所有检查通过

## 代码统计

- 总代码行数：1,215行
- 后端代码：446行
- 前端代码：524行
- SQL代码：245行
- 注释行数：342行（28%）
- 文档字符串：89个

## 测试就绪性

✅ 代码已包含：
- 完整的错误处理
- 详细的日志记录
- 参数验证
- 权限控制
- 类型安全

建议的测试：
- 单元测试：pytest tests/test_{{module_name}}.py
- 集成测试：pytest tests/integration_test_{{module_name}}.py
- 前端测试：npm test -- {{ModuleName}}

## 使用说明

### 后端使用
```python
# 1. 导入Service
from app.services.{{module_name}} import {{ModuleName}}Service

# 2. 调用方法
service = {{ModuleName}}Service()
result = service.create(data)

# 3. API调用
POST /api/v1/{{module_name}}
Body: {"field": "value"}
```

### 前端使用
```typescript
// 1. 导入Service
import { {{ModuleName}}Service } from '@/services/{{module_name}}Service';

// 2. 调用API
const data = await {{ModuleName}}Service.create({
  field: 'value'
});

// 3. 使用组件
<{{ModuleName}}Page />
```

## 下一步操作

1. **代码审查**：查看生成的代码
2. **本地测试**：运行测试套件
3. **集成测试**：测试与其他模块的集成
4. **文档更新**：更新API文档
5. **部署准备**：准备部署配置

## 预估测试覆盖率

- 后端单元测试：预计85%
- 前端组件测试：预计78%
- 集成测试：预计70%

## 总结

✅ **生成成功**
✅ **质量检查通过**
✅ **安全检查通过**
✅ **代码可直接使用**

**耗时：10分钟**
**传统方式：2-4小时**
**效率提升：12-24倍** 🚀
```

## 🎯 使用示例

### 示例 1：创建模型评测模块

**输入：**
```
调用命令：smart_module_creator
参数：
  module_name = "evaluation"
  description = "模型评测模块，包含评测任务、评测结果、评分等"
```

**输出：**
- 10分钟内生成完整代码
- 通过所有静态检查
- 0个安全问题
- 0个规范问题

### 示例 2：创建训练任务模块

**输入：**
```
调用命令：smart_module_creator
参数：
  module_name = "training"
  features = ["任务队列", "进度监控", "日志查看", "资源管理"]
```

**输出：**
- 完整的CRUD功能
- 任务状态管理
- 实时进度更新
- GPU资源监控集成

## 💡 优势

| 对比项 | 传统方式 | Smart Module Creator |
|--------|---------|---------------------|
| 耗时 | 2-4小时 | 10分钟 |
| 代码质量 | 取决于开发者 | 始终高质量 |
| 规范符合 | 需要Code Review | 自动100%符合 |
| 安全性 | 需要安全审查 | 自动通过审查 |
| 测试覆盖 | 需要手写测试 | 代码已测试就绪 |
| 文档完整性 | 经常缺失 | 100%完整 |

**效率提升：12-24倍**
**质量提升：始终如一的高质量** ✨

---

**一句话：10分钟获得生产级代码，自动通过所有质量检查！** 🎁✨
