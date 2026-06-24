import streamlit as st
from pathlib import Path
import sys
import uuid
from dotenv import load_dotenv
from core.rag_chain import RAGChain        # RAG 问答链
from core.agent import ReActAgent           # ReAct Agent
from core.retriever import KnowledgeRetriever  # 知识库检索器
from knowledge.vector_store import VectorStoreManager  # 向量存储管理器
from storage.kb_store import KnowledgeBaseStore    # 知识库元数据存储
from storage.session_store import SessionStore     # 会话历史存储
from tools.retrieval_tool import RetrievalTool  # 知识库检索工具
from tools.web_search import WebSearchTool      # 联网搜索工具
from tools.calculator import CalculatorTool     # 数学计算工具
from ui.chat_panel import render_chat_panel         # 聊天面板
from ui.knowledge_panel import render_knowledge_panel  # 知识库管理面板
from ui.config_panel import render_config_panel      # 系统配置面板

# 设置 Streamlit 页面配置，必须在任何其他 st 命令之前调用
st.set_page_config(
    # 浏览器标签页显示的标题
    page_title="智能 RAG Agent 系统",
    # 浏览器标签页图标（使用空字符串表示无图标）
    page_icon="",
    # 页面布局模式：wide 宽屏模式
    layout="wide",
    # 侧边栏初始状态：expanded 展开
    initial_sidebar_state="expanded",
)


# 将项目根目录添加到 Python 模块搜索路径，确保后续 import 能正确找到自定义模块
sys.path.insert(0, str(Path(__file__).resolve().parent))


# 在导入任何 config 模块之前先加载 .env，确保所有 __getattr__ 调用都拿到最新值
load_dotenv(override=True)

# 导入配置中的各项参数
from config.settings import (
    OPENAI_API_KEY, # OpenAI API 密钥
    OPENAI_MODEL_NAME,  # OpenAI 模型名称
    EMBEDDING_MODEL,    # 嵌入式模型名称
    TOP_K,  # 搜索结果数量
    AGENT_TEMPERATURE,  # Agent 的温度
    AGENT_MAX_ITERATIONS,   # Agent 的最大迭代次数
)



# 初始化全局服务实例，每次都会重新创建以应用最新的配置
def init_services():
    
    # ============================================================================ #
    #                            初始化：知识库方面                                 #
    # ============================================================================ #

    # 向量存储管理器
    st.session_state.vector_store_mgr = VectorStoreManager()
    # 知识库元数据存储
    if "kb_store" not in st.session_state:
        st.session_state.kb_store = KnowledgeBaseStore()

    # ============================================================================ #
    #                            初始化：会话方面                                 #
    # ============================================================================ #
    # 会话历史存储
    if "session_store" not in st.session_state:
        st.session_state.session_store = SessionStore()
    # 从 URL 参数获取会话 ID，若不存在则读取最近使用的会话
    sid = st.query_params.get("_sid")
    if not sid:
        # 获取最近使用的会话（按更新时间降序）
        recent = st.session_state.session_store.list_sessions()
        if recent:
            sid = recent[0]["session_id"]
        else:
            sid = f"session_{uuid.uuid4().hex[:8]}"
            st.session_state.session_store.create_session(sid)
        st.query_params["_sid"] = sid
    if "_session_id" not in st.session_state:
        st.session_state._session_id = sid

    # 当前选中的知识库 ID
    if "current_kb" not in st.session_state:
        st.session_state.current_kb = None


    # ============================================================================ #
    #                            初始化：RAG 部分                                   #
    # ============================================================================ #

    # RAG 问答链（每次重建以获取最新模型配置）
    st.session_state.rag_chain = RAGChain()
    # 知识库检索器
    st.session_state.retriever = KnowledgeRetriever()

    # ============================================================================ #
    #                            初始化：Agent 部分                                 #
    # ============================================================================ #

    # ReAct Agent
    st.session_state.agent = ReActAgent()



# 配置 Agent 的工具集
def setup_agent():
    # 初始化空工具列表
    tools = []

    # 创建知识库检索工具并绑定检索器实例
    retrieval_tool = RetrievalTool()
    retrieval_tool.set_retriever(st.session_state.retriever)
    tools.append(retrieval_tool)

    # 添加联网搜索工具
    tools.append(WebSearchTool())
    # 添加数学计算工具
    tools.append(CalculatorTool())

    # 将所有工具注册到 Agent
    st.session_state.agent.set_tools(tools)


