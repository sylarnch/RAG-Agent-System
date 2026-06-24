# 导入类型提示所需的 List 和 Optional
from typing import List, Optional
# 导入操作系统接口模块
import os
# 导入跨平台路径处理模块
from pathlib import Path

# 导入 LangChain 的文档类型
from langchain_core.documents import Document
# 导入 Chroma 向量数据库客户端
from langchain_chroma import Chroma
# 导入嵌入模型抽象基类
from langchain.embeddings.base import Embeddings
# 导入阿里云百炼 DashScope 嵌入模型
from langchain_community.embeddings import DashScopeEmbeddings
# 导入配置中的基础路径
from config.settings import BASE_DIR

# 定义向量存储管理器类，负责管理多个知识库的 Chroma 集合
class VectorStoreManager:
    # 构造函数，初始化嵌入模型和存储目录
    def __init__(self):
        # 初始化文本嵌入模型
        self.embeddings = self._init_embeddings()
        # 获取向量数据库持久化目录的 Path 对象（BASE_DIR / env 相对路径）
        self.store_path = BASE_DIR / os.environ.get("VECTOR_STORE_PATH", "./data/chroma_db")
        # 创建持久化目录及其父目录（如果不存在）
        self.store_path.mkdir(parents=True, exist_ok=True)
        # 初始化集合缓存字典，避免重复打开同一个集合
        self._stores: dict[str, Chroma] = {}

    # 私有方法：初始化并返回嵌入模型实例（使用阿里云百炼 DashScope API）
    def _init_embeddings(self) -> Embeddings:
        return DashScopeEmbeddings(
            model=os.environ.get("EMBEDDING_MODEL", "text-embedding-v4"),
            dashscope_api_key=os.environ.get("OPENAI_API_KEY", ""),
        )

    # 获取已存在的 Chroma 集合，或创建新的集合
    def get_or_create_store(self, collection_name: str) -> Chroma:
        # 如果集合已在缓存中，直接返回
        if collection_name in self._stores:
            return self._stores[collection_name]
        # 创建新的 Chroma 集合实例
        store = Chroma(
            # 集合名称（对应知识库 ID）
            collection_name=collection_name,
            # 嵌入函数，用于将文本转为向量
            embedding_function=self.embeddings,
            # 持久化目录，每个集合独立子目录
            persist_directory=str(self.store_path / collection_name),
        )
        # 将新创建的集合加入缓存
        self._stores[collection_name] = store
        # 返回新创建的集合实例
        return store

    # 向指定集合中添加文档（自动完成向量化）
    def add_documents(self, collection_name: str, documents: List[Document]) -> List[str]:
        # 获取或创建目标集合
        store = self.get_or_create_store(collection_name)
        # 执行文档添加（内部自动完成向量化并存储）
        ids = store.add_documents(documents)
        # 返回生成的文档 ID 列表
        return ids

    # 删除指定的集合
    def delete_store(self, collection_name: str):
        # 从缓存移除
        store = self._stores.pop(collection_name, None)
        if store is not None:
            try:
                store._client.delete_collection(collection_name)
            except Exception:
                pass
        # 磁盘文件可能仍被 Chroma 锁定（Windows），不做 shutil.rmtree

    # 列出所有存在的集合名称
    def list_collections(self) -> List[str]:
        # 初始化集合名称列表
        collections = []
        # 遍历持久化目录下的所有项目
        for item in self.store_path.iterdir():
            # 只处理目录（每个目录对应一个集合）
            if item.is_dir():
                # 将目录名作为集合名称加入列表
                collections.append(item.name)
        # 返回集合名称列表
        return collections

    # 按 source 元数据删除指定集合中的向量
    def delete_documents_by_source(self, collection_name: str, source: str):
        # 从缓存中获取集合（不创建新集合）
        store = self._stores.get(collection_name)
        if store is not None:
            try:
                store._collection.delete(where={"source": source})
            except Exception:
                pass

    # 从缓存中获取集合实例（不创建新集合）
    def get_store(self, collection_name: str) -> Optional[Chroma]:
        # 从缓存字典中查询，不存在则返回 None
        return self._stores.get(collection_name)

    # 获取指定集合中的文档总数
    def get_document_count(self, collection_name: str) -> int:
        # 获取或创建目标集合
        store = self.get_or_create_store(collection_name)
        # 直接查询 Chroma 内部的底层集合计数
        return store._collection.count()
