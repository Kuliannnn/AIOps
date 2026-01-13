---
description: 生成数据库迁移脚本和变更文档
---

# 数据库迁移

请为医保平台生成数据库迁移脚本。

## 迁移信息

**迁移类型：** `{{migration_type}}`
- `create` - 创建新表
- `alter` - 修改表结构
- `drop` - 删除表
- `seed` - 数据填充

**目标表：** `{{table_name}}`
**变更说明：** `{{description}}`

## 要求

### 1. 迁移脚本
根据使用的ORM生成迁移脚本：

**Alembic（Python/FastAPI）：**
```python
"""
{{description}}

Revision ID: {{revision_id}}
Create Date: {{create_date}}
"""
from alembic import op
import sqlalchemy as sa

def upgrade():
    # 升级脚本
    pass

def downgrade():
    # 降级脚本
    pass
```

**Flyway（Java/Spring Boot）：**
```sql
-- {{description}}
-- V{{version}}__{{description}}.sql

-- 升级SQL
```

### 2. 建表SQL（如果是create）
- 完整的CREATE TABLE语句
- 索引定义
- 外键约束
- 表注释和字段注释

### 3. 变更SQL（如果是alter）
- ALTER TABLE语句
- 新增/删除/修改字段
- 索引变更
- 约束变更

### 4. 回滚脚本
- 可以安全回滚的降级脚本
- 数据备份建议
- 回滚注意事项

### 5. 数据迁移（如需要）
- 数据迁移脚本
- 数据验证脚本
- 数据回滚脚本

### 6. 影响分析
- 影响的表和字段
- 影响的API接口
- 影响的前端页面
- 性能影响评估

## 输出

请提供：
1. 迁移脚本（upgrade + downgrade）
2. 变更SQL
3. 回滚SQL
4. 数据迁移脚本（如需要）
5. 测试验证脚本
6. 影响分析报告
7. 执行计划

## 注意事项
- [ ] 遵循 [数据库规范](../../.claude/rules/database_rule.md)
- [ ] 使用逻辑删除，不删除表
- [ ] 修改前备份数据
- [ ] 提供回滚方案
- [ ] 考虑执行时间（大表操作）
- [ ] 检查外键依赖
- [ ] 更新相关API和文档
- [ ] 通知相关人员

## 示例场景

### 创建新表
```
迁移类型：create
表名：t_model_evaluation
说明：创建模型评测表
```

### 添加字段
```
迁移类型：alter
表名：t_model_info
说明：添加模型大小字段 model_size_mb
```

### 添加索引
```
迁移类型：alter
表名：t_training_task
说明：为status和created_at添加联合索引
```

### 数据迁移
```
迁移类型：seed
表名：td_model_type
说明：填充模型类型字典数据
```

## 执行前检查清单
- [ ] 已在测试环境验证
- [ ] 已备份生产数据库
- [ ] 已通知相关人员
- [ ] 已准备回滚方案
- [ ] 已评估执行时间
- [ ] 已检查依赖关系
