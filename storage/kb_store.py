# 导入 SQLite 数据库操作模块
import sqlite3
# 导入 JSON 处理模块
import json
# 导入日期时间模块
from datetime import datetime
# 导入类型提示所需的 List 和 Optional
from typing import List, Optional
# 导入跨平台路径处理模块
from pathlib import Path

# 导入配置中的数据库文件路径
from config.settings import DATABASE_PATH


# 定义知识库存储类，使用 SQLite 管理知识库及其文档的元数据
class KnowledgeBaseStore:
    # 构造函数，初始化数据库连接和表结构
    def __init__(self):
        # 获取数据库文件路径的 Path 对象
        self.db_path = Path(DATABASE_PATH)
        # 确保数据库文件所在的目录存在
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        # 初始化数据库表结构
        self._init_db()

    # 私有方法：创建数据库表结构（如果不存在）
    def _init_db(self):
        # 连接到 SQLite 数据库文件
        conn = sqlite3.connect(str(self.db_path))
        # 创建知识库主表，用于存储知识库元信息
        '''
        表结构图
        | kb_id   | name       | description                  | created_at           |
        |---------|------------|------------------------------|----------------------|
        | kb_001  | 技术文档库  | 存放API文档和开发指南          | 2026-06-20 02:40:59 |
        | kb_002  | 产品手册    | 产品使用说明书                | 2026-06-20 02:40:59 |
        | kb_003  | FAQ问答库   | (空字符串)                    | 2026-06-20 02:40:59 |
        '''
        conn.execute("""
            CREATE TABLE IF NOT EXISTS knowledge_bases (
                kb_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # 创建文档记录表，用于存储上传文档的元数据
        '''
        表结构图
        | doc_id | kb_id | filename | file_path | chunk_count | uploaded_at |
        |--------|-------|----------|-----------|-------------|-------------|
        | 1      | kb_001| report.pdf | ./files/report.pdf | 5      | 2026-06-20 02:40:59 |
        | 2      | kb_001| manual.docx | ./files/manual.docx | 3      | 2026-06-20 02:40:59 |
        | 3      | kb_002| faq.txt | ./files/faq.txt | 2      | 2026-06-20 02:40:59 |
        '''
        conn.execute("""
            CREATE TABLE IF NOT EXISTS kb_documents (
                doc_id INTEGER PRIMARY KEY AUTOINCREMENT,
                kb_id TEXT NOT NULL,
                filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                chunk_count INTEGER DEFAULT 0,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (kb_id) REFERENCES knowledge_bases(kb_id)
            )
        """)
        # 提交事务使建表生效
        conn.commit()
        # 关闭数据库连接
        conn.close()

    # 创建一个新的知识库记录（插入记录的操作knowledge_bases）
    def create_knowledge_base(self, kb_id: str, name: str, description: str = "") -> bool:
        # 连接到数据库
        conn = sqlite3.connect(str(self.db_path))
        # 使用 try 捕获可能的主键冲突异常
        try:
            # 使用系统本地时间而非 SQLite 的 UTC 默认值
            local_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            # 执行插入语句，使用参数化查询防止 SQL 注入
            conn.execute(
                "INSERT INTO knowledge_bases (kb_id, name, description, created_at) VALUES (?, ?, ?, ?)",
                (kb_id, name, description, local_now),
            )
            # 提交事务
            conn.commit()
            # 创建成功返回 True
            return True
        # 捕获唯一主键冲突异常
        except sqlite3.IntegrityError:
            # 知识库 ID 已存在，返回 False
            return False
        # 最终块，保证连接一定会被关闭
        finally:
            # 关闭数据库连接
            conn.close()

    # 删除指定知识库及其所有文档记录
    def delete_knowledge_base(self, kb_id: str):
        # 连接到数据库
        conn = sqlite3.connect(str(self.db_path))
        # 先删除该知识库下的所有文档记录（外键约束要求）
        conn.execute("DELETE FROM kb_documents WHERE kb_id = ?", (kb_id,))
        # 再删除知识库本身
        conn.execute("DELETE FROM knowledge_bases WHERE kb_id = ?", (kb_id,))
        # 提交事务
        conn.commit()
        # 关闭数据库连接
        conn.close()

    # 列出所有知识库，按创建时间降序排列（select* 查询操作knowledge_bases）
    def list_knowledge_bases(self) -> List[dict]:
        # 连接到数据库
        conn = sqlite3.connect(str(self.db_path))
        # 查询所有知识库，按创建时间从新到旧排序
        cursor = conn.execute(
            "SELECT kb_id, name, description, created_at FROM knowledge_bases ORDER BY created_at DESC"
        )
        # 使用列表推导式将查询结果转为字典列表
        bases = [
            {
                "kb_id": row[0],
                "name": row[1],
                "description": row[2],
                "created_at": row[3],
            }
            for row in cursor.fetchall()
        ]
        # 关闭数据库连接
        conn.close()
        # 返回知识库列表
        return bases

    # 向指定知识库中添加一条文档记录（插入记录的操作kb_documents）
    def add_document(self, kb_id: str, filename: str, file_path: str, chunk_count: int):
        # 连接到数据库
        conn = sqlite3.connect(str(self.db_path))
        # 使用系统本地时间而非 SQLite 的 UTC 默认值
        local_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # 执行插入语句，记录文档的文件名、路径和切片数量
        conn.execute(
            "INSERT INTO kb_documents (kb_id, filename, file_path, chunk_count, uploaded_at) VALUES (?, ?, ?, ?, ?)",
            (kb_id, filename, file_path, chunk_count, local_now),
        )
        # 提交事务
        conn.commit()
        # 关闭数据库连接
        conn.close()

    # 获取指定知识库下的所有文档记录（select* 查询操作kb_documents）
    def get_documents(self, kb_id: str) -> List[dict]:
        # 连接到数据库
        conn = sqlite3.connect(str(self.db_path))
        # 查询该知识库的所有文档，按上传时间降序排列
        cursor = conn.execute(
            "SELECT doc_id, filename, file_path, chunk_count, uploaded_at FROM kb_documents WHERE kb_id = ? ORDER BY uploaded_at DESC",
            (kb_id,),
        )
        # 使用列表推导式将查询结果转为字典列表
        docs = [
            {
                "doc_id": row[0],
                "filename": row[1],
                "file_path": row[2],
                "chunk_count": row[3],
                "uploaded_at": row[4],
            }
            for row in cursor.fetchall()
        ]
        # 关闭数据库连接
        conn.close()
        # 返回文档列表
        return docs

    # 根据文档 ID 删除指定的文档记录
    def delete_document(self, doc_id: int):
        # 连接到数据库
        conn = sqlite3.connect(str(self.db_path))
        # 执行删除语句
        conn.execute("DELETE FROM kb_documents WHERE doc_id = ?", (doc_id,))
        # 提交事务
        conn.commit()
        # 关闭数据库连接
        conn.close()

    # 获取指定知识库中的文档总数
    def get_doc_count(self, kb_id: str) -> int:
        # 连接到数据库
        conn = sqlite3.connect(str(self.db_path))
        # 执行计数查询
        cursor = conn.execute(
            "SELECT COUNT(*) FROM kb_documents WHERE kb_id = ?", (kb_id,)
        )
        # 获取计数结果
        count = cursor.fetchone()[0]
        # 关闭数据库连接
        conn.close()
        # 返回文档总数
        return count
