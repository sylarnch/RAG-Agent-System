# 智能 RAG Agent 系统

基于 **RAG（Retrieval-Augmented Generation）** + **ReAct Agent** 范式构建的智能问答与任务自动化系统。支持多文档知识库管理、语义检索、联网搜索、数学计算等工具调用，提供 RAG 与 Agent 双模式对话能力。

---

## 项目背景

本系统为某教育培训机构定制开发，旨在解决以下痛点：

- **新教师培训周期长**：课程体系、教学大纲、管理规范等资料分散，新人上手慢
- **管理资料查询低效**：学员档案、课程排期、政策文件等非结构化文档难以快速检索
- **复杂任务依赖人工**：跨文档统计、多条件筛选等操作需手动翻查多份文件

系统将机构积累的大量文档转化为可对话、可推理的智能知识中枢，服务于教学与管理两端。

---

## 功能特性

| 功能 | 说明 |
|------|------|
| **知识库管理** | 支持 PDF / TXT / MD / DOCX 格式文档上传，自动完成文本切片与向量化存储 |
| **RAG 模式** | 基于检索增强生成，对知识库内容进行精准语义问答 |
| **Agent 模式** | ReAct 智能代理，可调用知识库检索、联网搜索、数学计算等工具完成复杂任务 |
| **多会话管理** | 支持多轮对话持久化（SQLite），便于历史回溯与对比 |
| **系统配置** | 通过 Web UI 实时调整 LLM 模型、嵌入模型、检索参数等配置，无需重启 |
| **流式输出** | RAG 模式支持逐 Token 流式响应，提升交互体验 |

---

## 技术栈

| 类别 | 技术 |
|------|------|
| 编程语言 | Python |
| Web 界面 | Streamlit |
| LLM 框架 | LangChain、LangGraph |
| 向量数据库 | ChromaDB |
| 大模型 | 阿里云 DashScope（通义千问 qwen3-max / qwen-max 等） |
| 嵌入模型 | text-embedding-v4（DashScope） |
| 文档解析 | PyMuPDF、python-docx |
| 数据持久化 | SQLite |
| 文本分割 | RecursiveCharacterTextSplitter |

---

## 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                     Streamlit Web UI                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │  聊天面板     │  │ 知识库管理面板 │  │  系统配置面板 │   │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘   │
└─────────┼─────────────────┼──────────────────┼───────────┘
          │                 │                  │
┌─────────┴─────────────────┴──────────────────┴───────────┐
│                      Core Layer                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │  RAG 问答链   │  │  ReAct Agent │  │ 对话记忆管理  │   │
│  │ (RAGChain)   │  │ (ReActAgent) │  │(Conversation │   │
│  │              │  │              │  │   Memory)    │   │
│  └──────┬───────┘  └──────┬───────┘  └──────────────┘   │
└─────────┼─────────────────┼──────────────────────────────┘
          │                 │
┌─────────┴─────────────────┴──────────────────────────────┐
│                      Tools Layer                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │ 知识库检索工具│  │  联网搜索工具 │  │  数学计算工具 │   │
│  │(RetrievalTool)│  │(WebSearchTool)│  │(CalculatorTool)│
│  └──────────────┘  └──────────────┘  └──────────────┘   │
└──────────────────────────────────────────────────────────┘
          │
┌─────────┴────────────────────────────────────────────────┐
│                   Knowledge Layer                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │  文档加载器   │  │  文本分割器   │  │  向量存储管理 │   │
│  │(DocLoader)   │  │(TextSplitter)│  │(VectorStore) │   │
│  └──────────────┘  └──────────────┘  └──────────────┘   │
└──────────────────────────────────────────────────────────┘
          │
┌─────────┴────────────────────────────────────────────────┐
│                  Storage Layer                           │
│  ┌──────────────┐  ┌──────────────┐                      │
│  │  会话存储     │  │  知识库存储   │                      │
│  │(SessionStore)│  │ (KBStore)    │                      │
│  └──────────────┘  └──────────────┘                      │
└──────────────────────────────────────────────────────────┘
```

---

## 快速开始

### 环境要求

- Python 3.10+
- 阿里云 DashScope API Key（通义千问）

### 安装与运行

```bash
# 克隆仓库
git clone https://github.com/sylarnch/RAG-Agent-System.git
cd RAG-Agent-System

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
# 编辑 .env 文件，填入你的 API Key
# OPENAI_API_KEY=your_dashscope_api_key

# 启动系统
streamlit run app.py
```

### .env 配置示例

```ini
OPENAI_API_KEY=your_dashscope_api_key_here
OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
OPENAI_MODEL_NAME=qwen3-max
TONGYI_LLM_MODEL=qwen-max
EMBEDDING_MODEL=text-embedding-v4
VECTOR_STORE_TYPE=chroma
VECTOR_STORE_PATH=./data/chroma_db
TOP_K=5
CHUNK_SIZE=500
CHUNK_OVERLAP=100
AGENT_TEMPERATURE=0.7
AGENT_MAX_ITERATIONS=10
```

---

## 使用指南

### 1. 创建知识库

在左侧导航栏切换到 **知识库管理** 页面，输入知识库名称并创建。

### 2. 上传文档

在知识库管理页面选择目标知识库，上传 PDF / TXT / MD / DOCX 格式文件，系统自动完成文本切片与向量化索引。

### 3. 选择知识库

在侧边栏的下拉菜单中选择要使用的知识库。

### 4. 选择模式

- **RAG 模式**：适合精确的知识库问答（如"2024年春季班的课程安排是什么？"）
- **Agent 模式**：适合需要推理或调用工具的复杂任务（如"统计上月新报名学员人数，并计算续费率"）

### 5. 开始对话

在聊天输入框输入问题即可。

---

## 项目结构

```
rag-agent-system/
├── app.py                      # Streamlit 应用入口
├── requirements.txt            # Python 依赖
├── .env                        # 环境配置
├── config/
│   └── settings.py             # 全局配置管理
├── core/
│   ├── agent.py                # ReAct Agent 实现
│   ├── rag_chain.py            # RAG 问答链
│   ├── retriever.py            # 知识库检索器
│   └── memory.py               # 对话记忆管理
├── knowledge/
│   ├── vector_store.py         # 向量存储管理
│   ├── document_loader.py      # 文档加载器
│   └── text_splitter.py        # 文本分割器
├── tools/
│   ├── base_tool.py            # 工具基类
│   ├── retrieval_tool.py       # 知识库检索工具
│   ├── web_search.py           # 联网搜索工具
│   └── calculator.py           # 数学计算工具
├── storage/
│   ├── session_store.py        # 会话持久化
│   └── kb_store.py             # 知识库元数据存储
├── ui/
│   ├── chat_panel.py           # 聊天面板
│   ├── knowledge_panel.py      # 知识库管理面板
│   └── config_panel.py         # 系统配置面板
└── data/                       # 数据存储目录
    ├── chroma_db/              # 向量数据库文件
    ├── sessions.db             # SQLite 数据库
    └── uploads/                # 上传文件目录
```
