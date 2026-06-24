# 导入类型提示所需的 List
from typing import List, Optional
# 导入操作系统接口模块
import os
# 导入 LangChain 的文档类型
from langchain_core.documents import Document
# 导入 LangChain 的递归字符文本分割器，按优先级尝试不同分隔符
from langchain_text_splitters import RecursiveCharacterTextSplitter


# 定义文本分割器类，将长文档切分为适合 LLM 上下文的短文本块
class TextSplitter:
    # 构造函数，可自定义文本块大小和重叠字符数
    def __init__(self, chunk_size: Optional[int] = None, chunk_overlap: Optional[int] = None):
        if chunk_size is None:
            chunk_size = int(os.environ.get("CHUNK_SIZE", "500"))
        if chunk_overlap is None:
            chunk_overlap = int(os.environ.get("CHUNK_OVERLAP", "100"))
        # 创建 RecursiveCharacterTextSplitter 实例
        self.splitter = RecursiveCharacterTextSplitter(
            # 每个文本块的最大字符数
            chunk_size=chunk_size,
            # 相邻文本块之间的重叠字符数
            chunk_overlap=chunk_overlap,
            # 分割优先级：段落 → 行 → 空格 → 字符（逐级降级）
            separators=["\n\n", "\n", " ", ""],
            # 使用 Python 内置 len 函数计算文本长度
            length_function=len,
        )

    # 将 Document 列表中的每个文档切片，返回切片后的 Document 列表
    def split_documents(self, documents: List[Document]) -> List[Document]:
        # 调用 LangChain 分割器的 split_documents 方法
        return self.splitter.split_documents(documents)

    # 将纯文本字符串切片，返回字符串列表
    def split_text(self, text: str) -> List[str]:
        # 调用 LangChain 分割器的 split_text 方法
        return self.splitter.split_text(text)
