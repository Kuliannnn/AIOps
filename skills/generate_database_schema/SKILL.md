---
name: generate-database-schema
description: "根据业务需求生成医保平台数据库表结构设计。当用户请求生成数据库表结构时触发。"
---

# 生成数据库表结构设计

## 任务描述
根据用户的业务需求，自动生成符合医保平台数据库规范的完整表结构设计，包括建表SQL、索引设计、字段注释等。

## 输入参数

| 参数名 | 类型 | 必需 | 说明 |
|--------|------|------|------|
| 业务需求描述 | 文本 | 是 | 详细描述需要创建的表和业务场景 |
| 表名 | 字符串 | 是 | 表名（格式：t_模块_功能） |

## 执行步骤

### 步骤 1：分析业务需求

理解用户描述的业务场景，提取关键信息：
- 涉及的实体和关系
- 需要存储的数据
- 业务规则和约束
- 查询和操作特点

### 步骤 2：设计表结构

根据 [数据库规范](../../.claude/rules/database_rule.md) 设计表结构：

**表名格式：** `t_{模块}_{功能}`

**必需字段：**
- `id` BIGINT - 主键
- `created_at` DATETIME - 创建时间
- `created_by` BIGINT - 创建人ID
- `updated_at` DATETIME - 更新时间
- `updated_by` BIGINT - 更新人ID
- `is_deleted` TINYINT - 逻辑删除标记
- `remark` VARCHAR(500) - 备注

**业务字段：**
- 根据业务需求设计具体字段
- 遵循命名规范：全小写，下划线分隔
- 选择合适的字段类型
- 添加必要的约束

### 步骤 3：设计索引

**索引设计原则：**
- 主键自动创建索引
- 外键字段创建普通索引
- 唯一性字段创建唯一索引
- 频繁查询字段创建索引
- 联合查询创建联合索引

### 步骤 4：生成建表SQL

生成完整的建表SQL语句，包括：
- 表注释
- 字段定义和注释
- 主键约束
- 索引定义
- 字符集和排序规则

### 步骤 5：生成ER图描述

提供表的实体关系描述，说明：
- 与其他表的关系（一对一、一对多、多对多）
- 关联字段
- 级联规则

## 输出格式

### 1. 表结构说明

```markdown
## 表名：t_model_info

**表说明：** 模型信息表，用于存储医保大模型的基础信息

**字段列表：**

| 字段名 | 类型 | 约束 | 默认值 | 说明 |
|--------|------|------|--------|------|
| id | BIGINT | PK, AUTO_INCREMENT | | 主键ID |
| model_name | VARCHAR(64) | NOT NULL | | 模型名称 |
| model_type | TINYINT | NOT NULL | | 模型类型：1=GPT大模型 2=BERT模型 3=传统模型 |
| model_version | VARCHAR(32) | NOT NULL | | 模型版本号 |
| base_model_id | BIGINT | | NULL | 基础模型ID |
| parameters | JSON | | NULL | 模型参数：{"layers": 12, "hidden_size": 768} |
| description | VARCHAR(500) | | | 模型描述 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | | 创建时间 |
| created_by | BIGINT | | NULL | 创建人ID |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | | 更新时间 |
| updated_by | BIGINT | | NULL | 更新人ID |
| is_deleted | TINYINT | DEFAULT 0 | 0 | 逻辑删除：0=正常 1=已删除 |
| remark | VARCHAR(500) | | | 备注 |

**索引设计：**

| 索引名 | 索引类型 | 字段 | 说明 |
|--------|----------|------|------|
| PRIMARY | PRIMARY | id | 主键索引 |
| idx_model_name | NORMAL | model_name | 普通索引 |
| idx_model_type | NORMAL | model_type | 普通索引 |
| idx_created_by | NORMAL | created_by | 普通索引 |
| uk_model_version | UNIQUE | model_version | 唯一索引（同一版本唯一） |

**表关系：**
- 与 t_user 的关系：多对一（created_by -> t_user.id）
- 与 t_model_info 的关系：多对一（base_model_id -> t_model_info.id）
```

### 2. 建表SQL

