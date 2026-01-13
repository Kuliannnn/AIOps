# 医保平台数据库设计规范

## 🎯 规则目的
确保医保平台数据库设计的一致性、安全性和可维护性。

## 📋 核心规范

### 1. 表命名规范

**表名格式：** `t_{模块}_{功能}`

- ✅ 正确：`t_user_profile`（用户信息表）
- ✅ 正确：`t_model_training`（模型训练表）
- ❌ 错误：`user_profiles`
- ❌ 错误：`UserProfile`

**前缀规则：**
- `t_` - 业务表（普通表）
- `tr_` - 关联表（关系表）
- `td_` - 字典表（数据字典）
- `tl_` - 日志表（日志记录）

**示例：**
- `t_user` - 用户表
- `tr_user_role` - 用户角色关联表
- `td_model_type` - 模型类型字典表
- `tl_operation_log` - 操作日志表

### 2. 字段命名规范

**字段名必须全小写，使用下划线分隔：**
- ✅ 正确：`user_name`, `created_at`, `model_version`
- ❌ 错误：`userName`, `Created_At`, `ModelVersion`

**通用字段：**
每个表必须包含以下字段：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| `id` | BIGINT | 主键ID，所有表的唯一标识 |
| `created_at` | DATETIME | 创建时间，DEFAULT CURRENT_TIMESTAMP |
| `created_by` | BIGINT | 创建人ID，关联 t_user.id |
| `updated_at` | DATETIME | 更新时间，ON UPDATE CURRENT_TIMESTAMP |
| `updated_by` | BIGINT | 更新人ID，关联 t_user.id |
| `is_deleted` | TINYINT | 逻辑删除标记，0=未删除，1=已删除 |
| `remark` | VARCHAR(500) | 备注说明 |

**特定业务字段命名模式：**
- `xxx_id` - 外键ID（如：`user_id`, `model_id`）
- `xxx_name` - 名称字段（如：`model_name`, `dataset_name`）
- `xxx_code` - 编码字段（如：`model_code`, `hospital_code`）
- `xxx_status` - 状态字段（如：`training_status`, `deploy_status`）
- `is_xxx` - 布尔字段（如：`is_public`, `is_active`）
- `xxx_url` - 链接字段（如：`model_url`, `image_url`）
- `xxx_time` - 时间字段（如：`start_time`, `end_time`）

### 3. 字段类型规范

**字符串类型：**
- `VARCHAR(32)` - 编码、短标识（如：`user_code`）
- `VARCHAR(64)` - 名称、标题（如：`model_name`）
- `VARCHAR(128)` - 描述、备注（如：`description`）
- `VARCHAR(500)` - 长文本备注
- `TEXT` - 超长文本内容

**数值类型：**
- `TINYINT` - 状态、标记（0-255）
- `INT` - 普通数值
- `BIGINT` - 主键、外键、大数值

**时间类型：**
- `DATETIME` - 日期时间
- `DATE` - 仅日期
- `TIMESTAMP` - 时间戳

**JSON类型：**
- `JSON/JSONB` - 存储配置、动态属性

### 4. 约束规范

**主键约束：**
- 每个表必须有主键 `id`
- 主键必须是 `BIGINT UNSIGNED NOT NULL AUTO_INCREMENT`

**外键约束：**
- 外键字段命名：`{关联表主键}`（如：`user_id`）
- 外键字段必须加索引
- 外键关联的字段必须明确注释
- 示例：`INDEX idx_user_id (user_id)`

**唯一约束：**
- 唯一索引命名：`uk_{字段名}`
- 示例：`UNIQUE KEY uk_model_code (model_code)`

**非空约束：**
- 重要字段必须加 `NOT NULL`
- 有默认值的字段可以不加

**默认值规范：**
- 字符串：`DEFAULT ''` 或 `DEFAULT NULL`
- 数值：`DEFAULT 0`
- 布尔：`DEFAULT 0`（0=否，1=是）
- 状态：`DEFAULT 1`（1=正常/启用）
- 时间：`DEFAULT CURRENT_TIMESTAMP`

### 5. 索引规范

