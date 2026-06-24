"""Command-line interface."""

from __future__ import annotations

import sys

from .agent import FieldMonitoringAgent
from .config import AgentConfig, load_config
from .console import C, enable_windows_ansi, line
from .voice import recognize_voice_ko


def print_banner(config: AgentConfig) -> None:
    print()
    print(f"{C.CYAN}{line('═')}{C.RESET}")
    print(f"{C.BOLD}{C.WHITE}  Local LLM Field Monitoring AI Agent{C.RESET}")
    print(f"{C.GRAY}  Natural Language  →  Ollama Tool Call  →  LabVIEW MCP Server{C.RESET}")
    print(f"{C.CYAN}{line('═')}{C.RESET}")
    print()
    print(f"{C.BOLD}  연결 정보{C.RESET}")
    print(f"  • Ollama Model : {C.YELLOW}{config.ollama_model}{C.RESET}")
    print(f"  • Ollama API   : {C.YELLOW}{config.ollama_url}{C.RESET}")
    print(f"  • LabVIEW MCP : {C.YELLOW}{config.labview_mcp_url}{C.RESET}")
    print()
    print(f"{C.BOLD}  사용 예시{C.RESET}")
    print("  • 작업자A 상태를 휴가로 바꿔줘")
    print("  • 작업자B 위치를 현장B로 변경해줘")
    print("  • 작업자C 업무를 점검으로 바꿔줘")
    print()
    print(f"{C.BOLD}  명령어{C.RESET}")
    print(f"  • {C.GREEN}voice{C.RESET} 또는 {C.GREEN}v{C.RESET} : 음성 명령 입력")
    print(f"  • {C.GREEN}demo{C.RESET}        : 예시 명령 출력")
    print(f"  • {C.GREEN}help{C.RESET}        : 도움말")
    print(f"  • {C.GREEN}exit{C.RESET}        : 종료")
    print()


def print_help() -> None:
    print()
    print(f"{C.CYAN}{line()}{C.RESET}")
    print(f"{C.BOLD}도움말{C.RESET}")
    print()
    print("이 프로그램은 한국어 자연어 명령을 Ollama 로컬 LLM에 전달하고,")
    print("LLM이 Tool Call을 생성하면 Python Agent가 LabVIEW MCP Server로 JSON-RPC 요청을 전송합니다.")
    print()
    print(f"{C.BOLD}지원하는 수정 항목{C.RESET}")
    print("  • 상태 / 근태 / 출결       → status")
    print("  • 위치 / 현재 위치         → location")
    print("  • 업무 / 작업 / 작업 내용  → task")
    print()
    print(f"{C.BOLD}예시{C.RESET}")
    print("  작업자A 상태를 휴가로 바꿔줘")
    print("  작업자B 위치를 현장B로 변경해줘")
    print("  작업자C 업무를 점검으로 바꿔줘")
    print()
    print(f"{C.BOLD}음성 모드{C.RESET}")
    print("  voice 또는 v 입력 후 마이크에 명령을 말하면 됩니다.")
    print("  음성 인식 라이브러리가 없으면 CLI 모드로 사용하면 됩니다.")
    print(f"{C.CYAN}{line()}{C.RESET}")
    print()


def print_demo_commands() -> None:
    print()
    print(f"{C.CYAN}{line()}{C.RESET}")
    print(f"{C.BOLD}추천 시연 명령{C.RESET}")
    print()
    print(f"  1) {C.YELLOW}작업자A 상태를 휴가로 바꿔줘{C.RESET}")
    print("     → 작업자A의 상태 필드가 휴가로 변경")
    print()
    print(f"  2) {C.YELLOW}작업자B 위치를 현장B로 변경해줘{C.RESET}")
    print("     → 작업자B의 위치 필드가 현장B로 변경")
    print()
    print(f"  3) {C.YELLOW}작업자C 업무를 점검으로 바꿔줘{C.RESET}")
    print("     → 작업자C의 업무 필드가 점검으로 변경")
    print()
    print(f"{C.CYAN}{line()}{C.RESET}")
    print()


def run_voice_once(agent: FieldMonitoringAgent) -> None:
    text = recognize_voice_ko()
    if not text:
        return

    try:
        answer = agent.run(text, show_details=True)
        print(f"{C.BOLD}{C.GREEN}assistant>{C.RESET} {answer}")
    except Exception as exc:
        print(f"{C.RED}[ERROR] {exc}{C.RESET}")


def run_single_command_from_args(agent: FieldMonitoringAgent) -> None:
    prompt = " ".join(sys.argv[1:])
    answer = agent.run(prompt, show_details=True)
    print()
    print(f"{C.BOLD}{C.GREEN}assistant>{C.RESET} {answer}")


def run_interactive_cli(agent: FieldMonitoringAgent, config: AgentConfig) -> None:
    print_banner(config)

    while True:
        try:
            prompt = input(f"{C.BOLD}{C.BLUE}user>{C.RESET} ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            print(f"{C.GRAY}종료합니다.{C.RESET}")
            break

        if not prompt:
            continue

        command = prompt.lower()

        if command in {"exit", "quit", "q"}:
            print(f"{C.GRAY}종료합니다.{C.RESET}")
            break

        if command in {"help", "h", "?"}:
            print_help()
            continue

        if command in {"demo", "d"}:
            print_demo_commands()
            continue

        if command in {"voice", "v", "음성"}:
            run_voice_once(agent)
            print()
            continue

        try:
            print()
            answer = agent.run(prompt, show_details=True)
            print()
            print(f"{C.BOLD}{C.GREEN}assistant>{C.RESET} {answer}")
            print()
        except Exception as exc:
            print(f"{C.RED}[ERROR] {exc}{C.RESET}")
            print()


def main() -> None:
    enable_windows_ansi()
    config = load_config()
    agent = FieldMonitoringAgent(config)

    if len(sys.argv) > 1:
        try:
            run_single_command_from_args(agent)
        except Exception as exc:
            print(f"{C.RED}[ERROR] {exc}{C.RESET}")
        return

    run_interactive_cli(agent, config)


if __name__ == "__main__":
    main()
