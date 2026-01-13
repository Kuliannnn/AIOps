"""
敏感字段配置
定义哪些字段需要加密和脱敏
"""

# 需要加密存储的用户敏感字段
USER_SENSITIVE_FIELDS = [
    'id_card',        # 身份证号
    'medical_card',   # 医保卡号
    'phone',          # 手机号
    'address',        # 家庭住址
]

# 可选加密的隐私字段
OPTIONAL_SENSITIVE_FIELDS = [
    'email',          # 邮箱
    'real_name',      # 真实姓名
]

# 数据集文件中的敏感字段(如果有患者信息)
DATASET_SENSITIVE_FIELDS = [
    'patient_id',     # 患者ID
    'patient_name',   # 患者姓名
    'id_card',        # 身份证号
    'phone',          # 联系电话
]

# 日志中的敏感字段(需要脱敏,不加密)
LOG_SENSITIVE_FIELDS = USER_SENSITIVE_FIELDS + [
    'password',
    'token',
    'secret_key',
    'api_key',
]

# 加密字段长度配置
# 加密后长度约为明文的1.3-1.5倍,Base64编码后固定格式
ENCRYPTED_FIELD_LENGTHS = {
    'id_card': 255,      # 原始18位 -> 加密后88字符
    'medical_card': 255, # 医保卡号较长
    'phone': 255,       # 原始11位 -> 加密后88字符
    'email': 255,       # 邮箱地址
    'address': 500,     # 地址可能较长
}
