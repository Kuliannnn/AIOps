#!/bin/bash

# 启用数据脱敏功能

echo "=========================================="
echo "V1.1 安全增强 - 数据脱敏"
echo "=========================================="

GREEN='\033[0;32m'
NC='\033[0m'

BACKEND_DIR="/Users/raochiyue/Documents/codes/internship/医保平台/backend"

echo ""
echo "🔧 创建数据脱敏工具..."

cat > "$BACKEND_DIR/app/utils/data_masking.py" << 'EOF'
"""数据脱敏工具"""

import re
from typing import Any, Dict

class DataMasker:
    """数据脱敏工具类"""

    @staticmethod
    def mask_email(email: str) -> str:
        """脱敏邮箱地址"""
        if not email:
            return email
        try:
            username, domain = email.split('@')
            if len(username) <= 2:
                masked_username = '*' * len(username)
            else:
                masked_username = username[0] + '*' * (len(username) - 2) + username[-1]
            return f"{masked_username}@{domain}"
        except:
            return email

    @staticmethod
    def mask_phone(phone: str) -> str:
        """脱敏手机号"""
        if not phone:
            return phone
        if len(phone) == 11:
            return phone[:3] + '****' + phone[7:]
        return phone

    @staticmethod
    def mask_id_card(id_card: str) -> str:
        """脱敏身份证号"""
        if not id_card:
            return id_card
        if len(id_card) == 18:
            return id_card[:6] + '********' + id_card[14:]
        elif len(id_card) == 15:
            return id_card[:6] + '*******' + id_card[13:]
        return id_card

    @staticmethod
    def mask_name(name: str) -> str:
        """脱敏姓名"""
        if not name:
            return name
        if len(name) == 2:
            return name[0] + '*'
        elif len(name) > 2:
            return name[0] + '*' * (len(name) - 2) + name[-1]
        return name

    @staticmethod
    def mask_bank_card(card: str) -> str:
        """脱敏银行卡号"""
        if not card:
            return card
        card_clean = re.sub(r'\s', '', card)
        if len(card_clean) > 10:
            return card_clean[:4] + '*' * (len(card_clean) - 8) + card_clean[-4:]
        return card

    @staticmethod
    def mask_sensitive_field(field_name: str, value: Any) -> Any:
        """根据字段名自动脱敏"""
        if not value or not isinstance(value, str):
            return value

        field_lower = field_name.lower()

        # 邮箱
        if 'email' in field_lower or 'mail' in field_lower:
            return DataMasker.mask_email(value)

        # 手机号
        if 'phone' in field_lower or 'mobile' in field_lower or 'tel' in field_lower:
            return DataMasker.mask_phone(value)

        # 身份证
        if 'id_card' in field_lower or 'idcard' in field_lower or 'identity' in field_lower:
            return DataMasker.mask_id_card(value)

        # 姓名
        if 'name' in field_lower and 'user' not in field_lower:
            return DataMasker.mask_name(value)

        # 银行卡
        if 'bank' in field_lower and 'card' in field_lower:
            return DataMasker.mask_bank_card(value)

        return value

    @staticmethod
    def mask_dict(data: Dict[str, Any], sensitive_fields: list = None) -> Dict[str, Any]:
        """脱敏字典中的敏感字段"""
        if sensitive_fields is None:
            # 默认敏感字段列表
            sensitive_fields = [
                'email', 'phone', 'mobile', 'telephone',
                'id_card', 'idcard', 'identity_card',
                'real_name', 'id_number',
                'bank_card', 'bank_account'
            ]

        masked = {}
        for key, value in data.items():
            if any(field in key.lower() for field in sensitive_fields):
                masked[key] = DataMasker.mask_sensitive_field(key, value)
            else:
                masked[key] = value
        return masked

    @staticmethod
    def mask_model_dict(model_data: Dict[str, Any]) -> Dict[str, Any]:
        """脱敏模型数据"""
        # 模型数据中通常不包含敏感个人信息
        # 这里作为示例，可以针对特定字段进行脱敏
        return model_data


# 使用示例
if __name__ == "__main__":
    # 测试脱敏功能
    print("测试数据脱敏:")
    print(f"邮箱: {DataMasker.mask_email('zhangsan@example.com')}")
    print(f"手机: {DataMasker.mask_phone('13812345678')}")
    print(f"身份证: {DataMasker.mask_id_card('110101199001011234')}")
    print(f"姓名: {DataMasker.mask_name('张三')}")
    print(f"银行卡: {DataMasker.mask_bank_card('6222021234567890123')}")

    # 测试字典脱敏
    data = {
        'username': 'zhangsan',
        'email': 'zhangsan@example.com',
        'phone': '13812345678',
        'id_card': '110101199001011234',
        'age': 30
    }
    print(f"\n原始数据: {data}")
    print(f"脱敏后: {DataMasker.mask_dict(data)}")
EOF

echo -e "${GREEN}✓ 数据脱敏工具已创建${NC}"

echo ""
echo "🔧 创建脱敏装饰器..."

cat > "$BACKEND_DIR/app/utils/response_masking.py" << 'EOF'
"""响应数据脱敏装饰器"""

from functools import wraps
from typing import Callable
from fastapi import Response
from app.utils.data_masking import DataMasker

def mask_sensitive_data(func: Callable):
    """脱敏响应数据装饰器"""

    @wraps(func)
    async def wrapper(*args, **kwargs):
        result = await func(*args, **kwargs)

        # 如果是字典类型，进行脱敏
        if isinstance(result, dict):
            # 脱敏用户信息
            if 'user_info' in result:
                result['user_info'] = DataMasker.mask_dict(result['user_info'])

            # 脱敏其他敏感字段
            result = DataMasker.mask_dict(result)

        return result

    return wrapper
EOF

echo -e "${GREEN}✓ 响应脱敏装饰器已创建${NC}"

echo ""
echo "🧪 测试脱敏功能..."

cd "$BACKEND_DIR"
source venv/bin/activate
python3 -c "
from app.utils.data_masking import DataMasker
print('邮箱:', DataMasker.mask_email('test@example.com'))
print('手机:', DataMasker.mask_phone('13812345678'))
print('身份证:', DataMasker.mask_id_card('110101199001011234'))
print('姓名:', DataMasker.mask_name('张三'))
"

echo ""
echo "=========================================="
echo -e "${GREEN}✅ 数据脱敏功能配置完成！${NC}"
echo "=========================================="
echo ""
echo "已创建："
echo "  ✓ 数据脱敏工具类 (app/utils/data_masking.py)"
echo "  ✓ 响应脱敏装饰器 (app/utils/response_masking.py)"
echo ""
echo "使用方法："
echo "  from app.utils.data_masking import DataMasker"
echo "  from app.utils.response_masking import mask_sensitive_data"
echo ""
echo "  # 在API响应中使用"
echo "  @mask_sensitive_data"
echo "  async def get_user(user_id: int):"
echo "      return user_data"
echo ""
