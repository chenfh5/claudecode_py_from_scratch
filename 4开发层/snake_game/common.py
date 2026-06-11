"""统一响应格式，贯穿全模块"""
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Result:
    """统一响应结构，所有接口返回此类型

    Attributes:
        code: 0=成功, 非0=错误码
        message: 描述信息
        data: 业务数据
    """
    code: int = 0
    message: str = "ok"
    data: Any = None

    @property
    def ok(self) -> bool:
        return self.code == 0

    @staticmethod
    def success(data: Any = None, message: str = "ok") -> "Result":
        return Result(code=0, message=message, data=data)

    @staticmethod
    def fail(code: int = 1, message: str = "error", data: Any = None) -> "Result":
        return Result(code=code, message=message, data=data)
