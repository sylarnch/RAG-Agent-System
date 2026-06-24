# 导入类型提示所需的 List 和 Optional
from typing import List, Optional
# 导入 LangChain 的聊天提示模板，支持多角色消息
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
# 导入字符串输出解析器，将 AIMessage 内容提取为纯文本
from langchain_core.output_parsers import StrOutputParser
# 导入可运行组件：RunnablePassthrough 透传数据，RunnableParallel 并行执行
from langchain_core.runnables import RunnablePassthrough, RunnableParallel
# 导入 LangChain 消息类型，用于构造聊天历史
from langchain_core.messages import HumanMessage, AIMessage
# 导入操作系统接口模块
import os
# 导入 LangChain 文档类型
from langchain_core.documents import Document
# 导入阿里云百炼 DashScope 聊天模型
from langchain_community.chat_models.tongyi import ChatTongyi

# 导入自定义的知识库检索器
from core.retriever import KnowledgeRetriever

# 定义 RAG 流程的提示模板，包含 system 和 human 两条消息
RAG_PROMPT = ChatPromptTemplate.from_messages([
    # system 消息：设定 AI 角色，{context} 占位符用于注入检索到的文档
    ("system", "You are a helpful assistant. Use the context below to answer the user's question.\n\nContext:\n{context}"),
    # 历史记录占位符，用于显示之前的对话历史
    ("system", "This is some conversation history："),
    MessagesPlaceholder("chat_history"),
    # human 消息：{question} 占位符用于接收用户的问题
    ("human", "{question}"),
])


# 辅助函数：将文档列表格式化为带编号的文本字符串
def format_docs(docs: List[Document]) -> str:
    # 使用 enumerate 生成序号，每个文档前面加上 [N] 标记，用两个换行分隔
    return "\n\n".join(f"[{i+1}] {d.page_content}" for i, d in enumerate(docs))


# RAG 问答链类，封装检索 + 生成的整体流程
class RAGChain:
    # 构造函数，可选择性传入检索器
    def __init__(self, retriever: Optional[KnowledgeRetriever] = None):
        # 保存检索器实例
        self.retriever = retriever
        # 初始化 LLM 实例
        self.llm = self._init_llm()

    # 私有方法：创建并返回 LLM 实例（阿里云百炼 DashScope）
    def _init_llm(self):
        return ChatTongyi(
            model=os.environ.get("OPENAI_MODEL_NAME", "qwen3-max"),
            temperature=float(os.environ.get("AGENT_TEMPERATURE", "0.7")),
            dashscope_api_key=os.environ.get("OPENAI_API_KEY", ""),
        )

    # 设置或更换检索器
    def set_retriever(self, retriever: KnowledgeRetriever):
        # 保存传入的检索器实例
        self.retriever = retriever

    # 构建 LCEL（LangChain Expression Language）可执行链
    def build_chain(self):
        # 内部闭包函数：接收用户问题，返回检索到的文档字符串
        def retrieve(question: str) -> str:
            # 如果检索器不可用或未绑定向量库，返回提示信息
            if self.retriever is None or self.retriever.vector_store is None:
                return "No knowledge base selected."
            # 调用检索器获取相关文档
            docs = self.retriever._get_relevant_documents(question)
            # 有文档则格式化，否则返回无结果提示
            return format_docs(docs) if docs else "No relevant documents found."

        # 使用 LCEL 语法构建处理链
        chain = (
            # 保留输入中的所有字段（question, chat_history），并添加 context
            RunnablePassthrough.assign(context=lambda x: retrieve(x["question"]))
            # 管道到提示模板，填充 {context}, {question}, {chat_history} 占位符
            | RAG_PROMPT
            # 管道到 LLM，生成回答
            | self.llm
            # 管道到输出解析器，提取纯文本字符串
            | StrOutputParser()
        )
        # 返回构建好的链
        return chain

    # 将消息字典列表转为 LangChain 消息列表
    @staticmethod
    def _to_langchain_messages(messages: List[dict]):
        result = []
        for msg in messages:
            if msg["role"] == "user":
                result.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                result.append(AIMessage(content=msg["content"]))
        return result

    # 同步调用 RAG 链，输入问题返回答案
    def invoke(self, question: str, chat_history: Optional[List[dict]] = None) -> str:
        # 构建处理链
        chain = self.build_chain()
        # 准备输入数据
        input_data = {"question": question, "chat_history": self._to_langchain_messages(chat_history) if chat_history else []}
        # 执行链并返回结果
        return chain.invoke(input_data)

    # 同步流式调用 RAG 链，逐 token 生成输出
    def stream(self, question: str, chat_history: Optional[List[dict]] = None):
        chain = self.build_chain()
        input_data = {"question": question, "chat_history": self._to_langchain_messages(chat_history) if chat_history else []}
        for chunk in chain.stream(input_data):
            yield chunk
