# 导入类型提示所需的 Type
from typing import Type
# 导入 Pydantic 的 BaseModel（数据模型基类）和 Field（字段描述）
from pydantic import BaseModel, Field

# 导入项目统一的工具基类
from tools.base_tool import BaseTool


# 定义文件读取工具的输入参数数据模型
class FileReadInput(BaseModel):
    # file_path 字段：要读取的文件路径，Field 提供描述信息供 LLM 参考
    file_path: str = Field(description="The path to the file to read")


# 定义文件读取工具类，继承项目工具基类
class FileReadTool(BaseTool):
    # 工具名称，Agent 内部使用这个名称来调用
    name: str = "file_reader"
    # 工具描述，LLM 根据此描述决定何时需要读取文件
    description: str = "Read the content of an uploaded file. Use this when you need to examine file contents directly."
    # 关联输入参数的 Schema，LangChain 根据此 Schema 生成参数提示
    args_schema: Type[BaseModel] = FileReadInput

    # 实现基类的抽象方法 execute，读取文件内容
    def execute(self, file_path: str) -> str:
        # 第一轮尝试：使用 UTF-8 编码读取文件
        try:
            # 以只读模式打开文件，指定编码为 UTF-8
            with open(file_path, "r", encoding="utf-8") as f:
                # 读取文件的全部内容
                content = f.read()
            # 返回前 3000 个字符，防止回答超出 LLM 上下文窗口
            return content[:3000]
        # UTF-8 读取失败时捕获异常
        except Exception as e:
            # 第二轮尝试：使用 GBK 编码读取文件（中文 Windows 常见编码）
            try:
                # 以只读模式打开文件，指定编码为 GBK
                with open(file_path, "r", encoding="gbk") as f:
                    # 读取文件的全部内容
                    content = f.read()
                # 返回前 3000 个字符
                return content[:3000]
            # 两种编码都失败时捕获异常
            except Exception:
                # 返回文件读取失败的提示信息
                return f"Failed to read file: {str(e)}"
