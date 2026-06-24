# 导入跨平台路径处理模块
from pathlib import Path
# 导入类型提示所需的 List 和 Optional
from typing import List, Optional
# 导入 LangChain 的文档类型，包含页面内容和元数据
from langchain_core.documents import Document
# 导入 LangChain 文档加载器
from langchain_community.document_loaders import PyMuPDFLoader, TextLoader, Docx2txtLoader


# 定义文档加载器类，根据文件后缀自动选择对应的加载方式
class DocumentLoader:
    # 静态方法：加载指定路径的文档，返回 Document 列表或 None
    @staticmethod
    def load(file_path: str) -> Optional[List[Document]]:
        # 将文件路径字符串转为 Path 对象便于操作
        path = Path(file_path)
        # 如果文件不存在，返回 None
        if not path.exists():
            return None
        # 获取文件后缀（小写），用于判断文件类型
        suffix = path.suffix.lower()
        # 根据后缀获取对应的加载器函数
        loader = DocumentLoader._get_loader(suffix)
        # 如果未找到对应的加载器（不支持的格式），返回 None
        if loader is None:
            return None
        # 调用对应的加载器函数并返回结果
        return loader(str(path))

    # 静态方法：根据文件后缀返回对应的加载器函数
    @staticmethod
    def _get_loader(suffix: str):
        # 如果后缀是 .pdf，返回 PDF 加载器函数
        if suffix == ".pdf":
            return DocumentLoader._load_pdf
        # 如果后缀是 .txt，返回纯文本加载器函数
        elif suffix == ".txt":
            return DocumentLoader._load_txt
        # 如果后缀是 .md，返回 Markdown 加载器函数
        elif suffix == ".md":
            return DocumentLoader._load_md
        # 如果后缀是 .docx，返回 Word 文档加载器函数
        elif suffix == ".docx":
            return DocumentLoader._load_docx
        # 其他后缀返回 None，表示不支持的格式
        return None

    # 私有静态方法：使用 PyMuPDF 加载 PDF 文档
    @staticmethod
    def _load_pdf(file_path: str) -> List[Document]:
        # 创建加载器实例并传入文件路径
        loader = PyMuPDFLoader(file_path)
        # 执行加载并返回 Document 列表
        return loader.load()

    # 私有静态方法：使用 TextLoader 加载纯文本文档
    @staticmethod
    def _load_txt(file_path: str) -> List[Document]:
        # 创建加载器实例，指定编码为 UTF-8
        loader = TextLoader(file_path, encoding="utf-8")
        # 执行加载并返回 Document 列表
        return loader.load()

    # 私有静态方法：使用 TextLoader 加载 Markdown 文档
    @staticmethod
    def _load_md(file_path: str) -> List[Document]:
        # 创建加载器实例，指定编码为 UTF-8（MD 和 TXT 使用相同的加载器）
        loader = TextLoader(file_path, encoding="utf-8")
        # 执行加载并返回 Document 列表
        return loader.load()

    # 私有静态方法：使用 Docx2txtLoader 加载 Word 文档
    @staticmethod
    def _load_docx(file_path: str) -> List[Document]:
        # 创建加载器实例并传入文件路径
        loader = Docx2txtLoader(file_path)
        # 执行加载并返回 Document 列表
        return loader.load()
