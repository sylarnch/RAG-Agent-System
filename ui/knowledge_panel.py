# 导入 Streamlit 库，用于构建交互式 Web 界面
import streamlit as st
# 导入 uuid 库，用于生成唯一的知识库 ID
import uuid
# 导入跨平台路径处理模块
from pathlib import Path

# 导入文档加载器
from knowledge.document_loader import DocumentLoader
# 导入文本分割器
from knowledge.text_splitter import TextSplitter
# 导入向量存储管理器
from knowledge.vector_store import VectorStoreManager
# 导入知识库元数据存储
from storage.kb_store import KnowledgeBaseStore
# 导入配置中的上传目录路径
from config.settings import UPLOAD_DIR


# 定义知识库管理面板的渲染函数
def render_knowledge_panel(
    vector_store_mgr: VectorStoreManager,
    kb_store: KnowledgeBaseStore,
):
    # 在页面上显示"知识库管理"二级标题
    st.subheader("知识库管理")

    # 创建两个标签页：管理知识库 和 上传文档
    tab1, tab2 = st.tabs(["管理知识库", "上传文档"])

    # ========== 标签页1：管理知识库 ==========
    with tab1:
        # 创建两列布局，比例 3:1，用于输入名称和点击创建
        col1, col2 = st.columns([3, 1])
        # 左侧放知识库名称输入框
        with col1:
            kb_name = st.text_input("新知识库名称", key="kb_name_input")
        # 右侧放创建按钮
        with col2:
            # 如果点击"创建"按钮且名称不为空
            if st.button("创建", use_container_width=True) and kb_name:
                # 生成唯一的 8 位十六进制知识库 ID
                kb_id = f"kb_{uuid.uuid4().hex[:8]}"
                # 尝试在数据库中创建知识库记录
                if kb_store.create_knowledge_base(kb_id, kb_name):
                    # 同时在向量数据库中创建对应的集合
                    vector_store_mgr.get_or_create_store(kb_id)
                    # 显示成功提示
                    st.success(f"已创建: {kb_name}")
                    # 刷新页面，显示新的知识库
                    st.rerun()
                else:
                    # 创建失败（如 ID 冲突）显示错误提示
                    st.error("创建知识库失败")

        # 获取所有知识库列表
        kbs = kb_store.list_knowledge_bases()
        # 如果有知识库
        if kbs:
            # 遍历每个知识库
            for kb in kbs:
                # 创建可折叠的展开框，标题为知识库名和 ID 前 12 位
                with st.expander(f"{kb['name']} ({kb['kb_id'][:12]}...)"):
                    # 显示知识库的创建时间
                    st.caption(f"创建时间: {kb['created_at']}")
                    # 获取该知识库下的所有文档
                    docs = kb_store.get_documents(kb["kb_id"])
                    # 如果有文档
                    if docs:
                        # 遍历每个文档，显示文件名/切片数和删除按钮
                        for doc in docs:
                            c1, c2, _ = st.columns([3, 1, 2])
                            c1.text(f"{doc['filename']} - {doc['chunk_count']} 个文本块")
                            if c2.button("删除", key=f"del_doc_{doc['doc_id']}"):
                                vector_store_mgr.delete_documents_by_source(kb["kb_id"], doc["file_path"])
                                file_path = Path(doc["file_path"])
                                if file_path.exists():
                                    file_path.unlink()
                                kb_store.delete_document(doc["doc_id"])
                                st.success(f"已删除: {doc['filename']}")
                                st.rerun()
                    else:
                        # 没有文档时显示提示信息
                        st.info("暂无上传文档")
                    # 提供删除知识库的按钮
                    if st.button("删除", key=f"del_{kb['kb_id']}"):
                        # 删除该知识库下所有已上传的源文件
                        docs = kb_store.get_documents(kb["kb_id"])
                        for doc in docs:
                            p = Path(doc["file_path"])
                            if p.exists():
                                p.unlink()
                        # 从数据库中删除知识库记录
                        kb_store.delete_knowledge_base(kb["kb_id"])
                        # 从向量数据库中删除对应的集合
                        vector_store_mgr.delete_store(kb["kb_id"])
                        # 显示删除成功提示
                        st.success(f"已删除: {kb['name']}")
                        # 刷新页面
                        st.rerun()
        else:
            # 没有知识库时显示提示
            st.info("暂无知识库，请创建一个开始使用")

    # ========== 标签页2：上传文档 ==========
    with tab2:
        # 获取所有知识库列表
        kbs = kb_store.list_knowledge_bases()
        # 如果没有知识库，提示用户先创建
        if not kbs:
            st.warning("请先创建一个知识库")
        else:
            # 构建知识库选择选项：显示名和 ID 前 8 位
            kb_options = {f"{kb['name']} ({kb['kb_id'][:8]})": kb["kb_id"] for kb in kbs}
            # 创建选择框让用户选择目标知识库
            selected_label = st.selectbox("选择目标知识库", list(kb_options.keys()))
            # 获取选中的知识库 ID
            selected_kb_id = kb_options[selected_label]

            # 用递增 key 避免上传后 rerun 导致的无限循环
            if "upload_key" not in st.session_state:
                st.session_state.upload_key = 0

            # 创建文件上传器，支持多文件，限制格式
            uploaded_files = st.file_uploader(
                "上传文档",
                type=["pdf", "txt", "md", "docx"],
                accept_multiple_files=True,
                key=f"uploader_{st.session_state.upload_key}",
            )

            # 如果用户上传了文件
            if uploaded_files:
                # 确保上传目录存在
                upload_dir = Path(UPLOAD_DIR)
                upload_dir.mkdir(parents=True, exist_ok=True)

                # 遍历每个上传的文件
                for uploaded_file in uploaded_files:
                    # 构造文件在磁盘上的保存路径
                    file_path = upload_dir / uploaded_file.name
                    # 将上传的文件内容写入磁盘
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    # 显示处理中的加载动画
                    with st.spinner(f"正在处理 {uploaded_file.name}..."):
                        # 使用文档加载器加载文档内容
                        docs = DocumentLoader.load(str(file_path))
                        # 如果加载失败（不支持的文件格式）
                        if docs is None:
                            # 显示错误提示并跳过该文件
                            st.error(f"不支持的文件格式: {uploaded_file.name}")
                            continue

                        # 创建文本分割器实例
                        splitter = TextSplitter()
                        # 将文档切片为多个文本块
                        chunks = splitter.split_documents(docs)
                        # 获取或创建向量数据库集合
                        vec_store = vector_store_mgr.get_or_create_store(selected_kb_id)
                        # 将文本块向量化并存入向量数据库
                        ids = vec_store.add_documents(chunks)

                        # 在数据库中记录上传的文档信息
                        kb_store.add_document(
                            selected_kb_id,
                            uploaded_file.name,
                            str(file_path),
                            len(chunks),
                        )
                        # 显示处理完成的提示
                        st.success(f"{uploaded_file.name}: 已索引 {len(chunks)} 个文本块")
                # 递增 upload_key 以重置文件上传器
                st.session_state.upload_key += 1
                # 刷新页面使文档列表更新
                st.rerun()