# 应用程序主函数
def main():

    # ============================================================================ #
    #                                    标题                                      #
    # ============================================================================ #
    # 显示页面主标题
    st.title("智能 RAG Agent 系统")
    # 显示页面副标题说明
    st.caption("基于 RAG + ReAct 的智能问答与任务自动化系统")


    # ============================================================================ #
    #                            初始化所有全局服务                                  #
    # ============================================================================ #
    init_services()

    # 处理待切换的会话 ID：在侧边栏渲染之前更新 URL 参数，确保刷新到浏览器
    if "_pending_sid" in st.session_state:
        st.query_params["_sid"] = st.session_state.pop("_pending_sid")

    # ============================================================================ #
    #                            侧边栏定制                                         #
    # ============================================================================ #

    # 侧边栏区域开始
    with st.sidebar:
        # 侧边栏"模式选择"标题
        st.header("模式选择")
        # 单选按钮选择 RAG 或 Agent 模式，默认选中 RAG
        mode = st.radio("选择模式", ["RAG", "Agent"], index=0)

        # 侧边栏分割线
        st.divider()
        # 侧边栏"知识库"标题
        st.header("知识库")

        # 获取所有知识库列表
        kbs = st.session_state.kb_store.list_knowledge_bases()
        # 如果存在知识库
        if kbs:
            # 构建下拉选项，添加"无"选项（值为 None）
            kb_options = {"无": None}
            for kb in kbs:
                kb_options[kb["name"]] = kb["kb_id"]
            # 创建知识库选择下拉框
            selected_kb_name = st.selectbox(
                "当前知识库",
                list(kb_options.keys()),
                index=0,
            )
            # 获取选中的知识库 ID
            selected_kb_id = kb_options[selected_kb_name]

            # 用户选择的知识库
            if selected_kb_id:
                # 获取或创建该知识库的向量存储集合
                vec_store = st.session_state.vector_store_mgr.get_or_create_store(selected_kb_id)
                # 将向量存储绑定到检索器（每次都要绑定，因为 init_services 重建了 retriever）
                st.session_state.retriever.set_vector_store(vec_store)
                st.session_state.rag_chain.set_retriever(st.session_state.retriever)
            else:
                # 选择了"无"，清空检索器和 RAG 链的绑定
                st.session_state.retriever.set_vector_store(None)
                st.session_state.rag_chain.set_retriever(None)
            # 如果知识库发生了切换（和上一次不同），显示提示
            if selected_kb_id != st.session_state.current_kb:
                st.session_state.current_kb = selected_kb_id
                if selected_kb_id:
                    st.success(f"已切换到: {selected_kb_name}")
        else:
            # 没有知识库时显示提示信息
            st.info("暂无知识库，请前往「知识库管理」页面创建")

        # 侧边栏分割线
        st.divider()
        # 侧边栏"导航"标题
        st.header("导航")
        # 单选按钮选择页面，默认选中"聊天"
        page = st.radio("页面", ["聊天", "知识库管理", "系统配置"], index=0)

        # 侧边栏分割线
        st.divider()
        # 侧边栏"会话列表"标题
        st.header("会话列表")

        # 从数据库拉取最新会话列表
        all_sessions = st.session_state.session_store.list_sessions()

        # 如果当前 _session_id 不在列表中（如已被删除），且还有其它会话，则切换到第一个
        sid_valid = any(s["session_id"] == st.session_state._session_id for s in all_sessions)
        if all_sessions and not sid_valid:
            st.session_state._session_id = all_sessions[0]["session_id"]
            st.session_state.messages = []
            st.session_state._pending_sid = all_sessions[0]["session_id"]
            st.rerun()

        # 如果有会话记录，显示选择下拉框
        if all_sessions:
            # 构建下拉选项：仅显示会话 ID
            session_options = {s["session_id"]: s["session_id"] for s in all_sessions}
            options_list = list(session_options.keys())
            # 定位当前会话在列表中的索引
            current_idx = 0
            for i, s in enumerate(all_sessions):
                if s["session_id"] == st.session_state._session_id:
                    current_idx = i
                    break
            # 确保索引不越界
            max_idx = len(options_list) - 1
            current_idx = max(0, min(current_idx, max_idx))
            # 会话选择下拉框（动态 key，新建会话时强制重建以更新选中状态）
            session_key = f"session_selector_{st.session_state.get('_session_ver', 0)}"
            selected_label = st.selectbox(
                "选择会话",
                options_list,
                index=current_idx,
                key=session_key,
            )
            selected_session_id = session_options[selected_label]

            # 如果用户切换了会话
            if selected_session_id != st.session_state._session_id:
                # 更新当前会话 ID
                st.session_state._session_id = selected_session_id
                # 标记待更新 URL 参数（下次渲染时统一写入）
                st.session_state._pending_sid = selected_session_id
                # 清空消息列表，下次渲染时自动从数据库加载
                st.session_state.messages = []
                # 刷新页面
                st.rerun()

        # 新建会话按钮
        if st.button("新建会话", use_container_width=True):
            # 生成新会话 ID
            new_sid = f"session_{uuid.uuid4().hex[:8]}"
            # 在数据库中创建会话记录
            st.session_state.session_store.create_session(new_sid)
            # 切换到新会话
            st.session_state._session_id = new_sid
            # 清空消息列表
            st.session_state.messages = []
            # 递增版本号，使 selectbox 的 key 改变，强制重建并应用 index 选中新会话
            st.session_state._session_ver = st.session_state.get("_session_ver", 0) + 1
            # 标记待更新 URL 参数（下次渲染时统一写入）
            st.session_state._pending_sid = new_sid
            # 刷新页面
            st.rerun()

    # 如果选择了 Agent 模式，配置 Agent 的工具
    if mode == "Agent":
        setup_agent()

    # 根据用户选择的页面，渲染对应的面板
    if page == "聊天":
        # 渲染聊天面板，传入 RAG 链、Agent 和当前模式
        render_chat_panel(
            st.session_state.rag_chain,
            st.session_state.agent,
            mode,
        )
    elif page == "知识库管理":
        # 渲染知识库管理面板，传入向量存储管理器和知识库存储
        render_knowledge_panel(
            st.session_state.vector_store_mgr,
            st.session_state.kb_store,
        )
    elif page == "系统配置":
        # 渲染系统配置面板
        render_config_panel()


# Python 标准入口：当文件直接运行时执行 main 函数
if __name__ == "__main__":
    main()
