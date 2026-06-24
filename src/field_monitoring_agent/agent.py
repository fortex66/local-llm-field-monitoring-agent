"""Core agent orchestration."""

from __future__ import annotations

import json
from typing import Any

from .clients import LabVIEWMCPClient, OllamaClient
from .config import AgentConfig
from .console import C, log, print_step
from .tools import TOOLS, normalize_tool_arguments, normalize_update_worker_args, validate_update_worker_args


SYSTEM_PROMPT = (
    "You are a local AI agent connected to a LabVIEW-based field monitoring system. "
    "You can update worker information by calling the LabVIEW MCP server. "
    "When the user asks to change a worker's status, current location, or task, "
    "you must call the update_worker tool. "
    "Map Korean words as follows: 상태/근태/출결 -> status, "
    "위치/현재 위치 -> location, 업무/작업 내용/작업내용/작업/일과 -> task. "
    "Do not answer manually when a LabVIEW tool call is needed. "
    "The only available tool is update_worker. "
    "After receiving the LabVIEW tool result, answer briefly in Korean. "
    "Use sample worker names such as 작업자A, 작업자B, 작업자C, 작업자D."
)


class FieldMonitoringAgent:
    """Local LLM agent that converts natural language into LabVIEW MCP calls."""

    def __init__(self, config: AgentConfig) -> None:
        self.config = config
        self.ollama = OllamaClient(config)
        self.labview_mcp = LabVIEWMCPClient(config)

    def run(self, user_prompt: str, *, show_details: bool = True) -> str:
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ]

        if show_details:
            print_step("Ollama 로컬 LLM에 자연어 명령 전달", user_prompt)

        first_payload = self._build_ollama_payload(messages)
        first_response = self.ollama.chat(first_payload)
        assistant_message = first_response.get("message", {})
        messages.append(assistant_message)

        tool_calls = assistant_message.get("tool_calls") or []
        if not tool_calls:
            content = assistant_message.get("content", "")
            return content or "모델이 Tool Call을 생성하지 않았습니다."

        for tool_call in tool_calls:
            tool_result = self._handle_tool_call(tool_call, show_details=show_details)
            function = tool_call.get("function", {})
            tool_name = str(function.get("name", ""))

            messages.append(
                {
                    "role": "tool",
                    "tool_name": tool_name,
                    "content": tool_result,
                }
            )

        final_payload = self._build_ollama_payload(messages)
        final_response = self.ollama.chat(final_payload)
        final_message = final_response.get("message", {})
        return str(final_message.get("content", ""))

    def _build_ollama_payload(self, messages: list[dict[str, Any]]) -> dict[str, Any]:
        return {
            "model": self.config.ollama_model,
            "messages": messages,
            "tools": TOOLS,
            "stream": False,
            "think": False,
        }

    def _handle_tool_call(self, tool_call: dict[str, Any], *, show_details: bool) -> str:
        function = tool_call.get("function", {})
        tool_name = str(function.get("name", ""))
        arguments = normalize_tool_arguments(function.get("arguments", {}))

        if tool_name == "update_worker":
            arguments = normalize_update_worker_args(arguments)
            validate_update_worker_args(arguments)

        if show_details:
            print_step(
                "Ollama Tool Call 생성",
                f"{tool_name} {json.dumps(arguments, ensure_ascii=False)}",
                color=C.YELLOW,
            )

        log(f"Tool call from Ollama: {tool_name} {arguments}", enabled=self.config.show_debug_log)

        if tool_name != "update_worker":
            return f"Unknown tool: {tool_name}"

        if show_details:
            print_step("LabVIEW MCP Server 호출", self.config.labview_mcp_url)

        tool_result = self.labview_mcp.call_tool(tool_name, arguments)

        if show_details:
            print_step("LabVIEW MCP Result", tool_result, color=C.GREEN)

        return tool_result
