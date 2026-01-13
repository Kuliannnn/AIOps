---
name: review-security-compliance
description: "审查医保平台代码的安全性和合规性。当用户请求安全审查时触发。"
---

# 安全合规性审查

## 任务描述
审查医保平台代码的安全性，检查是否符合数据安全、隐私保护、访问控制等合规要求，提供安全改进建议。

## 输入参数

| 参数名 | 类型 | 必需 | 说明 |
|--------|------|------|------|
| 代码文件路径 | 字符串 | 是 | 需要审查的代码文件或目录 |

## 审查维度

### 1. 数据安全检查
- [ ] 敏感数据是否加密存储
- [ ] 敏感数据是否脱敏展示
- [ ] 数据传输是否使用HTTPS
- [ ] 密码是否符合复杂度要求
- [ ] 是否有SQL注入风险

### 2. 认证授权检查
- [ ] API是否有认证检查
- [ ] 敏感操作是否有权限验证
- [ ] Token是否有过期机制
- [ ] 是否有会话管理
- [ ] 是否实现了RBAC

### 3. 输入验证检查
- [ ] 是否验证所有输入参数
- [ ] 是否防止XSS攻击
- [ ] 是否防止CSRF攻击
- [ ] 文件上传是否有安全检查
- [ ] 是否有参数类型验证

### 4. 日志审计检查
- [ ] 重要操作是否有日志记录
- [ ] 日志是否包含敏感信息
- [ ] 日志是否安全存储
- [ ] 异常是否有记录

### 5. 医保数据特殊检查
- [ ] 医保数据是否加密
- [ ] 医疗记录是否脱敏
- [ ] 是否有数据访问控制
- [ ] 是否符合国家法规

## 输出格式

### 安全审查报告

```markdown
# 安全合规性审查报告

## 审查概览

**审查时间：** 2024-01-01
**审查文件：** `app/api/models.py`
**审查结果：** 发现 5 个安全问题

---

## 发现的问题

### 🔴 严重问题（2个）

#### 1. 敏感数据明文存储
**位置：** `app/models/user.py:15`
**问题描述：** 身份证号使用明文存储，没有加密
**风险等级：** 高
**修复建议：**
```python
# ❌ 错误：明文存储
id_card = Column(String(18))

# ✅ 正确：加密存储
from cryptography.fernet import Fernet

def set_id_card(self, value):
    cipher = Fernet(ENCRYPTION_KEY)
    self._id_card_encrypted = cipher.encrypt(value.encode())

def get_id_card(self):
    cipher = Fernet(ENCRYPTION_KEY)
    return cipher.decrypt(self._id_card_encrypted).decode()
```
**参考规范：** [安全开发规范](../../.claude/rules/security_rule.md#1-数据安全规范)

---

#### 2. SQL注入风险
**位置：** `app/api/models.py:45`
**问题描述：** 直接拼接SQL字符串，存在SQL注入风险
**风险等级：** 高
**修复建议：**
```python
# ❌ 错误：直接拼接
sql = f"SELECT * FROM t_model WHERE name = '{model_name}'"

# ✅ 正确：使用参数化查询
sql = "SELECT * FROM t_model WHERE name = %s"
cursor.execute(sql, (model_name,))
```
---

### 🟡 中等风险（2个）

#### 3. 缺少权限验证
**位置：** `app/api/models.py:78`
**问题描述：** 删除模型接口没有权限检查
**风险等级：** 中
**修复建议：**
```python
# 添加权限装饰器
@require_permission('model:delete')
def delete_model(model_id: int):
    # 删除逻辑
    pass
```
---

#### 4. 日志包含敏感信息
**位置：** `app/services/auth.py:23`
**问题描述：** 日志中记录了明文密码
**风险等级：** 中
**修复建议：**
```python
# ❌ 错误
logger.info(f"用户登录: {username}, 密码: {password}")

# ✅ 正确
logger.info(f"用户登录: {username}")
```
---

### 🟢 低风险（1个）

#### 5. 错误信息暴露系统细节
**位置：** `app/api/models.py:102`
**问题描述：** 错误响应包含完整的堆栈信息
**风险等级：** 低
**修复建议：**
```python
# ❌ 错误
return {"error": str(e), "traceback": traceback.format_exc()}

# ✅ 正确
logger.error("模型创建失败", exc_info=True)
return {"error": "模型创建失败，请联系管理员"}
```
---

## 合规性检查

### ✅ 符合的规范
- [x] 使用HTTPS传输
- [x] 密码使用bcrypt加密
- [x] 实现了RBAC权限模型

### ❌ 不符合的规范
- [ ] 敏感数据加密（身份证号明文）
- [ ] 数据脱敏展示
- [ ] 日志审计（缺少关键操作日志）

---

## 修复优先级

### P0（立即修复）
1. 身份证号加密存储
2. SQL注入修复

### P1（本周内修复）
3. 添加权限验证
4. 清理敏感日志

### P2（下次迭代修复）
5. 改进错误信息

---

## 改进建议

### 安全加固
1. 启用API限流（防止暴力破解）
2. 添加验证码（登录、注册）
3. 实施IP白名单
4. 定期安全审计

### 合规建议
1. 定期进行渗透测试
2. 建立安全事件响应机制
3. 员工安全培训
4. 数据保护影响评估

---

## 附件
- 修复后的代码示例
- 安全测试用例
- 合规检查清单
```

## 自动化检查项

### SQL注入检测
```python
# 检测模式
patterns = [
    r'f["\']SELECT.*\{.*\}',  # f-string拼接
    r'execute\(["\'].*\+',    # 字符串拼接
    r'query\(["\'].*\+'       # 查询拼接
]
```

### XSS检测
```typescript
// 检测模式
const patterns = [
    /dangerouslySetInnerHTML/,  // 直接渲染HTML
    /innerHTML\s*=/             // 直接设置HTML
];
```

### 硬编码密钥检测
```python
# 检测模式
patterns = [
    r'password\s*=\s*["\'][^"\']+["\']',  # 硬编码密码
    r'api_key\s*=\s*["\'][^"\']+["\']',   # 硬编码API密钥
    r'secret\s*=\s*["\'][^"\']+["\']',    # 硬编码密钥
]
```

## 使用示例

**用户输入：**
```
审查 modelService.ts 的安全性
```

**或：**
```
对整个backend目录进行安全审查
```

**输出：**
完整的安全审查报告，包括：
- 发现的安全问题
- 风险等级评估
- 修复建议和代码示例
- 合规性检查结果

## 相关规范
- [安全开发规范](../../.claude/rules/security_rule.md)
- [数据库设计规范](../../.claude/rules/database_rule.md)
- [API设计规范](../../.claude/rules/api_naming_rule.md)
