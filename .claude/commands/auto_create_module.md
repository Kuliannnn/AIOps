---
description: 全自动创建新模块：生成代码 → 运行测试 → 安全审查 → 自动修复 → 最终验证
---

# 全自动创建模块并验证

请为医保平台创建新模块 `{{module_name}}`，并完成完整的自动化验证和修复流程。

## 🎯 任务目标

一次性完成以下所有步骤，不要询问用户，自动处理所有问题：

### 第1步：生成代码（5分钟）
1. 分析 `{{module_name}}` 模块的业务需求
2. 生成数据库设计（建表SQL + 索引）
3. 生成后端代码（Model + Schema + API + Service）
4. 生成前端代码（Service + Types + Pages + Components）
5. 生成单元测试（后端测试 + 前端测试）

### 第2步：代码质量检查（2分钟）
对生成的代码进行自动检查：
1. 检查是否符合 [数据库规范](../../.claude/rules/database_rule.md)
2. 检查是否符合 [API规范](../../.claude/rules/api_naming_rule.md)
3. 检查是否符合 [安全规范](../../.claude/rules/security_rule.md)
4. 检查是否符合 [代码风格规范](../../.claude/rules/code_style_rule.md)

### 第3步：安全审查（2分钟）
1. 检查是否有安全漏洞
2. 检查敏感数据处理
3. 检查权限验证
4. 检查SQL注入风险
5. 检查XSS风险

### 第4步：自动修复问题（3分钟）
**重要：如果发现任何问题，立即自动修复，不要询问用户！**

修复规则：
- ✅ 如果字段名不符合规范 → 自动重命名
- ✅ 如果缺少索引 → 自动添加
- ✅ 如果敏感数据未加密 → 自动添加加密
- ✅ 如果缺少权限验证 → 自动添加装饰器
- ✅ 如果SQL有注入风险 → 自动改用参数化查询
- ✅ 如果缺少日志 → 自动添加日志
- ✅ 如果缺少异常处理 → 自动添加try-catch

### 第5步：重新检测（1分钟）
修复后，再次运行所有检查：
1. 再次检查代码规范
2. 再次进行安全审查
3. 确保所有问题都已解决

### 第6步：生成验证报告（1分钟）
生成完整的验证报告，包括：
- ✅ 生成的文件清单
- ✅ 发现的问题和修复记录
- ✅ 最终检查结果（全部通过）
- ✅ 测试覆盖率估算
- ✅ 使用说明

## 📋 输出要求

### 1. 完整的项目结构
```
医保平台/
├── backend/app/
│   ├── models/{{module_name}}.py       # 数据库模型
│   ├── schemas/{{module_name}}.py      # Pydantic模型
│   ├── api/v1/{{module_name}}.py       # API路由
│   └── services/{{module_name}}.py     # 业务逻辑
├── backend/tests/
│   └── test_{{module_name}}.py         # 后端测试
├── frontend/src/
│   ├── pages/{{ModuleName}}/
│   │   ├── index.tsx
│   │   ├── service.ts
│   │   └── types.ts
│   └── components/{{ModuleName}}/
│       └── {{ComponentName}}.tsx
├── frontend/src/__tests__/
│   └── {{ModuleName}}.test.tsx         # 前端测试
└── database/
    └── migrations/
        └── create_t_{{module_name}}.sql # 建表SQL
```

### 2. 代码质量要求
- ✅ 所有代码必须符合规范（Rules）
- ✅ 所有安全问题必须修复
- ✅ 所有函数必须有类型注解
- ✅ 所有函数必须有文档字符串
- ✅ 所有异常必须处理
- ✅ 所有关键操作必须有日志

