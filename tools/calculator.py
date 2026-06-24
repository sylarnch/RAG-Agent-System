# 导入类型提示所需的 Type
from typing import Type
# 导入 Python 的 math 模块，提供数学函数和常量
import math
# 导入 Pydantic 的 BaseModel（数据模型基类）和 Field（字段描述）
from pydantic import BaseModel, Field

# 导入项目统一的工具基类
from tools.base_tool import BaseTool


# 定义计算器工具的输入参数数据模型
class CalculatorInput(BaseModel):
    # expression 字段：数学表达式字符串，Field 提供示例描述供 LLM 参考
    expression: str = Field(description="A mathematical expression to evaluate, e.g. '2 + 3 * 4'")


# 定义计算器工具类，继承项目工具基类
class CalculatorTool(BaseTool):
    # 工具名称，Agent 内部使用这个名称来调用
    name: str = "calculator"
    # 工具描述，LLM 根据此描述决定何时调用计算器
    description: str = "Perform mathematical calculations. Input should be a valid mathematical expression like '2 + 3 * 4' or 'sqrt(16)'."
    # 关联输入参数的 Schema，LangChain 根据此 Schema 生成参数提示
    args_schema: Type[BaseModel] = CalculatorInput

    # 实现基类的抽象方法 execute，执行数学计算
    def execute(self, expression: str) -> str:
        # 构建安全的白名单命名空间，只包含 math 模块的公开函数和常量
        allowed_names = {
            k: v for k, v in math.__dict__.items() if not k.startswith("__")
        }
        # 补充添加常用的 Python 内置数学函数
        allowed_names.update({"abs": abs, "round": round, "max": max, "min": min})
        # 使用 try 捕获 eval 执行过程中的异常
        try:
            # 在受限命名空间中执行 eval 表达式
            # globals 中 __builtins__ 设为空字典，禁止访问危险内置函数
            # locals 只允许白名单中的数学函数
            result = eval(expression, {"__builtins__": {}}, allowed_names)
            # 将计算结果转为字符串返回
            return str(result)
        # 捕获 eval 相关的所有异常
        except Exception as e:
            # 返回错误信息，LLM 可以根据此信息修正表达式
            return f"Calculation error: {str(e)}"