```sql
-- ==========================================
-- 表名：t_model_info
-- 表说明：模型信息表
-- 作者：Claude Code
-- 创建时间：2024-01-01
-- ==========================================

CREATE TABLE t_model_info (
    -- 主键
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID',

    -- 业务字段
    model_name VARCHAR(64) NOT NULL COMMENT '模型名称',
    model_type TINYINT NOT NULL COMMENT '模型类型：1=GPT大模型 2=BERT模型 3=传统模型',
    model_version VARCHAR(32) NOT NULL COMMENT '模型版本号',
    base_model_id BIGINT UNSIGNED DEFAULT NULL COMMENT '基础模型ID',
    parameters JSON DEFAULT NULL COMMENT '模型参数配置',
    description VARCHAR(500) DEFAULT NULL COMMENT '模型描述',

    -- 通用字段
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    created_by BIGINT UNSIGNED DEFAULT NULL COMMENT '创建人ID',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    updated_by BIGINT UNSIGNED DEFAULT NULL COMMENT '更新新人ID',
    is_deleted TINYINT DEFAULT 0 COMMENT '逻辑删除：0=正常 1=已删除',
    remark VARCHAR(500) DEFAULT NULL COMMENT '备注',

    -- 主键约束
    PRIMARY KEY (id),

    -- 索引
    INDEX idx_model_name (model_name),
    INDEX idx_model_type (model_type),
    INDEX idx_created_by (created_by),
    INDEX idx_base_model_id (base_model_id),
    UNIQUE KEY uk_model_version (model_version),

    -- 外键约束（可选，根据实际需求）
    -- CONSTRAINT fk_base_model FOREIGN KEY (base_model_id) REFERENCES t_model_info(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='模型信息表';
```

### 3. ER图描述

使用 Mermaid 描述表关系：

```mermaid
erDiagram
    t_model_info ||--o{ t_model_info : "基于"
    t_model_info }o--|| t_user : "创建"
    t_model_info ||--o{ t_training_task : "训练"
    t_model_info ||--o{ t_deployment : "部署"

    t_model_info {
        bigint id PK
        varchar model_name
        tinyint model_type
        varchar model_version
        bigint base_model_id FK
    }

    t_user {
        bigint id PK
        varchar username
        varchar email
    }

    t_training_task {
        bigint id PK
        bigint model_id FK
        varchar task_name
        tinyint status
    }

    t_deployment {
        bigint id PK
        bigint model_id FK
        varchar endpoint_url
        tinyint status
    }
```

### 4. 数据字典

生成数据字典，说明：
- 字段用途
- 取值范围
- 示例数据
- 业务规则

```markdown
## 数据字典

### model_type（模型类型）

| 值 | 说明 | 示例 |
|----|------|------|
| 1 | GPT大模型 | GPT-4, Claude, 文心一言 |
| 2 | BERT模型 | BERT-base, RoBERTa |
| 3 | 传统模型 | CNN, RNN, LSTM |

### is_deleted（逻辑删除）

| 值 | 说明 |
|----|------|
| 0 | 正常（未删除） |
| 1 | 已删除 |

### parameters（模型参数JSON）

示例值：
```json
{
  "layers": 12,
  "hidden_size": 768,
  "attention_heads": 12,
  "vocab_size": 30522,
  "max_position_embeddings": 512
}
```
```

## 使用示例

### 示例 1：创建模型训练表

**用户输入：**
```
我需要一个表来存储模型训练任务的信息，包括训练任务名称、使用的数据集、训练状态、训练算法、训练进度等
```

**执行过程：**
1. 分析需求：模型训练任务管理
2. 设计表名：t_training_task
3. 设计字段：任务名称、数据集ID、状态、算法、进度、开始时间、结束时间等
4. 生成建表SQL和文档

**输出：**
完整的表结构设计、建表SQL、索引设计、ER图

### 示例 2：创建模型部署表

**用户输入：**
```
生成模型部署表，需要记录部署的模型、部署状态、服务端点URL、副本数量、GPU配置等
```

**输出：**
表名：t_model_deployment
字段：model_id, deploy_status, endpoint_url, replica_count, gpu_config等

## 注意事项

1. **遵循规范：** 严格遵循 [数据库设计规范](../../.claude/rules/database_rule.md)
2. **安全性：** 敏感字段必须加密
3. **扩展性：** 考虑未来可能的需求变化
4. **性能：** 合理设计索引，避免过度索引
5. **注释完整：** 每个字段都要有清晰的注释
6. **逻辑删除：** 使用 is_deleted 字段，禁止物理删除

## 相关规则

- [数据库设计规范](../../.claude/rules/database_rule.md)
- [安全开发规范](../../.claude/rules/security_rule.md)

## 扩展功能

### 批量生成关联表

如果用户描述了多个相关的实体，可以一次性生成多个表及其关系：

**输入：**
```
生成用户、角色、权限三个表，支持多对多关系
```

**输出：**
- t_user（用户表）
- t_role（角色表）
- t_permission（权限表）
- tr_user_role（用户角色关联表）
- tr_role_permission（角色权限关联表）

### 生成查询示例

除了建表SQL，还可以生成常用的查询语句示例：

```sql
-- 查询某个用户创建的模型
SELECT * FROM t_model_info WHERE created_by = ? AND is_deleted = 0;

-- 查询某个类型的模型
SELECT * FROM t_model_info WHERE model_type = 1 AND is_deleted = 0;

-- 查询模型及其基础模型信息
SELECT m1.*, m2.model_name as base_model_name
FROM t_model_info m1
LEFT JOIN t_model_info m2 ON m1.base_model_id = m2.id
WHERE m1.id = ?;
```
