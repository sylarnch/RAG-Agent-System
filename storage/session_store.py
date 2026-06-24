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


# 定义会话存储类，使用 SQLite 持久化对话历史
class SessionStore:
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
        # 创建会话主表，用于存储会话元信息
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                name TEXT DEFAULT 'New Chat',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # 创建消息表，用于存储每一条对话消息
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
            )
        """)
        # 提交事务使建表生效
        conn.commit()
        # 关闭数据库连接
        conn.close()

    # 创建一个新的会话记录
    def create_session(self, session_id: str, name: str = "New Chat") -> bool:
        # 连接到数据库
        conn = sqlite3.connect(str(self.db_path))
        # 使用 try 捕获可能的主键冲突异常
        try:
            # 使用系统本地时间而非 SQLite 的 UTC 默认值
            local_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            # 执行插入语句，使用参数化查询防止 SQL 注入
            conn.execute(
                "INSERT INTO sessions (session_id, name, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (session_id, name, local_now, local_now),
            )
            # 提交事务
            conn.commit()
            # 创建成功返回 True
            return True
        # 捕获唯一主键冲突异常
        except sqlite3.IntegrityError:
            # 会话 ID 已存在，返回 False
            return False
        # 最终块，保证连接一定会被关闭
        finally:
            # 关闭数据库连接
            conn.close()

    # 向指定会话中保存一条消息
    def save_message(self, session_id: str, role: str, content: str):
        # 连接到数据库
        conn = sqlite3.connect(str(self.db_path))
        # 使用系统本地时间而非 SQLite 的 UTC 默认值
        local_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # 向消息表中插入一条记录
        conn.execute(
            "INSERT INTO messages (session_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            (session_id, role, content, local_now),
        )
        # 更新会话的最后活动时间
        conn.execute(
            "UPDATE sessions SET updated_at = ? WHERE session_id = ?",
            (local_now, session_id),
        )
        # 提交事务
        conn.commit()
        # 关闭数据库连接
        conn.close()

    # 获取指定会话的全部消息
    def get_messages(self, session_id: str) -> List[dict]:
        # 连接到数据库
        conn = sqlite3.connect(str(self.db_path))
        # 查询该会话的所有消息，按 id 升序排列
        cursor = conn.execute(
            "SELECT role, content, created_at FROM messages WHERE session_id = ? ORDER BY id",
            (session_id,),
        )
        # 使用列表推导式将查询结果转为字典列表
        messages = [
            {"role": row[0], "content": row[1], "created_at": row[2]}
            for row in cursor.fetchall()
        ]
        # 关闭数据库连接
        conn.close()
        # 返回消息列表
        return messages

    # 列出所有会话，按更新时间降序排列
    def list_sessions(self) -> List[dict]:
        # 连接到数据库
        conn = sqlite3.connect(str(self.db_path))
        # 查询所有会话，按更新时间从新到旧排序
        cursor = conn.execute(
            "SELECT session_id, name, created_at, updated_at FROM sessions ORDER BY updated_at DESC"
        )
        # 使用列表推导式将查询结果转为字典列表
        sessions = [
            {
                "session_id": row[0],
                "name": row[1],
                "created_at": row[2],
                "updated_at": row[3],
            }
            for row in cursor.fetchall()
        ]
        # 关闭数据库连接
        conn.close()
        # 返回会话列表
        return sessions

    # 删除指定会话及其所有消息
    def delete_session(self, session_id: str):
        # 连接到数据库
        conn = sqlite3.connect(str(self.db_path))
        # 先删除该会话下的所有消息（外键约束要求）
        conn.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
        # 再删除会话本身
        conn.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
        # 提交事务
        conn.commit()
        # 关闭数据库连接
        conn.close()

    # 更新指定会话的名称
    def update_session_name(self, session_id: str, name: str):
        # 连接到数据库
        conn = sqlite3.connect(str(self.db_path))
        # 使用系统本地时间而非 SQLite 的 UTC 默认值
        local_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # 执行更新语句，同时更新名称和活动时间
        conn.execute(
            "UPDATE sessions SET name = ?, updated_at = ? WHERE session_id = ?",
            (name, local_now, session_id),
        )
        # 提交事务
        conn.commit()
        # 关闭数据库连接
        conn.close()
