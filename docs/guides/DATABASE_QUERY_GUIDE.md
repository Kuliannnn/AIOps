# 数据库查询指南

**更新时间**: 2026-01-04

---

## 📊 数据库概览

### 数据库信息
- **数据库名**: `medical_ai`
- **字符集**: `utf8mb4`
- **用户**: `root`

### 数据表

| 表名 | 说明 | 记录数 |
|------|------|--------|
| `t_model_info` | 模型信息表 | 3条 |
| `t_dataset` | 数据集表 | 7条 |
| `t_training_task` | 训练任务表 | 4条 |
| `t_evaluation_task` | 评估任务表 | 3条 |
| `t_model_deployment` | 模型部署表 | 4条 |

---

## 🔍 查看数据的方法

### 方法1：命令行查看（最简单）

#### 查看所有表
```bash
mysql -u root medical_ai --default-character-set=utf8mb4 -e "SHOW TABLES;"
```

#### 查看模型列表
```bash
mysql -u root medical_ai --default-character-set=utf8mb4 << 'EOF'
SELECT id, model_name, model_type, model_version, created_at
FROM t_model_info
WHERE is_deleted = 0
ORDER BY id DESC;
EOF
```

#### 查看数据集列表
```bash
mysql -u root medical_ai --default-character-set=utf8mb4 << 'EOF'
SELECT id, dataset_name, dataset_type, data_size, tags
FROM t_dataset
WHERE is_deleted = 0
ORDER BY id DESC;
EOF
```

#### 查看训练任务
```bash
mysql -u root medical_ai --default-character-set=utf8mb4 << 'EOF'
SELECT id, task_name, training_status, training_progress, final_loss
FROM t_training_task
WHERE is_deleted = 0
ORDER BY id DESC;
EOF
```

#### 查看评估任务
```bash
mysql -u root medical_ai --default-character-set=utf8mb4 << 'EOF'
SELECT id, task_name, evaluation_status, overall_score, created_at
FROM t_evaluation_task
WHERE is_deleted = 0
ORDER BY id DESC;
EOF
```

#### 查看模型部署
```bash
mysql -u root medical_ai --default-character-set=utf8mb4 << 'EOF'
SELECT id, deployment_name, deploy_status, endpoint_url, created_at
FROM t_model_deployment
WHERE is_deleted = 0
ORDER BY id DESC;
EOF
```

---

### 方法2：使用API查看（推荐）

#### 1. 获取Token
```bash
# 登录获取token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

#### 2. 查看模型列表
```bash
# 设置token（替换为实际的token）
export TOKEN="your_token_here"

# 查看模型
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/models | python3 -m json.tool
```

#### 3. 查看数据集
```bash
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/datasets | python3 -m json.tool
```

#### 4. 查看训练任务
```bash
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/training | python3 -m json.tool
```

#### 5. 查看评估任务
```bash
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/evaluation | python3 -m json.tool
```

#### 6. 查看部署记录
```bash
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/deployment | python3 -m json.tool
```

---

### 方法3：前端界面查看（最直观）

#### 访问地址
- **模型管理**: http://localhost:3000/model
- **数据集管理**: http://localhost:3000/dataset
- **训练任务**: http://localhost:3000/training
- **评估任务**: http://localhost:3000/evaluation
- **模型部署**: http://localhost:3000/deployment

#### 操作步骤
1. 打开浏览器访问 `http://localhost:3000`
2. 登录（用户名：`admin`，密码：`admin123`）
3. 点击左侧菜单进入对应功能页面
4. 可以查看所有数据列表
5. 支持创建、删除、刷新等操作

---

### 方法4：使用数据库管理工具

#### 推荐工具

**1. MySQL Workbench**（官方，功能强大）
- 下载：https://dev.mysql.com/downloads/workbench/
- 连接信息：
  - Host: `localhost`
  - Port: `3306`
  - Username: `root`
  - Password: （空）
  - Database: `medical_ai`

**2. DBeaver**（免费，跨平台）
- 下载：https://dbeaver.io/download/
- 支持多种数据库
- 界面友好

**3. phpMyAdmin**（Web界面）
- 需要额外安装
- 通过浏览器访问
- 适合不熟悉命令行的用户

**4. TablePlus**（Mac，美观）
- 下载：https://tableplus.com/
- 支持多种数据库
- 界面简洁美观

---

## 📋 当前数据统计

### 最新数据（2026-01-04）

#### 模型信息
```
ID=6: 测试模型 (v9.9.9)
ID=5: test (v1.0.0)
ID=3: 边界测试模型 (v99.0.0)
```

#### 数据集信息
```
ID=9: API测试数据集 (9,999条)
ID=8: 医保政策分类测试集V2 (12,000条)
ID=7: 临床病历问答数据集 (8,000条)
ID=6: 医保政策文本大模型训练集2024 (50,000条)
ID=3: 医保政策测试集 (5,000条)
ID=2: 医疗问答验证集 (2,000条)
ID=1: 医保文本训练集 (10,000条)

总计: 7个数据集，96,999条数据
```

#### 训练任务
```
ID=11: 医保GPT模型训练-第1期 (已完成 100%)
ID=9: test (待训练 0%)
ID=5: test (待训练 0%)
ID=4: test (待训练 0%)
```

