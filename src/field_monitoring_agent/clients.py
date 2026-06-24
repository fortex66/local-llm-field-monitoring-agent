"""Network clients for Ollama and the LabVIEW MCP Server."""

from __future__ import annotations

import json
import socket
import urllib.error
import urllib.request
from typing import Any

from .config import AgentConfig


class OllamaClient:
    """Minimal client for Ollama's chat API."""

    def __init__(self, config: AgentConfig) -> None:
        self.config = config

    def chat(self, payload: dict[str, Any]) -> dict[str, Any]:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        request = urllib.request.Request(
            self.config.ollama_url,
            data=body,
            method="POST",
            headers={"Content-Type": "application/json"},
        )

        try:
            with urllib.request.urlopen(request, timeout=self.config.request_timeout_sec) as response:
                raw = response.read().decode("utf-8", errors="replace")
                return json.loads(raw)
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Cannot connect to Ollama: {exc}") from exc
        except json.JSONDecodeError as exc:
            raise RuntimeError("Ollama returned a non-JSON response") from exc


class LabVIEWMCPClient:
    """HTTP-over-socket client for a LabVIEW-hosted JSON-RPC MCP server.

    In this sample architecture, LabVIEW owns the MCP server side. Python does
    not directly edit the UI. Instead, Python builds an HTTP request containing
    a JSON-RPC ``tools/call`` payload and sends it to the LabVIEW TCP listener.
    LabVIEW parses the request, dispatches the tool, updates its monitoring
    data, and returns a JSON-RPC result.
    """

    def __init__(self, config: AgentConfig) -> None:
        self.config = config

    def call_tool(self, tool_name: str, arguments: dict[str, Any]) -> str:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments,
            },
        }
        response = self._post_json(payload)

        if "error" in response:
            return f"LabVIEW MCP server error: {response['error']}"

        result = response.get("result", {})
        content = result.get("content", [])

        if content and isinstance(content, list):
            first = content[0]
            if isinstance(first, dict) and first.get("type") == "text":
                return str(first.get("text", ""))

        return json.dumps(response, ensure_ascii=False)

    def _post_json(self, payload: dict[str, Any]) -> dict[str, Any]:
        body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

        request_header = (
            f"POST {self.config.labview_mcp_path} HTTP/1.1\r\n"
            f"Host: {self.config.labview_mcp_host}:{self.config.labview_mcp_port}\r\n"
            "User-Agent: local-llm-field-monitoring-agent/1.1.0\r\n"
            "Accept: application/json\r\n"
            "Content-Type: application/json; charset=utf-8\r\n"
            f"Content-Length: {len(body)}\r\n"
            "Connection: close\r\n"
            "\r\n"
        ).encode("ascii")

        raw_request = request_header + body

        with socket.create_connection(
            (self.config.labview_mcp_host, self.config.labview_mcp_port),
            timeout=self.config.socket_timeout_sec,
        ) as sock:
            sock.settimeout(self.config.socket_timeout_sec)
            sock.sendall(raw_request)

            chunks: list[bytes] = []
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                chunks.append(chunk)

        raw_response = b"".join(chunks)
        body_bytes = self._extract_http_body(raw_response)
        text = body_bytes.decode("utf-8", errors="replace").strip()

        if not text:
            raise RuntimeError("LabVIEW MCP Server returned an empty JSON body")

        try:
            return json.loads(text)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"LabVIEW MCP Server returned invalid JSON: {text[:300]}") from exc

    @staticmethod
    def _extract_http_body(raw_response: bytes) -> bytes:
        if not raw_response:
            raise RuntimeError("LabVIEW MCP Server returned an empty response")

        separators = [b"\r\n\r\n", b"\n\n", b"\\r\\n\\r\\n", b"\\n\\n"]
        for separator in separators:
            if separator in raw_response:
                _, body = raw_response.split(separator, 1)
                return body

        if raw_response.lstrip().startswith(b"{"):
            return raw_response

        raise RuntimeError(f"Cannot parse LabVIEW MCP HTTP response: {raw_response[:300]!r}")