**索引命名：**
- 普通索引：`idx_{字段名}`
- 唯一索引：`uk_{字段名}`
- 全文索引：`ft_{字段名}`
- 联合索引：`idx_{字段1}_{字段2}`

**索引创建原则：**
- ✅ 为外键字段创建索引
- ✅ 为频繁查询的字段创建索引（WHERE、ORDER BY）
- ✅ 为唯一性字段创建唯一索引
- ❌ 避免为低选择性字段创建索引（如：性别、状态）
- ❌ 避免过多索引（影响写入性能）

**示例：**
```sql
CREATE INDEX idx_user_id ON t_model_training(user_id);
CREATE INDEX idx_status_created ON t_model_training(status, created_at);
CREATE UNIQUE INDEX uk_model_code ON t_model(model_code);
```

### 6. 注释规范

**表注释：**
```sql
CREATE TABLE t_model (
    ...
) COMMENT='模型信息表';
```

**字段注释：**
```sql
model_name VARCHAR(64) NOT NULL COMMENT '模型名称',
model_type TINYINT NOT NULL COMMENT '模型类型：1=GPT大模型 2=BERT模型 3=传统模型',
```

### 7. 数据安全规范（医保平台特有）

**敏感字段处理：**
- 身份证号：加密存储，使用 `VARCHAR(128)`
- 医保卡号：加密存储，使用 `VARCHAR(128)`
- 手机号：脱敏显示，加密存储
- 医疗数据：根据敏感级别加密

**数据删除：**
- 禁止物理删除（DELETE）
- 必须使用逻辑删除（UPDATE is_deleted = 1）
- 重要数据需要备份

**访问控制：**
- 敏感表需要记录访问日志
- 查询敏感数据需要权限验证

### 8. 医保平台业务字段规范

**模型相关表：**
- `model_id` BIGINT - 模型ID
- `model_name` VARCHAR(64) - 模型名称
- `model_type` TINYINT - 模型类型
- `model_version` VARCHAR(32) - 模型版本
- `base_model_id` BIGINT - 基础模型ID
- `parameters` JSON - 模型参数（参数量、层数等）

**训练相关表：**
- `training_id` BIGINT - 训练任务ID
- `dataset_id` BIGINT - 数据集ID
- `training_status` TINYINT - 训练状态：1=待训练 2=训练中 3=已完成 4=失败
- `algorithm` VARCHAR(64) - 训练算法：full=全量微调 lora=LoRA qlora=QLoRA
- `training_progress` DECIMAL(5,2) - 训练进度百分比
- `loss_curve` JSON - 损失曲线数据

**部署相关表：**
- `deploy_id` BIGINT - 部署ID
- `endpoint_url` VARCHAR(255) - 服务端点URL
- `deploy_status` TINYINT - 部署状态：1=已部署 2=已下线 3=部署中
- `replica_count` INT - 副本数量
- `gpu_config` JSON - GPU配置信息

**评测相关表：**
- `evaluation_id` BIGINT - 评测ID
- `evaluation_type` TINYINT - 评测类型：1=自动化 2=人工
- `score` DECIMAL(5,2) - 评分
- `metrics` JSON - 评测指标（准确率、F1等）

## ✅ 设计检查清单

在创建新表时，必须检查：

- [ ] 表名符合 `t_{模块}_{功能}` 格式
- [ ] 包含6个通用字段（id、created_at、created_by、updated_at、updated_by、is_deleted）
- [ ] 字段名全小写且用下划线分隔
- [ ] 主键、外键、唯一字段都有索引
- [ ] 所有字段都有注释
- [ ] 表有明确的注释
- [ ] 敏感字段已加密
- [ ] 使用逻辑删除而非物理删除
- [ ] 状态字段有明确的枚举值注释
- [ ] JSON字段有结构说明

## 🚫 禁止事项

- ❌ 禁止使用保留字作为字段名（如：`order`, `group`, `key`）
- ❌ 禁止使用中文表名或字段名
- ❌ 禁止在表中使用枚举类型（使用 TINYINT + 注释）
- ❌ 禁止物理删除数据（使用逻辑删除）
- ❌ 禁止明文存储敏感数据
- ❌ 禁止在表中存储大文件（使用文件服务+URL）