#### 评估任务
```
ID=3: 测试 (评估中)
ID=2: 模型5的评估测试 (评估中)
ID=1: 医保模型评估测试 (评估中)
```

#### 模型部署
```
ID=4: test (运行中)
ID=3: test (运行中)
ID=2: test (运行中)
ID=1: test (运行中)
```

---

## 💡 常用查询命令

### 统计查询

#### 查看各表记录数
```sql
SELECT '模型' as table_name, COUNT(*) as count FROM t_model_info WHERE is_deleted = 0
UNION ALL
SELECT '数据集', COUNT(*) FROM t_dataset WHERE is_deleted = 0
UNION ALL
SELECT '训练任务', COUNT(*) FROM t_training_task WHERE is_deleted = 0
UNION ALL
SELECT '评估任务', COUNT(*) FROM t_evaluation_task WHERE is_deleted = 0
UNION ALL
SELECT '模型部署', COUNT(*) FROM t_model_deployment WHERE is_deleted = 0;
```

#### 按状态统计训练任务
```sql
SELECT
  CASE training_status
    WHEN 1 THEN '待训练'
    WHEN 2 THEN '训练中'
    WHEN 3 THEN '已完成'
    WHEN 4 THEN '失败'
    WHEN 5 THEN '已取消'
  END as status,
  COUNT(*) as count
FROM t_training_task
WHERE is_deleted = 0
GROUP BY training_status;
```

#### 按类型统计数据集
```sql
SELECT
  CASE dataset_type
    WHEN 1 THEN '训练集'
    WHEN 2 THEN '验证集'
    WHEN 3 THEN '测试集'
  END as type,
  COUNT(*) as count,
  SUM(data_size) as total_size
FROM t_dataset
WHERE is_deleted = 0
GROUP BY dataset_type;
```

### 详细查询

#### 查看最近的10条训练任务
```sql
SELECT
  id,
  task_name,
  model_id,
  dataset_id,
  training_status,
  training_progress,
  final_loss,
  created_at
FROM t_training_task
WHERE is_deleted = 0
ORDER BY created_at DESC
LIMIT 10;
```

#### 查看所有活跃的部署
```sql
SELECT
  id,
  deployment_name,
  model_id,
  deploy_status,
  endpoint_url,
  created_at
FROM t_model_deployment
WHERE is_deleted = 0 AND deploy_status = 2
ORDER BY created_at DESC;
```

---

## 🛠️ 数据维护命令

### 清理测试数据

#### 删除所有测试训练任务
```sql
-- 软删除
UPDATE t_training_task SET is_deleted = 1 WHERE task_name LIKE 'test%';

-- 硬删除（谨慎使用）
DELETE FROM t_training_task WHERE task_name LIKE 'test%';
```

#### 重置任务状态
```sql
-- 重置所有训练任务状态
UPDATE t_training_task
SET training_status = 1, training_progress = 0
WHERE is_deleted = 0;
```

### 数据备份

#### 导出整个数据库
```bash
mysqldump -u root medical_ai > backup_$(date +%Y%m%d).sql
```

#### 导出单个表
```bash
mysqldump -u root medical_ai t_model_info > model_backup.sql
```

#### 导入数据
```bash
mysql -u root medical_ai < backup_20260104.sql
```

---

## 📱 实时监控

### 监控数据库连接
```bash
mysql -u root -e "SHOW PROCESSLIST;"
```

### 查看数据库大小
```bash
mysql -u root -e "
SELECT
  table_schema AS 'Database',
  ROUND(SUM(data_length + index_length) / 1024 / 1024, 2) AS 'Size (MB)'
FROM information_schema.tables
WHERE table_schema = 'medical_ai'
GROUP BY table_schema;
"
```

### 查看表大小
```bash
mysql -u root medical_ai -e "
SELECT
  table_name AS 'Table',
  table_rows AS 'Rows',
  ROUND(((data_length + index_length) / 1024 / 1024), 2) AS 'Size (MB)'
FROM information_schema.TABLES
WHERE table_schema = 'medical_ai'
ORDER BY (data_length + index_length) DESC;
"
```

---

## 🎯 快速参考

### 一键查看所有数据
```bash
mysql -u root medical_ai --default-character-set=utf8mb4 << 'EOF'
SELECT '=== 模型列表 ===' as '';
SELECT id, model_name, model_version FROM t_model_info WHERE is_deleted = 0;

SELECT '=== 数据集列表 ===' as '';
SELECT id, dataset_name, data_size FROM t_dataset WHERE is_deleted = 0;

SELECT '=== 训练任务 ===' as '';
SELECT id, task_name, training_status FROM t_training_task WHERE is_deleted = 0;

SELECT '=== 评估任务 ===' as '';
SELECT id, task_name, evaluation_status FROM t_evaluation_task WHERE is_deleted = 0;

SELECT '=== 模型部署 ===' as '';
SELECT id, deployment_name, deploy_status FROM t_model_deployment WHERE is_deleted = 0;
EOF
```

### Python脚本查看
```python
import pymysql

conn = pymysql.connect(host='localhost', user='root', database='medical_ai', charset='utf8mb4')
cursor = conn.cursor()

# 查看模型
cursor.execute("SELECT id, model_name FROM t_model_info WHERE is_deleted = 0")
print("模型列表:")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]}")

cursor.close()
conn.close()
```

---

**最后更新**: 2026-01-04
**维护**: Claude Code
