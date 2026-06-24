# Local LLM Field Monitoring AI Agent

로컬 LLM(Ollama)이 한국어 자연어 명령을 구조화된 Tool Call로 변환하고, Python Agent가 **LabVIEW에 구성된 MCP Server**로 JSON-RPC 요청을 전달하는 공개용 샘플 프로젝트입니다.

이 프로젝트는 제조/현장 모니터링 시스템에 **자연어 기반 AI 제어 인터페이스**를 붙이는 구조를 실험하기 위해 만들었습니다. 공개 저장소 업로드를 전제로 정리했으며, 실제 작업자 이름, 조직명, 현장명, 사내 포트/경로, 내부 시스템 정보는 모두 샘플 값으로 치환했습니다.

핵심은 단순 챗봇이 아니라, **사용자의 자연어 명령을 Tool Call로 변환하고 LabVIEW MCP Server가 실제 모니터링 데이터를 갱신하는 구조**입니다.

---

## 1. 프로젝트 개요

기존 모니터링 시스템은 보통 버튼, 입력창, 표 기반으로 데이터를 수정합니다. 이 샘플은 사용자가 다음과 같이 말하면,

```text
작업자A 상태를 휴가로 바꿔줘
작업자B 위치를 현장B로 변경해줘
작업자C 업무를 점검으로 바꿔줘
```

Ollama 로컬 LLM이 자연어를 아래와 같은 구조화된 Tool Call로 변환합니다.

```json
{
  "name": "update_worker",
  "arguments": {
    "name": "작업자A",
    "field": "status",
    "value": "휴가"
  }
}
```

이후 Python Agent가 LabVIEW MCP Server로 JSON-RPC `tools/call` 요청을 전송합니다. LabVIEW 쪽 MCP Server는 요청을 수신한 뒤 `update_worker` Tool을 실행하고, 작업자 상태/위치/업무 데이터를 갱신한 뒤 처리 결과를 반환합니다.

---

## 2. 전체 구성도

```mermaid
flowchart LR
    U[사용자\nCLI 또는 음성 명령] --> P[Python AI Agent]
    P --> O[Ollama Local LLM]
    O -->|Tool Call 생성| P
    P -->|JSON-RPC tools/call\nHTTP over TCP Socket| L[LabVIEW MCP Server]
    L -->|Tool Dispatch\nupdate_worker| M[LabVIEW Monitoring VI]
    M --> D[(작업자 상태/위치/업무 데이터)]
    D --> UI[LabVIEW 모니터링 화면 갱신]
    L -->|JSON-RPC Result| P
    P --> U
```

위 구조에서 역할은 다음과 같습니다.

| 구성 요소             | 역할                                                            |
| --------------------- | --------------------------------------------------------------- |
| 사용자                | CLI 또는 음성으로 자연어 명령 입력                              |
| Python AI Agent       | 사용자 입력을 Ollama에 전달하고 Tool Call 결과를 LabVIEW로 전송 |
| Ollama Local LLM      | 자연어 명령을 `update_worker` Tool Call로 변환                  |
| LabVIEW MCP Server    | Python으로부터 JSON-RPC 요청을 수신하고 LabVIEW 내부 기능 실행  |
| LabVIEW Monitoring VI | 작업자 정보 데이터 갱신 및 화면 반영                            |

---

## 3. LabVIEW MCP Server 연동 구조

이 저장소의 Python 코드는 LabVIEW를 직접 제어하지 않습니다. 실제 제어 지점은 **LabVIEW 내부에 구성한 MCP Server**입니다.

LabVIEW MCP Server는 다음 역할을 수행합니다.

1. TCP Listener 또는 HTTP 수신 루프로 Python 요청을 대기합니다.
2. Python Agent가 전송한 HTTP POST 요청을 수신합니다.
3. HTTP Body에서 JSON-RPC Payload를 파싱합니다.
4. `method`가 `tools/call`인지 확인합니다.
5. `params.name`이 `update_worker`이면 LabVIEW 내부 작업자 데이터 수정 로직을 실행합니다.
6. 작업자 상태, 위치, 업무 데이터를 수정합니다.
7. LabVIEW 화면을 갱신하고 필요 시 파일 저장 또는 내부 상태값을 갱신합니다.
8. JSON-RPC 응답을 Python Agent로 반환합니다.

즉, 전체 구조는 아래처럼 볼 수 있습니다.

