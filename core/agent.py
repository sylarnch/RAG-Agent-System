# 导入类型提示所需的 List、Optional 和 Sequence
from typing import List, Optional, Sequence
# 导入 LangChain 的 Agent 创建函数，返回 LangGraph 编译后的状态图
from langchain.agents import create_agent
# 导入 LangChain 的工具基类
from langchain_core.tools import BaseTool
# 导入操作系统接口模块
import os
# 导入消息类型：HumanMessage 用户消息、AIMessage AI 回复、BaseMessage 基类
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
# 导入阿里云百炼 DashScope 聊天模型
from langchain_community.chat_models.tongyi import ChatTongyi


# 定义基于 ReAct 范式的智能 Agent 类
class ReActAgent:
    # 构造函数，可选择性传入初始工具列表
    def __init__(self, tools: Optional[Sequence[BaseTool]] = None):
        # 保存工具列表，如果传入 None 则初始化为空列表
        self.tools = list(tools) if tools else []
        # 初始化空的消息历史列表，用于维护多轮对话上下文
        self._messages: List[BaseMessage] = []
        # 初始化 LangGraph Agent 实例为空
        self.agent = None
        # 根据当前工具有无，构建或跳过 Agent 的创建
        self._build_agent()

    # 私有方法：创建并返回 LLM 实例（阿里云百炼 DashScope）
    def _init_llm(self):
        # 创建并返回 ChatTongyi 实例，模型名和温度从环境变量读取
        return ChatTongyi(
            # 从环境变量读取大语言模型名称，默认 qwen-max
            model=os.environ.get("TONGYI_LLM_MODEL", "qwen-max"),
            # 从环境变量读取温度参数，默认 0.7
            temperature=float(os.environ.get("AGENT_TEMPERATURE", "0.7")),
            # 从环境变量读取阿里云百炼 API 密钥
            dashscope_api_key=os.environ.get("OPENAI_API_KEY", ""),
        )

    # 私有方法：使用 create_agent 构建 LangGraph Agent
    def _build_agent(self):
        # 如果没有注册任何工具，则 Agent 设为 None 并提前返回
        if not self.tools:
            self.agent = None
            return
        # 定义 ReAct 范式的系统提示词
        system_prompt = (
            # 设定 AI 助手角色
            "You are a helpful AI assistant. You have access to tools. "
            # 指示在需要时使用工具
            "Use them when needed. For each step, think about what to do, "
            # 选择合适的工具执行
            "then use the appropriate tool. After getting results, continue reasoning "
            # 持续推理直到能给出最终答案
            "until you can provide a final answer."
        )
        # 调用 LangChain 的 create_agent 工厂函数创建 Agent
        self.agent = create_agent(
            # 传入 LLM 实例
            model=self._init_llm(),
            # 传入工具列表
            tools=self.tools,
            # 传入系统提示词
            system_prompt=system_prompt,
        )

    # 向 Agent 添加单个工具并重建
    def add_tool(self, tool: BaseTool):
        # 将新工具追加到工具列表
        self.tools.append(tool)
        # 重建 Agent 使新工具生效
        self._build_agent()

    # 批量替换 Agent 的工具列表并重建
    def set_tools(self, tools: Sequence[BaseTool]):
        # 将传入的工具序列转为列表，完全替换原有工具
        self.tools = list(tools)
        # 重建 Agent 使新工具列表生效
        self._build_agent()

    # 执行 Agent，输入问题并返回生成的答案
    def invoke(self, question: str) -> str:
        # 如果 Agent 未初始化（没有工具），返回提示信息
        if self.agent is None:
            return "No tools available. Please add at least one tool."
        # 将用户问题包装为 HumanMessage 并追加到消息历史
        self._messages.append(HumanMessage(content=question))
        # 调用 Agent 执行推理，传入完整的消息历史
        result = self.agent.invoke({"messages": self._messages})
        # 从返回结果中筛选出所有 AI 回复消息
        ai_messages = [m for m in result["messages"] if isinstance(m, AIMessage)]
        # 如果存在 AI 回复
        if ai_messages:
            # 取最后一条 AI 回复的内容作为最终答案
            answer = ai_messages[-1].content
        else:
            # 不存在 AI 回复时，取最后一条消息的内容作为兜底
            answer = str(result["messages"][-1].content) if result["messages"] else "No response generated."
        # 将 AI 答案包装为 AIMessage 并追加到消息历史
        self._messages.append(AIMessage(content=answer))
        # 返回最终答案
        return answer

    # 从外部字典列表加载消息历史（用于恢复会话上下文）
    def set_history(self, messages: List[dict]):
        # 清空当前消息历史
        self._messages.clear()
        # 遍历外部传入的消息字典列表
        for msg in messages:
            # 如果是用户消息，转为 HumanMessage
            if msg["role"] == "user":
                self._messages.append(HumanMessage(content=msg["content"]))
            # 如果是助手消息，转为 AIMessage
            elif msg["role"] == "assistant":
                self._messages.append(AIMessage(content=msg["content"]))

    # 获取完整的对话历史消息列表
    def get_history(self) -> List[BaseMessage]:
        # 直接返回内部存储的消息列表
        return self._messages

    # 清空所有对话历史
    def clear_history(self):
        # 调用列表的 clear 方法清空全部消息
        self._messages.clear()
