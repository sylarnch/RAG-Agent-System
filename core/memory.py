# 导入类型提示所需的 List 和 Tuple
from typing import List, Tuple
# 导入 LangChain 消息类型的基类和具体实现类
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage


# 定义对话记忆管理类，用于维护多轮对话的上下文
class ConversationMemory:
    # 构造函数，初始化最大记忆轮数和消息列表
    def __init__(self, max_turns: int = 10):
        # 保存最大记忆轮数（每轮包含 user 和 ai 两条消息）
        self.max_turns = max_turns
        # 初始化空的消息列表，存储 BaseMessage 类型的消息对象
        self.messages: List[BaseMessage] = []

    # 添加一条用户消息到对话历史
    def add_user_message(self, content: str):
        # 将用户输入包装为 HumanMessage 对象并追加到列表末尾
        self.messages.append(HumanMessage(content=content))
        # 添加后检查并裁剪超出限制的旧消息
        self._trim()

    # 添加一条 AI 回复消息到对话历史
    def add_ai_message(self, content: str):
        # 将 AI 回复包装为 AIMessage 对象并追加到列表末尾
        self.messages.append(AIMessage(content=content))
        # 添加后检查并裁剪超出限制的旧消息
        self._trim()

    # 获取完整的对话历史消息列表
    def get_history(self) -> List[BaseMessage]:
        # 直接返回内部存储的消息列表
        return self.messages

    # 将对话历史转换为 (角色, 内容) 元组列表的格式
    def get_history_tuples(self) -> List[Tuple[str, str]]:
        # 初始化空的结果列表
        result = []
        # 遍历所有消息
        for msg in self.messages:
            # 判断消息是否为用户消息
            if isinstance(msg, HumanMessage):
                # 添加 ("human", 内容) 元组
                result.append(("human", msg.content))
            # 判断消息是否为 AI 消息
            elif isinstance(msg, AIMessage):
                # 添加 ("ai", 内容) 元组
                result.append(("ai", msg.content))
        # 返回转换后的元组列表
        return result

    # 清空所有对话历史
    def clear(self):
        # 调用列表的 clear 方法清空全部消息
        self.messages.clear()

    # 私有方法：修剪超出最大轮数的早期消息
    def _trim(self):
        # 如果消息总数超过最大轮数的两倍（每轮两条消息）
        if len(self.messages) > self.max_turns * 2:
            # 切片保留最后 max_turns * 2 条最新消息
            self.messages = self.messages[-(self.max_turns * 2):]
