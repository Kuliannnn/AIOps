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
