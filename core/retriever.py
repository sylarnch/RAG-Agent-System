# 导入类型提示所需的 List 和 Optional
from typing import List, Optional
# 导入操作系统接口模块
import os
# 导入 LangChain 检索器基类，用于实现自定义文档检索
from langchain_core.retrievers import BaseRetriever
# 导入 LangChain 文档类型，包含文本内容和元数据
from langchain_core.documents import Document
# 导入 Chroma 向量数据库客户端
from langchain_chroma import Chroma


# 定义知识库检索器类，继承 LangChain 的 BaseRetriever
class KnowledgeRetriever(BaseRetriever):
    # 申明向量数据库实例字段，初始为 None
    vector_store: Optional[Chroma] = None
    # 检索时返回的最相似文档块数量，默认从环境变量读取
    top_k: int = 5

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if "top_k" not in kwargs:
            self.top_k = int(os.environ.get("TOP_K", "5"))

    # Pydantic 配置内部类
    class Config:
        # 允许字段类型包含 Chroma 等非标准 Pydantic 类型
        arbitrary_types_allowed = True

    # 实现 BaseRetriever 要求的抽象方法：执行文档检索
    def _get_relevant_documents(self, query: str, **kwargs) -> List[Document]:
        # 如果未绑定向量数据库实例，直接返回空列表
        if self.vector_store is None:
            return []
        # 在向量数据库中执行相似度搜索，返回 (文档, 分数) 元组列表
        docs = self.vector_store.similarity_search_with_score(query, k=self.top_k)
        # 解包去掉相似度分数，只返回文档对象列表
        return [doc for doc, _ in docs]

    # MMR（最大边际相关性）检索方法，兼顾相关性与多样性
    def get_relevant_documents_with_mmr(self, query: str, **kwargs) -> List[Document]:
        # 如果未绑定向量数据库实例，直接返回空列表
        if self.vector_store is None:
            return []
        # 使用 MMR 算法检索，先取 fetch_k 个候选，再精选出 k 个
        return self.vector_store.max_marginal_relevance_search(
            query, k=self.top_k, fetch_k=self.top_k * 3
        )

    # 绑定向量数据库实例到检索器
    def set_vector_store(self, vector_store: Chroma):
        # 保存传入的向量数据库实例
        self.vector_store = vector_store
