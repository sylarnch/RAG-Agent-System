# 导入类型提示所需的 Optional 和 Type
from typing import Optional, Type
# 导入 Pydantic 的 BaseModel（数据模型基类）和 Field（字段描述）
from pydantic import BaseModel, Field

# 导入项目统一的工具基类
from tools.base_tool import BaseTool
# 导入自定义的知识库检索器
from core.retriever import KnowledgeRetriever


# 定义知识库检索工具的输入参数数据模型
class RetrievalInput(BaseModel):
    # query 字段：搜索查询语句，Field 提供描述信息供 LLM 参考
    query: str = Field(description="The search query to retrieve relevant documents")


# 定义知识库检索工具类，继承项目工具基类
class RetrievalTool(BaseTool):
    # 工具名称，Agent 内部使用这个名称来调用
    name: str = "knowledge_retrieval"
    # 工具描述，LLM 根据此描述决定是否使用该工具
    description: str = "Search the knowledge base for information relevant to the query. Use this when you need to answer questions about the uploaded documents."
    # 关联输入参数的 Schema，LangChain 根据此 Schema 生成参数提示
    args_schema: Type[BaseModel] = RetrievalInput
    # 持有检索器的引用，初始为 None
    retriever: Optional[KnowledgeRetriever] = None

    # Pydantic 配置内部类
    class Config:
        # 允许字段使用任意类型的值
        arbitrary_types_allowed = True

    # 绑定检索器实例到工具
    def set_retriever(self, retriever: KnowledgeRetriever):
        # 保存传入的检索器引用
        self.retriever = retriever

    # 实现基类的抽象方法 execute，执行知识库检索
    def execute(self, query: str) -> str:
        # 如果检索器或向量库不可用，返回提示信息
        if self.retriever is None or self.retriever.vector_store is None:
            return "No knowledge base is currently active. Please select or upload documents to a knowledge base first."
        # 调用检索器搜索相关文档
        docs = self.retriever._get_relevant_documents(query)
        # 如果没有找到相关文档，返回无结果提示
        if not docs:
            return "No relevant information found in the knowledge base."
        # 初始化结果列表
        results = []
        # 遍历检索到的文档，从 1 开始编号
        for i, doc in enumerate(docs, 1):
            # 从文档元数据中获取来源文件名，不存在则标记为 unknown
            source = doc.metadata.get("source", "unknown")
            # 格式化：序号 + 来源 + 文档内容
            results.append(f"[{i}] (source: {source})\n{doc.page_content}")
        # 将多条结果用双换行连接为一个字符串返回
        return "\n\n".join(results)