```text
자연어 명령
→ Ollama Tool Call
→ Python JSON-RPC Client
→ LabVIEW MCP Server
→ LabVIEW 데이터/화면 갱신
```

이 저장소에는 공개용 Python Agent 코드만 포함되어 있으며, 실제 LabVIEW VI/CTL/프로젝트 파일은 포함하지 않습니다.

---

## 4. 핵심 흐름

```text
사용자 CLI/음성 입력
        ↓
Ollama 로컬 LLM
        ↓
update_worker Tool Call 생성
        ↓
Python Agent
        ↓
JSON-RPC tools/call 요청
        ↓
LabVIEW MCP Server
        ↓
LabVIEW 모니터링 시스템 데이터 갱신
        ↓
처리 결과 반환
```

이 저장소의 핵심은 특정 회사 시스템 자체가 아니라, **로컬 LLM과 LabVIEW 기반 제어/모니터링 시스템을 Tool Calling 방식으로 연결하는 패턴**입니다.

---

## 5. 주요 기능

- 한국어 자연어 명령 입력
- CLI 기반 대화형 실행
- 선택적 음성 명령 입력
- Ollama Tool Calling 기반 구조화 명령 생성
- LabVIEW MCP Server 대상 JSON-RPC `tools/call` 요청 전송
- TCP Socket 기반 HTTP 요청 직접 구성
- 한국어 필드명 정규화
  - `상태`, `근태`, `출결` → `status`
  - `위치`, `현재 위치` → `location`
  - `업무`, `작업`, `작업 내용`, `일과` → `task`
- 공개용 가명 데이터 적용

---

## 6. 사용 기술

| 구분           | 내용                                                     |
| -------------- | -------------------------------------------------------- |
| Language       | Python 3.10+                                             |
| Local LLM      | Ollama                                                   |
| Agent Pattern  | Tool Calling                                             |
| LabVIEW Side   | LabVIEW MCP Server, TCP Listener, JSON-RPC Tool Dispatch |
| Protocol       | JSON-RPC, HTTP over TCP Socket                           |
| Interface      | CLI, optional voice input                                |
| Optional Voice | `sounddevice`, `SpeechRecognition`                       |

---

## 7. 프로젝트 구조

```text
local-llm-field-monitoring-agent/
├─ README.md
├─ SECURITY_CHECKLIST.md
├─ LICENSE
├─ pyproject.toml
├─ .gitignore
└─ src/
   └─ field_monitoring_agent/
      ├─ __init__.py
      ├─ __main__.py
      ├─ agent.py       # Agent 핵심 흐름
      ├─ cli.py         # CLI 진입점
      ├─ clients.py     # Ollama / LabVIEW MCP Server 통신
      ├─ config.py      # 환경변수 기반 설정
      ├─ console.py     # 콘솔 UI 유틸
      ├─ tools.py       # Tool Schema / 인자 정규화
      └─ voice.py       # 선택적 음성 입력
```

---

## 8. 설치

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

기본 설치:

```bash
python -m pip install -e .
```

음성 입력 기능까지 사용할 경우:

```bash
python -m pip install -e .[voice]
```

---

## 9. 설정

기본값은 로컬 샘플 실행 기준으로 들어 있습니다.

| 환경변수              | 기본값                            | 설명                         |
| --------------------- | --------------------------------- | ---------------------------- |
| `OLLAMA_URL`          | `http://127.0.0.1:11434/api/chat` | Ollama Chat API 주소         |
| `OLLAMA_MODEL`        | `qwen3.6:latest`                  | 사용할 로컬 LLM 모델명       |
| `LABVIEW_MCP_HOST`    | `127.0.0.1`                       | LabVIEW MCP Server Host      |
| `LABVIEW_MCP_PORT`    | `3000`                            | LabVIEW MCP Server Port      |
| `LABVIEW_MCP_PATH`    | `/mcp/server`                     | LabVIEW MCP Server HTTP Path |
| `REQUEST_TIMEOUT_SEC` | `120`                             | Ollama 요청 타임아웃         |
| `SOCKET_TIMEOUT_SEC`  | `10`                              | LabVIEW TCP Socket 타임아웃  |
| `SHOW_DEBUG_LOG`      | `false`                           | Debug 로그 표시 여부         |

Windows PowerShell 예시:

```powershell
$env:OLLAMA_URL="http://127.0.0.1:11434/api/chat"
$env:OLLAMA_MODEL="qwen3.6:latest"
$env:LABVIEW_MCP_HOST="127.0.0.1"
$env:LABVIEW_MCP_PORT="3000"
$env:LABVIEW_MCP_PATH="/mcp/server"
```

