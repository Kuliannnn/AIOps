# 医保平台安全开发规范

## 🎯 规则目的
确保医保平台在开发过程中符合国家数据安全与隐私保护相关规定，保障医保数据的机密性、完整性与可用性。

## 📋 核心安全规范

### 1. 数据安全规范

#### 1.1 敏感数据分类

**高度敏感数据（Level 3）：**
- 身份证号
- 医保卡号
- 医疗诊断记录
- 用药记录
- 手术记录

**中度敏感数据（Level 2）：**
- 手机号
- 地址信息
- 医院名称
- 医生信息
- 费用信息

**低度敏感数据（Level 1）：**
- 用户昵称
- 统计数据
- 模型名称
- 系统配置

#### 1.2 数据加密规范

**存储加密：**
```sql
-- 身份证号使用 AES-256 加密存储
id_card VARCHAR(128) COMMENT '身份证号（加密）'

-- 医保卡号加密
medical_card VARCHAR(128) COMMENT '医保卡号（加密）'

-- 手机号加密
phone VARCHAR(128) COMMENT '手机号（加密）'
```

**传输加密：**
- 所有API必须使用 HTTPS（TLS 1.2+）
- 禁止使用 HTTP 协议
- 敏感数据传输端到端加密

**密钥管理：**
- 加密密钥不能硬编码在代码中
- 使用环境变量或密钥管理服务
- 密钥定期轮换（至少每6个月一次）
- 不同环境使用不同密钥

#### 1.3 数据脱敏规范

**展示层脱敏规则：**
```javascript
// 身份证号脱敏：保留前6位和后4位
// 320102199001011234 -> 320102********1234
function maskIdCard(idCard) {
  return idCard.replace(/^(.{6})(.*)(.{4})$/, '$1********$3');
}

// 手机号脱敏：保留前3位和后4位
// 13812345678 -> 138****5678
function maskPhone(phone) {
  return phone.replace(/^(.{3})(.*)(.{4})$/, '$1****$3');
}

// 医保卡号脱敏
function maskMedicalCard(card) {
  return card.replace(/^(.{4})(.*)(.{4})$/, '$1********$3');
}
```

**日志脱敏：**
- 日志中不能出现明文敏感信息
- 必须使用脱敏后的数据记录日志
- 错误堆栈中过滤敏感参数

### 2. 认证与授权规范

#### 2.1 身份认证

**JWT Token 规范：**
```json
{
  "user_id": 12345,
  "username": "zhang_san",
  "role": "doctor",
  "permissions": ["model:read", "model:write"],
  "exp": 1704067200,
  "iat": 1703980800
}
```

**Token 安全：**
- Token 有效期不超过 2 小时
- Refresh Token 有效期不超过 7 天
- Token 必须签名（使用 RS256 算法）
- Token 存储在 HttpOnly Cookie 中

**密码安全：**
```javascript
// 密码复杂度要求
{
  minLength: 8,           // 最少8位
  requireUppercase: true,  // 必须包含大写字母
  requireLowercase: true,  // 必须包含小写字母
  requireNumbers: true,    // 必须包含数字
  requireSpecialChar: true // 必须包含特殊字符
}

// 密码存储：使用 bcrypt 加密
// 生成盐值并加密
const hashedPassword = await bcrypt.hash(password, 10);
```

#### 2.2 权限控制

**RBAC 权限模型：**
```
用户 (User)
  ├── 角色 (Role)
  │    ├── 管理员 (admin)
  │    ├── 医生 (doctor)
  │    ├── 研究员 (researcher)
  │    └── 访客 (viewer)
  └── 权限 (Permission)
       ├── model:read       # 查看模型
       ├── model:write      # 创建/编辑模型
       ├── model:delete     # 删除模型
       ├── training:execute # 执行训练
       ├── deployment:manage # 管理部署
       └── data:access      # 访问敏感数据
```

**权限检查中间件：**
```javascript
// 检查用户是否有权限
async function checkPermission(requiredPermission) {
  return (req, res, next) => {
    const user = req.user;
    if (!user.permissions.includes(requiredPermission)) {
      return res.status(403).json({
        code: 403,
        message: '无权限访问此资源'
      });
    }
    next();
  };
}

// 使用示例
router.post('/api/v1/models',
  authenticate,
  checkPermission('model:write'),
  createModel
);
```

**数据权限隔离：**
- 普通用户只能访问自己创建的数据
- 管理员可以访问所有数据
- 医疗数据必须按机构/科室隔离

### 3. API 安全规范

#### 3.1 输入验证

**参数校验：**
```javascript
// 使用 Joi 或 Yup 进行参数验证
const schema = Joi.object({
  model_name: Joi.string().min(1).max(64).required(),
  model_type: Joi.number().integer().min(1).max(3).required(),
  description: Joi.string().max(500).optional()
});

// 在 Controller 中验证
const { error } = schema.validate(req.body);
if (error) {
  return res.status(400).json({
    code: 400,
    message: '参数验证失败',
    errors: error.details
  });
}
```

**SQL 注入防护：**
```javascript
// ❌ 禁止：直接拼接SQL
const sql = `SELECT * FROM t_user WHERE name = '${userName}'`;

// ✅ 正确：使用参数化查询
const sql = 'SELECT * FROM t_user WHERE name = ?';
db.query(sql, [userName]);

// ✅ 正确：使用 ORM
const user = await User.findOne({ where: { name: userName } });
```

