# 导入 Streamlit 库，用于构建 Web UI
import streamlit as st
# 导入 RAG 链模块，用于 RAG 模式下的检索增强生成
from core.rag_chain import RAGChain
# 导入 ReAct Agent 模块，用于 Agent 模式下的智能体对话
from core.agent import ReActAgent
# 导入对话记忆模块，用于管理多轮对话的历史记录
from core.memory import ConversationMemory


# 定义聊天面板渲染函数，接收 RAG 链、Agent 和当前模式作为参数
def render_chat_panel(rag_chain: RAGChain, agent: ReActAgent, mode: str):
    # 显示聊天区域标题
    st.subheader("聊天")

    # 如果 session_state 中还没有 messages 列表，则初始化为空列表
    if "messages" not in st.session_state:
        st.session_state.messages = []
    # 如果 session_state 中还没有 memory 对象，则创建新的 ConversationMemory 实例
    if "memory" not in st.session_state:
        st.session_state.memory = ConversationMemory()

    # 从 session_state 中获取会话存储对象
    session_store = st.session_state.get("session_store")
    # 从 session_state 中获取当前会话 ID
    session_id = st.session_state.get("_session_id")

    # 如果存在会话存储和会话 ID，且当前消息列表为空，则从持久化存储中加载历史消息
    if session_store and session_id and not st.session_state.messages:
        # 从会话存储中获取该会话的所有消息
        saved = session_store.get_messages(session_id)
        # 遍历每条历史消息，将其追加到 session_state.messages 中
        for msg in saved:
            st.session_state.messages.append({"role": msg["role"], "content": msg["content"]})

    # 将当前消息列表设置为 Agent 的历史记录
    agent.set_history(st.session_state.messages)

    # 遍历当前会话中的所有消息，逐条渲染到聊天界面
    for msg in st.session_state.messages:
        # 使用 st.chat_message 创建对应角色的消息气泡（user 或 assistant）
        with st.chat_message(msg["role"]):
            # 以 Markdown 格式渲染消息内容
            st.markdown(msg["content"])

    # 显示聊天输入框，用户输入内容后赋值给 prompt（赋值表达式实现）
    if prompt := st.chat_input("请输入你的问题..."):
        # 将用户输入的消息追加到消息列表中
        st.session_state.messages.append({"role": "user", "content": prompt})
        # 在聊天界面中渲染用户消息气泡
        with st.chat_message("user"):
            st.markdown(prompt)


        # 尝试获取 AI 回复
        try:
            with st.chat_message("assistant"):
                # 根据当前模式选择不同的处理逻辑
                if mode == "RAG":
                    # RAG 模式：创建占位符用于流式输出
                    placeholder = st.empty()
                    # 显示初始的思考状态
                    placeholder.markdown("思考中...")
                    # 初始化完整响应字符串
                    full_response = ""
                    # 逐块流式获取 RAG 链的输出（携带历史消息）
                    for chunk in rag_chain.stream(prompt, st.session_state.messages):
                        # 将当前块追加到完整响应中
                        full_response += chunk
                        # 更新占位符，显示已接收的内容和闪烁光标
                        placeholder.markdown(full_response + "...")
                    # 流式输出完成后，移除光标，显示最终结果
                    placeholder.markdown(full_response)
                else:
                    # Agent 模式：显示旋转加载动画
                    with st.spinner("思考中..."):
                        # 调用 Agent 获取完整回复（非流式）
                        full_response = agent.invoke(prompt)
                    # 直接渲染 Agent 的完整回复
                    st.markdown(full_response)
        # 捕获处理过程中的任何异常
        except Exception as e:
            # 将错误信息作为回复内容
            full_response = f"错误: {str(e)}"
            # 在界面上显示错误信息
            st.error(full_response)

        # 将 AI 的回复追加到消息列表中
        st.session_state.messages.append({"role": "assistant", "content": full_response})

        # 如果存在会话存储和会话 ID，将本轮对话持久化保存
        if session_store and session_id:
            # 保存用户消息到会话存储
            session_store.save_message(session_id, "user", prompt)
            # 保存 AI 回复到会话存储
            session_store.save_message(session_id, "assistant", full_response)

    # 创建两列布局，比例 1:5，用于放置清空历史按钮
    col1, col2 = st.columns([1, 5])
    # 操作按钮放在左侧窄列
    with col1:
        # 清空历史按钮
        if st.button("清空历史"):
            # 清空会话存储中的该会话的所有消息
            session_store.delete_session(session_id)
            # 清空消息列表
            st.session_state.messages = []
            # 清空对话记忆
            st.session_state.memory.clear()
            # 重新运行 Streamlit 应用以刷新界面
            st.rerun()
