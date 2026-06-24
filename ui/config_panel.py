# 导入 Streamlit 库，用于构建 Web 配置界面
import streamlit as st
# 导入跨平台路径处理模块
from pathlib import Path
# 导入操作系统接口模块，用于读写环境变量
import os


# 定义系统配置面板的渲染函数
def render_config_panel():
    # 检查 session_state 中是否有配置已保存的标志（pop 取出后删除该键）
    if st.session_state.pop("_config_saved", False):
        # 如果有该标志，显示配置已保存的成功提示
        st.success("配置已保存并立即生效")

    # 每次渲染时从 os.environ 读取最新值，确保浏览器刷新也能应用配置
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
    # 读取聊天模型名称，默认值为 qwen3-max
    OPENAI_MODEL_NAME = os.environ.get("OPENAI_MODEL_NAME", "qwen3-max")
    # 读取 Agent 专用大语言模型名称，默认值为 qwen-max
    TONGYI_LLM_MODEL = os.environ.get("TONGYI_LLM_MODEL", "qwen-max")
    # 读取嵌入模型名称，默认值为 text-embedding-v4
    EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "text-embedding-v4")
    # 读取检索返回结果数量，转为整数，默认 5
    TOP_K = int(os.environ.get("TOP_K", "5"))
    # 读取文本块大小，转为整数，默认 500
    CHUNK_SIZE = int(os.environ.get("CHUNK_SIZE", "500"))
    # 读取文本块重叠字符数，转为整数，默认 100
    CHUNK_OVERLAP = int(os.environ.get("CHUNK_OVERLAP", "100"))
    # 读取 Agent 温度参数，转为浮点数，默认 0.7
    AGENT_TEMPERATURE = float(os.environ.get("AGENT_TEMPERATURE", "0.7"))
    # 读取 Agent 最大迭代次数，转为整数，默认 10
    AGENT_MAX_ITERATIONS = int(os.environ.get("AGENT_MAX_ITERATIONS", "10"))

    # 显示"系统配置"二级标题
    st.subheader("系统配置")

    # 创建可展开的 LLM 配置区域，默认展开
    with st.expander("LLM 配置", expanded=True):
        # API Key 输入框，类型为密码，隐藏输入内容
        api_key = st.text_input("OpenAI API Key", value=OPENAI_API_KEY, type="password")
        # 聊天模型的可选列表
        chat_model_options = ["qwen3-max", "qwen3.7-turbo", "qwen3.5-plus", "qwen3-turbo", "qwen-plus", "qwen-turbo"]
        # 聊天模型下拉选择框，自动定位到当前值所在索引
        chat_model = st.selectbox("聊天模型", chat_model_options,
                                  index=chat_model_options.index(OPENAI_MODEL_NAME) if OPENAI_MODEL_NAME in chat_model_options else 0)
        # Agent 大语言模型的可选列表
        llm_model_options = ["qwen-max", "qwen-plus", "qwen-turbo"]
        # Agent 大语言模型下拉选择框
        llm_model = st.selectbox("大语言模型（Agent）", llm_model_options,
                                 index=llm_model_options.index(TONGYI_LLM_MODEL) if TONGYI_LLM_MODEL in llm_model_options else 0)
        # 温度参数滑块，范围 0.0 ~ 2.0，步长 0.1
        temperature = st.slider("温度", 0.0, 2.0, AGENT_TEMPERATURE, 0.1)

    # 创建可展开的嵌入模型配置区域
    with st.expander("嵌入模型配置"):
        # 嵌入模型的可选列表
        embedding_options = ["text-embedding-v4", "text-embedding-v3", "text-embedding-v2", "text-embedding-v1"]
        # 嵌入模型下拉选择框
        embedding = st.selectbox("嵌入模型", embedding_options,
                                 index=embedding_options.index(EMBEDDING_MODEL) if EMBEDDING_MODEL in embedding_options else 0)

    # 创建可展开的检索参数设置区域
    with st.expander("检索参数设置"):
        # 返回结果数量数值输入框，范围 1~20
        top_k = st.number_input("返回结果数量", 1, 20, TOP_K)
        # 文本块大小数值输入框，范围 100~2000，步长 50
        chunk_size = st.number_input("文本块大小", 100, 2000, CHUNK_SIZE, step=50)
        # 文本块重叠数值输入框，范围 0~500，步长 10
        chunk_overlap = st.number_input("文本块重叠", 0, 500, CHUNK_OVERLAP, step=10)

    # 创建可展开的 Agent 设置区域
    with st.expander("Agent 设置"):
        # 最大迭代次数数值输入框，范围 1~50
        max_iterations = st.number_input("最大迭代次数", 1, 50, AGENT_MAX_ITERATIONS)

    # 保存配置按钮
    if st.button("保存配置"):
        # 计算 .env 文件的路径（项目根目录）
        env_path = Path(__file__).resolve().parent.parent / ".env"
        # 初始化新的行列表，用于构建更新后的 .env 文件内容
        new_lines = []
        # 配置项与表单字段的映射字典
        key_map = {
            "OPENAI_API_KEY": api_key,
            "OPENAI_MODEL_NAME": chat_model,
            "TONGYI_LLM_MODEL": llm_model,
            "AGENT_TEMPERATURE": str(temperature),
            "EMBEDDING_MODEL": embedding,
            "TOP_K": str(top_k),
            "CHUNK_SIZE": str(chunk_size),
            "CHUNK_OVERLAP": str(chunk_overlap),
            "AGENT_MAX_ITERATIONS": str(max_iterations),
        }
        # 记录已写入的键，避免重复追加
        written_keys = set()
        # 如果 .env 文件已存在，逐行读取并更新
        if env_path.exists():
            # 按行读取 .env 文件
            for line in env_path.read_text(encoding="utf-8").splitlines():
                # 去除行首尾空白
                stripped = line.strip()
                # 如果是键值对行（包含 =）且不是注释行
                if "=" in stripped and not stripped.startswith("#"):
                    # 提取等号左侧的键名
                    key = stripped.split("=", 1)[0].strip()
                    # 如果该键在 key_map 中，用新值替换
                    if key in key_map:
                        new_lines.append(f'{key}={key_map[key]}')
                        # 记录该键已写入
                        written_keys.add(key)
                        # 跳过原行，不追加
                        continue
                # 非键值对行（注释或空行）原样保留
                new_lines.append(line)

                
        # 遍历 key_map，将 .env 中不存在的键追加到末尾
        for key, val in key_map.items():
            if key not in written_keys:
                new_lines.append(f'{key}={val}')
        # 将更新后的内容写回 .env 文件
        env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")

        # 将新配置同步写入当前进程的环境变量，立即生效
        os.environ["OPENAI_API_KEY"] = api_key
        os.environ["OPENAI_MODEL_NAME"] = chat_model
        os.environ["TONGYI_LLM_MODEL"] = llm_model
        os.environ["AGENT_TEMPERATURE"] = str(temperature)
        os.environ["EMBEDDING_MODEL"] = embedding
        os.environ["TOP_K"] = str(top_k)
        os.environ["CHUNK_SIZE"] = str(chunk_size)
        os.environ["CHUNK_OVERLAP"] = str(chunk_overlap)
        os.environ["AGENT_MAX_ITERATIONS"] = str(max_iterations)

        # 将当前配置快照存入 session_state，供其他模块使用
        st.session_state["config"] = {
            "api_key": api_key,
            "chat_model": chat_model,
            "llm_model": llm_model,
            "temperature": temperature,
            "embedding": embedding,
            "top_k": top_k,
            "chunk_size": chunk_size,
            "chunk_overlap": chunk_overlap,
            "max_iterations": max_iterations,
        }
        # 设置配置已保存标志，下次渲染时显示提示
        st.session_state._config_saved = True
        # 重新运行 Streamlit 应用，刷新界面
        st.rerun()