**XSS 防护：**
- 前端输出必须转义 HTML 特殊字符
- 使用 CSP (Content Security Policy)
- 设置 HTTP Header：`X-XSS-Protection: 1; mode=block`

#### 3.2 限流与防爬

**API 限流策略：**
```javascript
// 使用 redis 实现限流
const rateLimit = {
  windowMs: 60 * 1000,  // 1分钟
  max: 100,             // 最多100次请求
  message: '请求过于频繁，请稍后再试'
};

// 不同接口不同限流
loginApi: { max: 5, windowMs: 60 * 1000 },      // 登录接口：5次/分钟
uploadApi: { max: 10, windowMs: 60 * 1000 },    // 上传接口：10次/分钟
queryApi: { max: 100, windowMs: 60 * 1000 }     // 查询接口：100次/分钟
```

**防爬虫措施：**
- 添加验证码（登录、注册、敏感操作）
- 检测 User-Agent
- 记录异常请求行为
- IP 黑名单机制

### 4. 审计日志规范

#### 4.1 日志记录内容

**必须记录的操作：**
- 用户登录/登出
- 数据创建/修改/删除
- 敏感数据查询
- 权限变更
- 模型训练/部署
- 文件上传/下载

**日志格式：**
```json
{
  "timestamp": "2024-01-01T12:00:00Z",
  "user_id": 12345,
  "username": "zhang_san",
  "action": "model.delete",
  "resource": "model",
  "resource_id": 100,
  "ip": "192.168.1.100",
  "user_agent": "Mozilla/5.0...",
  "result": "success",
  "details": {
    "model_name": "医保BERT模型"
  }
}
```

#### 4.2 日志存储与保护

- 日志必须存储在独立的日志服务器
- 日志保留时间至少 6 个月
- 日志文件必须加密存储
- 日志访问需要权限控制
- 定期备份日志文件

### 5. 模型安全规范

#### 5.1 模型文件安全

**模型存储：**
- 模型文件加密存储
- 模型访问权限控制
- 模型版本管理
- 模型备份机制

**模型部署安全：**
- 模型部署前进行安全扫描
- 模型运行在隔离环境
- 限制模型访问外部网络
- 监控模型异常行为

#### 5.2 数据集安全

**训练数据安全：**
- 敏感数据不能用于训练
- 训练数据必须脱敏
- 数据集访问权限控制
- 数据集使用记录审计

### 6. 网络安全规范

**HTTPS 配置：**
```nginx
server {
    listen 443 ssl http2;
    server_name api.medical-ai.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
}
```

**安全 HTTP Headers：**
```
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Strict-Transport-Security: max-age=31536000; includeSubDomains
Content-Security-Policy: default-src 'self'
```

**防火墙规则：**
- 只开放必要端口（80, 443）
- 限制数据库访问 IP
- 禁止直接访问内部服务
- 配置 IP 白名单

### 7. 开发安全检查清单

在开发新功能时，必须检查：

**数据安全：**
- [ ] 敏感数据已加密存储
- [ ] 敏感数据已脱敏展示
- [ ] 数据传输使用 HTTPS
- [ ] 数据库访问使用参数化查询

**认证授权：**
- [ ] 所有 API 都有认证检查
- [ ] 敏感操作有权限验证
- [ ] 密码符合复杂度要求
- [ ] Token 有过期机制

**输入验证：**
- [ ] 所有输入参数都已验证
- [ ] 防止 SQL 注入
- [ ] 防止 XSS 攻击
- [ ] 防止 CSRF 攻击

**日志审计：**
- [ ] 重要操作都有日志记录
- [ ] 日志包含用户身份信息
- [ ] 日志不包含敏感信息
- [ ] 日志存储安全

**错误处理：**
- [ ] 错误信息不暴露系统细节
- [ ] 异常情况有友好提示
- [ ] 异常情况有日志记录

### 8. 禁止事项

**绝对禁止：**
- ❌ 禁止明文存储敏感数据
- ❌ 禁止在代码中硬编码密钥
- ❌ 禁止在没有权限的情况下访问数据
- ❌ 禁止将敏感数据记录到日志
- ❌ 禁止使用不安全的 HTTP 方法
- ❌ 禁止直接拼接 SQL 语句
- ❌ 禁止在错误信息中暴露系统信息
- ❌ 禁止绕过权限检查
- ❌ 禁止将敏感数据传递给第三方服务
- ❌ 禁止在生产环境打印调试信息

### 9. 安全事件响应

**安全事件类型：**
- 数据泄露
- 未授权访问
- 恶意攻击
- 系统入侵

**响应流程：**
1. 发现并确认安全事件
2. 立即隔离受影响的系统
3. 评估影响范围
4. 通知相关人员和管理层
5. 采取补救措施
6. 恢复系统运行
7. 总结经验教训
8. 更新安全策略

### 10. 合规性要求

**国家法规：**
- 《中华人民共和国数据安全法》
- 《中华人民共和国个人信息保护法》
- 《网络安全法》
- 《医疗保障基金使用监督管理条例》

**行业标准：**
- GB/T 22239-2019《信息安全技术 网络安全等级保护基本要求》
- GB/T 25069-2010《信息安全技术 术语》

**合规检查：**
- 每季度进行一次安全审计
- 每年进行一次渗透测试
- 定期进行安全培训
- 建立安全应急响应机制
