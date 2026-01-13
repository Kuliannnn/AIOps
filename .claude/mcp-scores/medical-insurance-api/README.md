# 医保API MCP服务器

## 功能说明
连接医保系统外部API，允许Claude Code查询医保数据、调用医保服务。

## 使用场景
- 查询医保政策信息
- 获取医保报销规则
- 验证医保卡号
- 查询医保定点机构

## 配置示例

```json
{
  "mcpServers": {
    "medical-insurance-api": {
      "command": "node",
      "args": ["dist/index.js"],
      "env": {
        "MEDICAL_API_BASE_URL": "https://api.medical-insurance.gov.cn",
        "MEDICAL_API_KEY": "your-api-key-here",
        "MEDICAL_API_CERT": "/path/to/certificate.pem"
      }
    }
  }
}
```

## 可用工具

### 1. query_policy
查询医保政策信息

**参数：**
- policy_type: 政策类型（门诊/住院/药品）
- region: 地区代码

**返回：** 政策详情、报销比例、起付线等

### 2. verify_card
验证医保卡号

**参数：**
- card_number: 医保卡号
- id_card: 身份证号

**返回：** 验证结果、卡状态

### 3. get_hospitals
查询医保定点机构

**参数：**
- region: 地区
- hospital_level: 医院等级
- hospital_type: 医院类型

**返回：** 医院列表、地址、联系方式

### 4. calculate_reimbursement
计算医保报销金额

**参数：**
- medical_expense: 医疗费用
- policy_type: 政策类型
- region: 地区

**返回：** 报销金额、自付金额

## 安全注意事项
- 所有API调用需要加密
- 敏感数据需要脱敏
- 记录所有API调用日志
- 实现访问频率限制

## 实现参考

```javascript
// MCP服务器实现示例
class MedicalInsuranceAPI {
  async query_policy(params) {
    const response = await fetch(
      `${process.env.MEDICAL_API_BASE_URL}/policies/query`,
      {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${process.env.MEDICAL_API_KEY}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(params)
      }
    );
    return response.json();
  }
}
```

## 测试
```bash
# 测试医保政策查询
curl -X POST http://localhost:3000/tools/query_policy \
  -H "Content-Type: application/json" \
  -d '{"policy_type": "outpatient", "region": "320102"}'
```

## 相关文档
- 医保API官方文档
- 安全开发规范
