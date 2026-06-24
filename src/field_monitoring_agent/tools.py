"""Tool schema and argument normalization.

The public sample exposes one tool: ``update_worker``. In the original
architecture, a LabVIEW-side MCP server receives this tool call, maps it to
monitoring-system data, and updates the LabVIEW UI/state.
"""

from __future__ import annotations

import json
from typing import Any


SAMPLE_WORKERS = ["작업자A", "작업자B", "작업자C", "작업자D"]
SAMPLE_LOCATIONS = ["현장A", "현장B", "현장C", "사무실"]
SAMPLE_STATUSES = ["출근", "휴가", "출장", "대기", "이석"]
SAMPLE_TASKS = ["점검", "셋업", "조립", "검사", "대기"]


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "update_worker",
            "description": (
                "Update a worker's information in a field monitoring system. "
                "Use this tool when the user wants to change a worker's status, "
                "current location, or task."
            ),
            "parameters": {
                "type": "object",
                "required": ["name", "field", "value"],
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Worker name. Examples: 작업자A, 작업자B, 작업자C, 작업자D.",
                    },
                    "field": {
                        "type": "string",
                        "description": (
                            "The worker field to update. "
                            "Use status for Korean 상태, 근태, or 출결. "
                            "Use location for Korean 위치 or 현재 위치. "
                            "Use task for Korean 업무, 작업 내용, 작업내용, 작업, or 일과."
                        ),
                        "enum": ["status", "location", "task"],
                    },
                    "value": {
                        "type": "string",
                        "description": (
                            "New value to set. "
                            "Examples: 출근, 휴가, 출장, 현장A, 현장B, 점검, 셋업."
                        ),
                    },
                },
            },
        },
    }
]


FIELD_MAP = {
    "상태": "status",
    "근태": "status",
    "출결": "status",
    "위치": "location",
    "현재위치": "location",
    "현재 위치": "location",
    "업무": "task",
    "작업": "task",
    "작업내용": "task",
    "작업 내용": "task",
    "일과": "task",
}


def normalize_tool_arguments(arguments: Any) -> dict[str, Any]:
    """Normalize Ollama tool arguments into a Python dictionary."""

    if isinstance(arguments, dict):
        return arguments

    if isinstance(arguments, str):
        try:
            parsed = json.loads(arguments)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Tool arguments are not valid JSON: {arguments}") from exc
        if not isinstance(parsed, dict):
            raise ValueError(f"Tool arguments JSON must be an object: {arguments}")
        return parsed

    raise ValueError(f"Unsupported tool arguments type: {type(arguments)}")


def normalize_update_worker_args(arguments: dict[str, Any]) -> dict[str, Any]:
    """Normalize Korean field labels into backend field identifiers."""

    normalized = dict(arguments)

    field = str(normalized.get("field", "")).strip()
    normalized["field"] = FIELD_MAP.get(field, field)
    normalized["name"] = str(normalized.get("name", "")).strip()
    normalized["value"] = str(normalized.get("value", "")).strip()

    return normalized


def validate_update_worker_args(arguments: dict[str, Any]) -> None:
    """Validate the minimum contract required by the LabVIEW MCP server."""

    name = str(arguments.get("name", "")).strip()
    field = str(arguments.get("field", "")).strip()
    value = str(arguments.get("value", "")).strip()

    if not name:
        raise ValueError("Missing required argument: name")
    if field not in {"status", "location", "task"}:
        raise ValueError("field must be one of: status, location, task")
    if not value:
        raise ValueError("Missing required argument: value")