macOS/Linux 예시:

```bash
export OLLAMA_URL="http://127.0.0.1:11434/api/chat"
export OLLAMA_MODEL="qwen3.6:latest"
export LABVIEW_MCP_HOST="127.0.0.1"
export LABVIEW_MCP_PORT="3000"
export LABVIEW_MCP_PATH="/mcp/server"
```

---

## 10. 실행 방법

대화형 CLI 실행:

```bash
python -m field_monitoring_agent
```

설치 후 콘솔 명령으로 실행:

```bash
field-monitoring-agent
```

단일 명령 실행:

```bash
python -m field_monitoring_agent "작업자A 상태를 휴가로 바꿔줘"
```

음성 입력:

```text
user> voice
```

---

## 11. 예시 명령

```text
작업자A 상태를 휴가로 바꿔줘
작업자B 위치를 현장B로 변경해줘
작업자C 업무를 점검으로 바꿔줘
작업자D 근태를 출장으로 바꿔줘
작업자A 현재 위치를 사무실로 변경해줘
```

---

## 12. Tool Call 예시

사용자 입력:

```text
작업자B 위치를 현장B로 변경해줘
```

LLM이 생성해야 하는 Tool Call:

```json
{
  "name": "update_worker",
  "arguments": {
    "name": "작업자B",
    "field": "location",
    "value": "현장B"
  }
}
```

Python Agent가 LabVIEW MCP Server로 보내는 JSON-RPC 요청:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "update_worker",
    "arguments": {
      "name": "작업자B",
      "field": "location",
      "value": "현장B"
    }
  }
}
```

LabVIEW MCP Server가 반환하는 응답 예시:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "작업자B 위치를 현장B로 변경했습니다."
      }
    ]
  }
}
```

---

## 13. LabVIEW 쪽 구현 계약

Python Agent는 아래 계약을 만족하는 LabVIEW MCP Server가 실행 중이라고 가정합니다.

### Endpoint

```text
POST /mcp/server HTTP/1.1
Content-Type: application/json; charset=utf-8
```

### JSON-RPC Method

```text
tools/call
```

### Tool Name

```text
update_worker
```

### Arguments

| 이름    | 타입   | 설명        | 예시                         |
| ------- | ------ | ----------- | ---------------------------- |
| `name`  | string | 작업자 이름 | `작업자A`                    |
| `field` | string | 수정할 필드 | `status`, `location`, `task` |
| `value` | string | 변경할 값   | `휴가`, `현장B`, `점검`      |

LabVIEW에서는 이 값을 받아 내부 데이터 구조에 매핑하면 됩니다.

```text
field = status   → 작업자 상태/근태 필드 수정
field = location → 작업자 위치 필드 수정
field = task     → 작업자 업무/작업내용 필드 수정
```

---

## 14. 공개용 처리 내용

이 저장소는 공개 포트폴리오 업로드를 위해 다음 항목을 제거하거나 샘플 값으로 바꿨습니다.

| 항목                              | 공개용 처리                                 |
| --------------------------------- | ------------------------------------------- |
| 제작자 실명                       | `Anonymous` 처리                            |
| 작업자 실명                       | `작업자A`, `작업자B`, `작업자C` 등으로 치환 |
| 실제 현장/공장명                  | `현장A`, `현장B`, `사무실` 등으로 치환      |
| 내부 포트/경로                    | 샘플 값과 환경변수 기반 설정으로 분리       |
| 내부 프로젝트 설명                | 범용적인 Field Monitoring 표현으로 수정     |
| LabVIEW 원본 VI/CTL/프로젝트 파일 | 저장소에서 제외                             |
| 로그/캡처/엑셀/녹음 파일          | 저장소에서 제외                             |

---

## 15. 주의사항

이 프로젝트는 공개용 샘플입니다. 실제 현장 데이터, 작업자 개인정보, 사내 네트워크 정보, 운영 시스템 파일은 포함하지 마세요.

또한 이 저장소에는 Python Agent만 포함되어 있습니다. 실제 LabVIEW MCP Server 구현 VI, CTL, 프로젝트 파일은 포함하지 않습니다. 실제 LabVIEW, PLC, HMI, MES, 사내 모니터링 시스템과 연결할 경우에는 각 시스템의 보안 정책, 인증 방식, 네트워크 접근 권한을 별도로 검토해야 합니다.
