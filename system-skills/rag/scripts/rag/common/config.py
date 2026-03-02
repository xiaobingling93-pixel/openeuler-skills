"""
Standalone config for RAG scripts.
Loads only from scripts/rag/config.toml and env vars.
"""
import os
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

_config: Optional[Dict[str, Any]] = None


def _get_rag_dir() -> str:
    """Return scripts/rag directory path."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_config() -> Dict[str, Any]:
    """Load from scripts/rag/config.toml and env vars."""
    global _config
    if _config is not None:
        return _config

    try:
        import toml
        config_path = os.path.join(_get_rag_dir(), "config.toml")
        if os.path.exists(config_path):
            data = toml.load(config_path)
        else:
            data = {}
    except ImportError:
        data = {}

    embedding = data.get("embedding", {}) or {}
    token = data.get("token", {}) or {}
    search = data.get("search", {}) or {}
    github = data.get("github", {}) or {}

    _config = {
        "embedding": {
            "type": os.getenv("RAG_EMBEDDING_TYPE", embedding.get("type", "openai")),
            "api_key": os.getenv("RAG_EMBEDDING_API_KEY", embedding.get("api_key", "")),
            "endpoint": os.getenv("RAG_EMBEDDING_ENDPOINT", embedding.get("endpoint", "")),
            "model_name": os.getenv("RAG_EMBEDDING_MODEL", embedding.get("model_name", "text-embedding-v4")),
            "timeout": int(os.getenv("RAG_EMBEDDING_TIMEOUT", embedding.get("timeout", 30))),
            "vector_dimension": int(os.getenv("RAG_VECTOR_DIM", embedding.get("vector_dimension", 1024))),
        },
        "token": {
            "model": token.get("model", "gpt-4"),
            "max_tokens": token.get("max_tokens", 8192),
            "default_chunk_size": token.get("default_chunk_size", 1024),
        },
        "search": {
            "default_top_k": search.get("default_top_k", 5),
            "max_top_k": search.get("max_top_k", 100),
        },
        "github": {
            "enabled": github.get("enabled", False),
            "token": os.getenv("GITHUB_TOKEN", github.get("token", "")),
            "issue_repos": github.get("issue_repos", ["raspberrypi/linux"]),
            "commit_repo": github.get("commit_repo", "torvalds/linux"),
            "default_online_top_k": github.get("default_online_top_k", 5),
            "max_candidates": github.get("max_candidates", 20),
            "request_timeout": github.get("request_timeout", 10),
            "rate_limit_delay": github.get("rate_limit_delay", 1),
        },
    }
    return _config


def _cfg() -> Dict[str, Any]:
    return _load_config()


def get_embedding_type() -> str:
    return _cfg()["embedding"]["type"]


def get_embedding_api_key() -> str:
    return _cfg()["embedding"]["api_key"]


def get_embedding_endpoint() -> str:
    return _cfg()["embedding"]["endpoint"]


def get_embedding_model_name() -> str:
    return _cfg()["embedding"]["model_name"]


def get_embedding_timeout() -> int:
    return _cfg()["embedding"]["timeout"]


def get_embedding_vector_dimension() -> int:
    return _cfg()["embedding"]["vector_dimension"]


def get_token_model() -> str:
    return _cfg()["token"]["model"]


def get_max_tokens() -> int:
    return _cfg()["token"]["max_tokens"]


def get_default_chunk_size() -> int:
    return _cfg()["token"]["default_chunk_size"]


def get_default_top_k() -> int:
    return _cfg()["search"]["default_top_k"]


def get_github_enabled() -> bool:
    return _cfg()["github"]["enabled"]


def get_github_token() -> str:
    return _cfg()["github"]["token"]


def get_github_issue_repos() -> list:
    return _cfg()["github"]["issue_repos"]


def get_github_commit_repo() -> str:
    return _cfg()["github"]["commit_repo"]


def get_github_default_online_top_k() -> int:
    return _cfg()["github"]["default_online_top_k"]


def get_github_max_candidates() -> int:
    return _cfg()["github"]["max_candidates"]


def get_github_request_timeout() -> int:
    return _cfg()["github"]["request_timeout"]


def get_github_rate_limit_delay() -> int:
    return _cfg()["github"]["rate_limit_delay"]


def reload_config():
    global _config
    _config = None
