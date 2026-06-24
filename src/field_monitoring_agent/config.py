"""Configuration helpers.

Runtime values are read from environment variables so that the public
repository does not contain internal hostnames, ports, paths, model names, or
site-specific configuration.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AgentConfig:
    """Runtime configuration for the agent."""

    ollama_url: str
    ollama_model: str
    labview_mcp_host: str
    labview_mcp_port: int
    labview_mcp_path: str
    request_timeout_sec: int
    socket_timeout_sec: int
    show_debug_log: bool

    @property
    def labview_mcp_url(self) -> str:
        """Human-readable LabVIEW MCP endpoint URL."""
        return f"http://{self.labview_mcp_host}:{self.labview_mcp_port}{self.labview_mcp_path}"


def _get_int_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default

    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"Environment variable {name} must be an integer. Current value: {value!r}") from exc


def _get_bool_env(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def load_config() -> AgentConfig:
    """Load configuration from environment variables.

    The preferred names for the LabVIEW endpoint are ``LABVIEW_MCP_HOST``,
    ``LABVIEW_MCP_PORT``, and ``LABVIEW_MCP_PATH``.
    """

    return AgentConfig(
        ollama_url=os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/chat"),
        ollama_model=os.getenv("OLLAMA_MODEL", "qwen3.6:latest"),
        labview_mcp_host=os.getenv("LABVIEW_MCP_HOST", "127.0.0.1"),
        labview_mcp_port=_get_int_env("LABVIEW_MCP_PORT", 3000),
        labview_mcp_path=os.getenv("LABVIEW_MCP_PATH", "/mcp/server"),
        request_timeout_sec=_get_int_env("REQUEST_TIMEOUT_SEC", 120),
        socket_timeout_sec=_get_int_env("SOCKET_TIMEOUT_SEC", 10),
        show_debug_log=_get_bool_env("SHOW_DEBUG_LOG", False),
    )
