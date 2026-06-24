import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(override=True)

BASE_DIR = Path(__file__).resolve().parent.parent

_CONFIG_MAP = {
    "OPENAI_API_KEY": ("OPENAI_API_KEY", ""),
    "OPENAI_BASE_URL": ("OPENAI_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
    "OPENAI_MODEL_NAME": ("OPENAI_MODEL_NAME", "qwen3-max"),
    "TONGYI_LLM_MODEL": ("TONGYI_LLM_MODEL", "qwen-max"),
    "EMBEDDING_MODEL": ("EMBEDDING_MODEL", "text-embedding-v4"),
    "VECTOR_STORE_TYPE": ("VECTOR_STORE_TYPE", "chroma"),
    "VECTOR_STORE_PATH": ("VECTOR_STORE_PATH", "./data/chroma_db"),
    "TOP_K": ("TOP_K", "5"),
    "CHUNK_SIZE": ("CHUNK_SIZE", "500"),
    "CHUNK_OVERLAP": ("CHUNK_OVERLAP", "100"),
    "AGENT_MAX_ITERATIONS": ("AGENT_MAX_ITERATIONS", "10"),
    "AGENT_TEMPERATURE": ("AGENT_TEMPERATURE", "0.7"),
    "DATABASE_PATH": ("DATABASE_PATH", "./data/sessions.db"),
    "UPLOAD_DIR": ("UPLOAD_DIR", "./data/uploads"),
}


def __getattr__(name):
    if name in _CONFIG_MAP:
        env_key, default = _CONFIG_MAP[name]
        if name in ("VECTOR_STORE_PATH", "DATABASE_PATH", "UPLOAD_DIR"):
            return BASE_DIR / os.getenv(env_key, default)
        if name in ("TOP_K", "CHUNK_SIZE", "CHUNK_OVERLAP", "AGENT_MAX_ITERATIONS"):
            return int(os.getenv(env_key, default))
        if name == "AGENT_TEMPERATURE":
            return float(os.getenv(env_key, default))
        return os.getenv(env_key, default)
    raise AttributeError(f"module 'config.settings' has no attribute {name!r}")
