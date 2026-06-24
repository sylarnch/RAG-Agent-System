# 导入 ABC（抽象基类）和 abstractmethod（抽象方法装饰器）用于定义接口
from abc import ABC, abstractmethod
# 导入类型提示所需的 Any、Optional 和 Type
from typing import Any, Optional, Type
# 导入 LangChain 的工具基类，并重命名为 LangChainBaseTool 避免命名冲突
from langchain_core.tools import BaseTool as LangChainBaseTool
# 导入 Pydantic 的 BaseModel（数据模型基类）和 Field（字段描述）
from pydantic import BaseModel, Field


# 定义项目统一的工具基类，同时继承 LangChain 工具基类和 Python 抽象类
class BaseTool(LangChainBaseTool, ABC):
    # 工具的名称标识字符串
    name: str = ""
    # 工具的描述信息，LLM 根据此描述决定何时调用该工具
    description: str = ""

    # Pydantic 配置内部类
    class Config:
        # 允许字段使用任意类型的值
        arbitrary_types_allowed = True

    # 实现 LangChain BaseTool 要求的 _run 方法，委托给子类的 execute 实现
    def _run(self, *args, **kwargs) -> Any:
        # 直接调用子类实现的 execute 方法
        return self.execute(*args, **kwargs)

    # 定义抽象方法 execute，所有工具子类必须实现此方法
    @abstractmethod
    def execute(self, *args, **kwargs) -> Any:
        # 抽象方法，不实现具体逻辑，由子类覆盖
        pass