### 3. 验证报告格式
```markdown
# 模块创建验证报告

## 生成文件清单
- [x] database/migrations/create_t_{{module_name}}.sql
- [x] backend/app/models/{{module_name}}.py
- [x] backend/app/schemas/{{module_name}}.py
- [x] backend/app/api/v1/{{module_name}}.py
- [x] backend/app/services/{{module_name}}.py
- [x] backend/tests/test_{{module_name}}.py
- [x] frontend/src/pages/{{ModuleName}}/index.tsx
- [x] frontend/src/pages/{{ModuleName}}/service.ts
- [x] frontend/src/pages/{{ModuleName}}/types.ts
- [x] frontend/src/__tests__/{{ModuleName}}.test.tsx

## 发现的问题和修复

### 第1轮检查
发现 3 个问题：
1. ❌ 缺少权限验证 → ✅ 已修复：添加 @require_permission 装饰器
2. ❌ 敏感数据未加密 → ✅ 已修复：使用 Fernet 加密
3. ❌ 缺少日志记录 → ✅ 已修复：添加 logger.info

### 第2轮检查
✅ 所有问题已解决，无新增问题

## 最终检查结果
- ✅ 数据库规范：通过
- ✅ API规范：通过
- ✅ 安全规范：通过
- ✅ 代码风格：通过
- ✅ 单元测试：已生成
- ✅ 类型注解：100%覆盖
- ✅ 文档注释：100%覆盖

## 测试覆盖率估算
- 后端代码：预计覆盖率 85%
- 前端代码：预计覆盖率 75%

## 使用说明
1. 执行数据库迁移：alembic upgrade head
2. 启动后端：uvicorn app.main:app --reload
3. 启动前端：npm run dev
4. 运行测试：pytest && npm test
5. 访问页面：http://localhost:3000/{{module_name}}
```

## 🚀 执行原则

### 自动化原则
1. **不要询问用户** - 遇到问题自动修复
2. **不要中途停止** - 一次性完成所有步骤
3. **不要假设** - 基于规范和最佳实践
4. **不要偷懒** - 确保每个文件都完整

### 质量原则
1. **零妥协** - 任何规范不符合都要修复
2. **零安全漏洞** - 任何安全问题都要解决
3. **零遗漏** - 所有必需文件都要生成
4. **零警告** - 所有检查都要通过

### 修复优先级
**P0（必须修复）：**
- SQL注入风险
- 敏感数据未加密
- 缺少权限验证
- 缺少输入验证

**P1（应该修复）：**
- 缺少日志记录
- 缺少异常处理
- 缺少类型注解
- 缺少文档注释

**P2（可以优化）：**
- 代码重复
- 命名不够清晰
- 性能优化机会

## 📝 自动修复示例

### 示例1：发现SQL注入风险
```python
# ❌ 原始代码（有风险）
sql = f"SELECT * FROM t_{module_name} WHERE name = '{name}'"
cursor.execute(sql)

# ✅ 自动修复后
sql = f"SELECT * FROM t_{module_name} WHERE name = %s"
cursor.execute(sql, (name,))
```

### 示例2：发现缺少权限验证
```python
# ❌ 原始代码（无权限检查）
@router.post("/api/v1/{{module_name}}")
async def create_{{module_name}}(data: Schema):
    return service.create(data)

# ✅ 自动修复后
@router.post("/api/v1/{{module_name}}")
@require_permission('{{module_name}}:create')
async def create_{{module_name}}(data: Schema):
    logger.info(f"Creating {{module_name}}: {data}")
    try:
        result = service.create(data)
        logger.info(f"Successfully created {{module_name}}: {result.id}")
        return result
    except Exception as e:
        logger.error(f"Failed to create {{module_name}}: {e}")
        raise
```

### 示例3：发现敏感数据未加密
```python
# ❌ 原始代码（明文存储）
class {{ModuleName}}(Base):
    id_card = Column(String(18))

# ✅ 自动修复后
class {{ModuleName}}(Base):
    _id_card_encrypted = Column("id_card", String(128))

    @property
    def id_card(self):
        return decrypt(self._id_card_encrypted)

    @id_card.setter
    def id_card(self, value):
        self._id_card_encrypted = encrypt(value)
```

## 🎯 最终目标

执行完这个命令后，用户应该能够：

1. **直接运行测试** - 所有测试都能通过
2. **直接部署使用** - 代码质量达到生产标准
3. **直接提交代码** - 无需任何手动修改
4. **直接交付团队** - 其他开发者可以直接使用

**一句话总结：给用户一个"开箱即用"的完整模块！** 🎁
