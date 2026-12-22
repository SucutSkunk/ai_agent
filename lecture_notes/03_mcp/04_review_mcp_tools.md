# MCP와 외부 도구 연동

> 구분: 복습자료
>
> ✏️ 표시는 원문을 수정하거나 보충한 부분입니다. 전체 수정 내역은 문서 끝에 있습니다.

## 1. MCP의 개념과 필요한 이유

### 1-1. MCP란?

앞선 2장에서는 Tool Calling을 이용하여 LLM이 Python 함수를 선택하고, 실행 결과를 활용하도록 구성했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는" → "앞선 2장에서는"

예를 들어 매출 데이터를 분석하는 AI를 개발한다면 다음과 같은 도구를 제공할 수 있습니다.

| 도구 | 수행 작업 |
| --- | --- |
| `get_sales_data()` | 매출 데이터 조회 |
| `calculate_growth()` | 매출 증감률 계산 |
| `get_inventory_status()` | 상품군별 재고 조회 |

기존 Tool Calling에서는 Python 함수를 작성하고, LLM에 도구 정보를 제공한 뒤 애플리케이션에서 실제 함수를 실행했습니다.

하지만 여러 AI 애플리케이션이 동일한 외부 기능을 사용하려면 어떻게 해야 할까요?

예를 들어 다음 세 애플리케이션이 모두 사내 매출 데이터를 조회해야 한다고 가정하겠습니다.

- 데이터 분석 챗봇
- 업무용 AI Assistant
- 개발용 AI 도구

각 애플리케이션에서 별도의 연결 코드를 작성하면 동일한 기능을 반복적으로 구현하거나 관리해야 할 수 있습니다.

이러한 외부 기능을 공통된 방식으로 제공하기 위한 기술이 MCP입니다.

**MCP(Model Context Protocol)는 AI 애플리케이션과 외부 데이터·도구 사이의 연결을 표준화하는 개방형 프로토콜입니다.**

MCP를 이용하면 외부 기능을 MCP Server에서 제공하고, MCP를 지원하는 AI 애플리케이션이 해당 기능을 조회하고 호출할 수 있습니다.

### 1-2. MCP를 이용한 도구 재사용

**기존 직접 연동 방식**

```text
데이터 분석 챗봇 ── 자체 연결 코드 ── 매출 DB

업무용 AI ─────── 자체 연결 코드 ── 매출 DB

개발용 AI ─────── 자체 연결 코드 ── 매출 DB
```

**MCP 기반 연동 방식**

```text
데이터 분석 챗봇 ──┐
                  │
업무용 AI ────────┼── MCP Server ── 매출 DB
                  │
개발용 AI ────────┘
```

여러 애플리케이션에서 동일한 MCP Server의 기능을 사용할 수 있습니다.

다만 실제로는 각 애플리케이션에서 MCP 연결 설정과 인증·권한 관리가 필요할 수 있습니다.

MCP의 목적은 모든 연결 작업을 없애는 것이 아니라, 외부 도구를 제공하고 사용하는 방법을 표준화하는 것입니다.

---

## 2. MCP Host·Client·Server의 구조

MCP는 AI 애플리케이션과 외부 기능 사이의 역할을 세 가지 구성 요소로 구분합니다.

### 2-1. 주요 구성 요소

| 구성 요소 | 정의 | 주요 역할 |
| --- | --- | --- |
| MCP Host | MCP 연결을 관리하는 AI 애플리케이션 | 사용자·LLM과 상호작용하고 실행 흐름 관리 |
| MCP Client | MCP Server와 통신하는 구성 요소 | 기능 조회·도구 실행 요청·결과 수신 |
| MCP Server | 도구와 데이터 등의 기능을 제공하는 프로그램 | 실제 데이터 조회·계산 등 수행 |

예를 들어 사용자가 다음과 같이 요청했다고 가정하겠습니다.

**"매출이 가장 많이 감소한 상품군을 찾고 재고 상태도 확인해 주세요."**

매출과 재고 시스템을 각각 MCP Server로 제공한다면 다음과 같이 연결할 수 있습니다.

```text
                사용자
                  ↓
            MCP Host
          (AI Assistant)
                  │
          ┌───────┴───────┐
          ↓               ↓
      MCP Client A    MCP Client B
          ↓               ↓
      매출 MCP Server  재고 MCP Server
          ↓               ↓
        매출 DB          재고 DB
```

일반적으로 하나의 MCP Host는 여러 MCP Client를 관리할 수 있으며, 각 Client는 해당 MCP Server와 연결됩니다.

> ✏️ **[보충]** Client는 Host와 별개의 프로그램이 아니라 **Host 안에 들어 있는 연결 객체**입니다. Python 코드로 보면 `async with Client(...) as client:` 하나가 Client 하나이고, Server가 두 개면 이 객체도 두 개 만듭니다. 실제 코드는 1강 2절 7번(`mcp_multi_server_demo.py`)을 참고하세요.

### 2-2. 실제 실행 흐름

이 요청을 처리하는 과정은 다음과 같습니다.

1. MCP Host가 MCP Client를 통해 각 Server에서 사용할 수 있는 도구 정보를 확인합니다.
2. MCP Host가 사용자 질문과 사용 가능한 도구 정보를 LLM에 전달합니다.
3. LLM이 매출 분석 도구가 필요하다고 판단합니다.
4. MCP Host가 MCP Client A를 통해 매출 MCP Server에 도구 실행을 요청합니다.
5. 매출 MCP Server가 데이터를 조회·분석하고 결과를 반환합니다.
6. MCP Host가 실행 결과를 LLM에 전달합니다.
7. LLM이 확인된 상품군의 재고 조회가 필요하다고 판단합니다.
8. MCP Host가 MCP Client B를 통해 재고 MCP Server에 도구 실행을 요청합니다.
9. 재고 조회 결과를 LLM에 전달하고, LLM이 두 결과를 바탕으로 최종 답변을 생성합니다.

이때 LLM이 어떤 도구를 사용할지 판단하는 과정과 MCP Client가 Server에 실제 실행을 요청하는 과정은 서로 다릅니다.

또한 MCP Server는 반드시 LLM을 직접 실행해야 하는 것은 아닙니다.

외부 기능을 제공하는 것만으로도 MCP Server가 될 수 있습니다.

> ✏️ **[보충]** 7번에서 재고 조회의 입력(상품군)이 5번 결과에 달려 있으므로, 2장 복습자료 3-2의 반복 Tool Calling과 같은 구조입니다. Host가 두 도구를 한꺼번에 실행하지 않고 **결과를 본 뒤** 다음 도구를 요청해야 합니다.

---

## 3. MCP에서 제공하는 Tools·Resources·Prompts

MCP Server는 대표적으로 세 가지 종류의 기능을 제공할 수 있습니다.

| 구분 | 정의 | 예시 |
| --- | --- | --- |
| Tools | 호출하여 특정 작업을 실행할 수 있는 기능 | 매출 조회, 재고 확인, 계산 |
| Resources | AI 애플리케이션이 읽고 참고할 수 있는 데이터 | 문서, CSV 내용, DB 스키마 |
| Prompts | 특정 작업에 활용할 수 있도록 미리 정의한 프롬프트 템플릿 | 분석 보고서 작성 지침 |

### 3-1. Tools

Tools는 실제 작업을 수행하는 기능입니다.

예를 들어 `get_sales_change`라는 도구가 있다면 특정 상품군의 매출 증감률을 계산할 수 있습니다.

**입력 예시**

```json
{
  "category": "의류"
}
```

**실행 결과 예시**

```json
{
  "category": "의류",
  "growth_rate": -30.0
}
```

> ✏️ **[보충]** 6절 코드로 실제로 실행하면 위 결과에 `"status": "success"`가 하나 더 붙습니다. 위 예시는 설명을 위해 핵심 필드만 남긴 것입니다. (6-2 실행 확인 참고)

### 3-2. Resources

Resources는 AI 애플리케이션이 읽거나 참고할 수 있도록 제공하는 데이터입니다.

예를 들어 다음과 같은 정보를 제공할 수 있습니다.

- 사내 업무 규정
- 데이터베이스 테이블과 컬럼 설명
- 분석 결과 파일

MCP에서 Resource는 **URI(Uniform Resource Identifier)**를 통해 식별합니다.

> ✏️ **[실행 확인]** 7절의 Everything Server가 실제로 주는 Resource URI는 `demo://resource/static/document/architecture.md`, `demo://resource/collection/summer-specials` 같은 형식입니다. `demo://` 부분은 Server가 정한 이름이고, 꼭 `http://`나 파일 경로일 필요는 없습니다.

### 3-3. Prompts

Prompts는 특정 작업에 필요한 지시사항이나 메시지를 미리 정의한 템플릿입니다.

예를 들어 매출 분석 보고서 작성용 Prompt를 제공할 수 있습니다.

```text
제공된 매출 데이터를 분석하여
전체 매출 변화와 주요 상품군별 변화를 요약하세요.

확인되지 않은 매출 변화의 원인은 단정하지 마세요.
```

Tools는 **기능 실행**, Resources는 **데이터 제공**, Prompts는 **작업용 지시사항 제공**이라는 차이를 기억하면 됩니다.

하나의 MCP Server가 세 종류의 기능을 모두 제공해야 하는 것은 아닙니다.

> ✏️ **[보충]** 6절에서 직접 만든 Server는 Tool 하나만 제공하고, 7절의 Everything Server는 세 가지를 모두 제공합니다. 어떤 기능을 제공하는지는 연결 후 `client.server_capabilities`의 `tools`·`resources`·`prompts`가 `None`인지로 먼저 확인할 수 있습니다. (2강 1절 9번 보충 참고)

---

## 4. 기존 Tool Calling과 MCP의 차이

### 4-1. 직접 Tool Calling

앞선 2장에서는 Python 함수에 대한 Tool Schema를 직접 정의하고, LLM이 해당 함수를 호출하도록 연결했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는" → "앞선 2장에서는"

**처리 흐름**

```text
사용자 질문
    ↓
LLM
    ↓
Tool Calling 요청
    ↓
Python 애플리케이션
    ↓
Python 함수 실행
    ↓
function_call_output
    ↓
LLM 최종 답변
```

이 방식에서는 애플리케이션이 Tool Schema 정의와 함수 실행 연결을 직접 관리합니다.

### 4-2. MCP 기반 Tool Calling

MCP를 이용하는 경우에는 실제 기능을 MCP Server에서 제공할 수 있습니다.

**처리 흐름**

```text
사용자 질문
    ↓
MCP Host에서 질문과 도구 정보를 LLM에 전달
    ↓
LLM의 도구 호출 요청 생성
    ↓
MCP Host의 실행 제어 로직
    ↓
MCP Client
    ↓
MCP Server
    ↓
실제 Python 함수 또는 외부 시스템 실행
    ↓
MCP Client에 결과 반환
    ↓
MCP Host에서 LLM에 결과 전달
    ↓
LLM 최종 답변
```

이때 MCP를 통한 도구 연결과 LLM의 Tool Calling을 함께 사용할 수 있습니다.

### 4-3. 핵심 차이 비교

| 구분 | 직접 Tool Calling | MCP 활용 |
| --- | --- | --- |
| 주요 목적 | LLM과 도구 실행 연결 | 외부 도구 제공·연결 표준화 |
| 도구 정보 | Tool Schema 등을 애플리케이션에서 직접 정의 | MCP Server에서 도구 정보를 제공하고 애플리케이션에서 활용 |
| 실제 도구 실행 | 애플리케이션이 직접 연결 | MCP Client·Server를 통해 요청 |
| 도구 재사용 | 앱별 연결 구현이 필요할 수 있음 | MCP 지원 앱에서 공통으로 활용 가능 |
| 대표적인 활용 | 한 애플리케이션에서 Python 함수 호출 | 여러 AI 앱이 공통 도구 활용 |

MCP Server는 도구의 이름, 설명, 입력 구조 등의 정보를 제공합니다.

LLM의 Tool Calling과 연결하는 경우에는 이러한 도구 정보를 사용하는 LLM API의 Tool Schema 형식에 맞게 변환하여 전달할 수 있습니다. 이를 지원하는 API나 프레임워크에서는 변환 및 연결 과정을 자동으로 처리할 수도 있습니다.

> ✏️ **[보충]** "변환"이 그대로 복사로 끝나지 않는 경우가 있습니다. 예를 들어 OpenAI의 strict 모드는 모든 속성을 `required`에 넣어야 하는데, MCP Server가 주는 `input_schema`에는 선택 매개변수가 `required`에 없는 경우가 많습니다. (2강 2절 3번 보충 참고) 변환하는 코드 예시는 참고자료 9절의 `host.py`에 있습니다.

여기서 가장 중요한 점은 **MCP가 Tool Calling을 대체하는 기술이 아니라는 것**입니다.

Tool Calling은 LLM이 도구 사용을 요청하는 기능이고, MCP는 외부 도구를 제공하고 연결하는 프로토콜입니다.

또한 MCP를 이용하여 Python 코드에서 직접 도구를 실행할 수도 있습니다.

따라서 MCP를 사용했다고 해서 반드시 AI Agent가 되는 것도 아닙니다.

---

## 5. MCP Server 연결과 도구 탐색

### 5-1. 직접 개발한 Server와 기존 Server

MCP Server는 직접 개발할 수도 있고 다른 개발자가 제공하는 Server를 사용할 수도 있습니다.

| 구분 | 설명 | 활용 상황 |
| --- | --- | --- |
| 직접 개발한 MCP Server | 필요한 도구를 Python 등으로 구현하여 제공 | 사내 전용 분석 기능 |
| 기존 MCP Server | 이미 제공되는 Server에 연결하여 기능 사용 | 파일 조회, 기존 외부 서비스 연동 |

예를 들어 사내에서만 사용하는 특별한 분석 기능이 필요하다면 MCP Server를 직접 구현할 수 있습니다.

반면 이미 필요한 파일 조회 기능을 제공하는 MCP Server가 있다면 이를 재사용할 수 있습니다.

### 5-2. STDIO와 Streamable HTTP

MCP Client와 Server는 여러 통신 방식을 사용할 수 있습니다.

| 구분 | STDIO | Streamable HTTP |
| --- | --- | --- |
| 통신 방식 | 표준 입력·출력 | HTTP |
| 대표 환경 | 로컬 프로그램 | 원격 또는 네트워크 서비스 |
| 연결 정보 | 실행 명령어·인수 | MCP Server URL |
| 예시 | 로컬 파일 조회 도구 | 원격 업무 시스템 |

**STDIO**

MCP Client가 로컬 MCP Server 프로그램을 실행하고 표준 입력과 출력으로 통신하는 방식입니다.

**Streamable HTTP**

네트워크를 통해 MCP Server의 URL에 연결하는 방식입니다.

두 방식은 메시지를 전달하는 방법이 다르지만 MCP 도구를 조회하고 실행한다는 기본 원리는 같습니다.

> ✏️ **[보충]** 6절의 `Client(mcp)`는 두 방식 어디에도 속하지 않는 **메모리 내 연결**입니다. 같은 프로그램 안의 Server 객체에 바로 연결하므로 테스트·학습용으로 편하지만, 다른 애플리케이션은 이 Server에 접속할 수 없습니다. (1강 1절 6번 보충 참고) 7절은 STDIO 방식입니다.

### 5-3. 도구 탐색과 실제 호출

MCP에서는 사용 가능한 도구를 확인하는 과정과 실제 도구를 실행하는 과정을 구분합니다.

| 구분 | MCP 메서드 | 역할 |
| --- | --- | --- |
| 도구 목록 | `tools/list` | 제공되는 Tools 확인 |
| 도구 실행 | `tools/call` | 특정 Tool 실행 |
| Resource 목록 | `resources/list` | 제공되는 데이터 확인 |
| Resource 읽기 | `resources/read` | 특정 데이터 내용 확인 |
| Prompt 목록 | `prompts/list` | 제공되는 Prompt 확인 |
| Prompt 조회 | `prompts/get` | 특정 Prompt 내용 확인 |

Python MCP SDK를 사용하는 경우 다음과 같은 메서드를 활용할 수 있습니다.

```python
# 제공 도구 확인
tools = await client.list_tools()

# 특정 도구 실행
result = await client.call_tool(
    "get_sales_change",
    {"category": "의류"}
)
```

`list_tools()`는 Server에서 제공하는 도구의 이름과 설명, 입력 구조 등을 확인하는 데 사용합니다.

`call_tool()`은 해당 도구의 실제 실행을 요청합니다.

> ✏️ **[보충]** 위 표의 MCP 메서드와 Python SDK(`mcp` 2.3.0) 메서드는 다음처럼 짝지어집니다.
>
> | MCP 메서드 | Python SDK | 결과에서 꺼내는 속성 |
> | --- | --- | --- |
> | `tools/list` | `list_tools()` | `.tools` |
> | `tools/call` | `call_tool(name, arguments)` | `.is_error`, `.content`, `.structured_content` |
> | `resources/list` | `list_resources()` | `.resources` |
> | `resources/read` | `read_resource(uri)` | `.contents` |
> | `prompts/list` | `list_prompts()` | `.prompts` |
> | `prompts/get` | `get_prompt(name, arguments)` | `.messages` |
>
> 목록 결과에 `next_cursor`가 있으면 나머지를 이어서 받아야 합니다. (2강 1절 6번 보충 참고)

---

## 6. Python 실습 — 직접 작성한 MCP Server 호출하기

이번에는 간단한 매출 분석 함수를 MCP 도구로 등록하고, Client를 통해 호출하겠습니다.

실습 과정은 다음과 같습니다.

```text
MCP Server 생성 → Python 함수 등록 → Client 연결 → 도구 목록 확인 → 도구 실행 → 결과 확인
```

### 6-1. 실행 환경

Python 3.11 이상 환경에서 다음 패키지를 설치합니다.

```bash
uv add "mcp[cli]>=2,<3"
```

> ✏️ **[보충]** 이 프로젝트에는 이미 `pyproject.toml`에 `mcp[cli]>=2,<3`이 들어 있고 `mcp` 2.3.0이 설치되어 있어서 다시 설치하지 않아도 됩니다. 프로젝트 자체는 Python 3.14 이상으로 설정되어 있습니다(`requires-python = ">=3.14"`).

### 6-2. 전체 실행 코드

```python
import asyncio

from mcp import Client
from mcp.server import MCPServer

# 1. MCP Server 생성
mcp = MCPServer("sales-analysis")

# 2. 가상 매출 데이터
sales_data = {
    "의류": {"previous": 10000000, "current": 7000000},
    "전자제품": {"previous": 8000000, "current": 8500000},
    "생활용품": {"previous": 5000000, "current": 4500000}
}

# 3. MCP 도구 등록
@mcp.tool()
def get_sales_change(category: str) -> dict:
    """지정한 상품군의 매출 증감률을 계산합니다."""

    if category not in sales_data:
        return {
            "status": "error",
            "message": "존재하지 않는 상품군입니다."
        }

    values = sales_data[category]

    previous = values["previous"]
    current = values["current"]

    growth_rate = (
        (current - previous) / previous * 100
    )

    return {
        "status": "success",
        "category": category,
        "growth_rate": round(growth_rate, 2)
    }

# 4. MCP Client 연결 및 실행
async def main():
    async with Client(mcp) as client:

        # Server가 제공하는 도구 목록
        tools = await client.list_tools()

        print("=== 도구 목록 ===")

        for tool in tools.tools:
            print(tool.name)
            print(tool.description)

        # 실제 도구 호출
        result = await client.call_tool(
            "get_sales_change",
            {"category": "의류"}
        )

        print("\n=== 실행 결과 ===")
        print("도구 실행 오류:", result.is_error)

        for content in result.content:
            if content.type == "text":
                print(content.text)

# 5. 실행
asyncio.run(main())
```

> ✏️ **[실행 확인]** 위 코드를 그대로 `mcp` 2.3.0(Python 3.14)으로 실행했습니다(2026-12-22).
> ```text
> === 도구 목록 ===
> get_sales_change
> 지정한 상품군의 매출 증감률을 계산합니다.
>
> === 실행 결과 ===
> 도구 실행 오류: False
> {
>   "status": "success",
>   "category": "의류",
>   "growth_rate": -30.0
> }
> ```
> - `dict`를 반환하면 SDK가 JSON 문자열로 바꿔 `TextContent` 하나에 담아 줍니다. 그래서 출력이 들여쓰기된 JSON 모양입니다.
> - `-> dict`로만 표시한 도구는 `structured_content`가 `None`이고 출력 스키마(`output_schema`)도 `None`입니다. (1강 2절 7번 ⑧과 같은 결과)
> - `{"category": "가구"}`처럼 없는 상품군을 넣으면 `도구 실행 오류: False`인데 내용은 `"status": "error"`입니다. 9-1에서 말하는 "업무 오류를 정상적인 반환값으로 전달하는" 경우를 바로 이 코드로 볼 수 있습니다.

> ✏️ **[보충]** 노트북에서는 마지막 줄의 `asyncio.run(main())` 대신 `await main()`으로 실행합니다. 노트북은 이미 이벤트 루프가 돌고 있어서 `asyncio.run()`을 쓰면 오류가 납니다.

### 6-3. 코드 설명

**① MCP Server 생성**

`MCPServer("sales-analysis")`를 이용하여 Server를 생성합니다.

**② MCP 도구 등록**

`@mcp.tool()`을 이용하여 Python 함수를 MCP 도구로 등록합니다.

MCP SDK는 함수 이름·설명·타입 힌트 등을 이용하여 도구 정보를 구성할 수 있습니다.

> ✏️ **[실행 확인]** 실제로 만들어진 입력 스키마(`tool.input_schema`)는 다음과 같습니다. 함수 이름이 도구 이름, docstring이 설명, `category: str`이 `"type": "string"`과 `required`가 되었습니다.
> ```json
> {
>   "type": "object",
>   "properties": {
>     "category": {"title": "Category", "type": "string"}
>   },
>   "required": ["category"],
>   "title": "get_sales_changeArguments"
> }
> ```

**③ MCP Client 연결**

`Client(mcp)`로 현재 프로그램 안에서 Server 객체와 직접 연결합니다.

이번 실습은 동일한 프로그램 안에서 실행하므로 별도의 원격 서버나 네트워크 통신은 필요하지 않습니다.

**④ Tool Discovery**

`list_tools()`를 이용하여 Server가 제공하는 도구 목록을 확인합니다.

**⑤ Tool Invocation**

`call_tool()`을 이용하여 `get_sales_change` 도구를 실제로 실행합니다.

**⑥ Tool Result 확인**

MCP Server가 반환한 결과를 확인합니다.

의류 매출은 1,000만 원에서 700만 원으로 감소했으므로 증감률은 -30%입니다.

이번 실습에서는 Python 코드가 직접 도구 실행을 요청했습니다.

따라서 MCP의 도구 등록·탐색·호출을 구현했지만 **LLM이 도구를 선택하는 AI Agent를 구현한 것은 아닙니다.**

---

## 7. Python 실습 — 기존 MCP Server 연결하기

앞선 6절 실습에서는 직접 만든 MCP Server를 사용했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 실습에서는" → "앞선 6절 실습에서는"

이번에는 이미 제공되는 Everything MCP Server에 연결하여 Tools·Resources·Prompts를 확인하겠습니다.

Everything MCP Server는 MCP 기능을 시험하기 위한 예제 Server입니다.

대표적으로 입력한 메시지를 포함한 응답을 반환하는 `echo` 도구를 제공합니다.

### 7-1. 실행 환경

Python 3.11 이상과 Node.js 24 이상이 설치된 환경을 준비합니다.

다음 명령어를 이용하여 MCP Python SDK를 설치합니다.

```bash
uv add "mcp[cli]>=2,<3"
```

이번 실습에서는 STDIO 방식을 사용합니다.

Python 코드에서 `npx`를 이용하여 Everything MCP Server를 실행하고 연결하도록 구성하므로, 별도로 MCP Server를 실행할 필요가 없습니다.

> ✏️ **[보충]** 2강 노트를 정리할 때는 Node.js가 없어 Server를 띄우지 못했지만, 지금은 Node.js v26.15.1과 `npx` 11.21.3이 설치되어 있어 7절·8절의 Server를 실제로 실행해 확인했습니다. `node -v`·`npx -v`로 설치 여부를 먼저 확인하세요.

### 7-2. 전체 실행 코드

```python
import asyncio
import os

from mcp import Client, StdioServerParameters

# 1. 기존 MCP Server 실행 설정
def create_server_config():
    package = "@modelcontextprotocol/server-everything"

    if os.name == "nt":
        return StdioServerParameters(
            command="cmd",
            args=["/c", "npx", "-y", package]
        )

    return StdioServerParameters(
        command="npx",
        args=["-y", package]
    )

# 2. MCP Client 연결
async def main():
    server = create_server_config()

    async with Client(server) as client:

        # 3. Tools 확인
        tools = await client.list_tools()

        print("=== Tools ===")

        for tool in tools.tools:
            print(tool.name)

        # 4. Resources 확인
        resources = await client.list_resources()

        print("\n=== Resources ===")

        for resource in resources.resources:
            print(resource.name, resource.uri)

        # 5. Prompts 확인
        prompts = await client.list_prompts()

        print("\n=== Prompts ===")

        for prompt in prompts.prompts:
            print(prompt.name)

        # 6. echo 도구 호출
        result = await client.call_tool(
            "echo",
            {"message": "MCP 연결 테스트"}
        )

        print("\n=== echo 결과 ===")
        print("도구 실행 오류:", result.is_error)

        for content in result.content:
            if content.type == "text":
                print(content.text)

# 7. 실행
asyncio.run(main())
```

> ✏️ **[실행 확인]** Windows에서 위 코드를 그대로 실행했습니다(2026-12-22, Everything Server 2.5.0). 도구 이름 목록은 줄여서 적었습니다.
> ```text
> Starting default (STDIO) server...
> === Tools ===
> echo
> get-annotated-message
> get-env
> get-sum
> ... (총 23개)
>
> === Resources ===
> architecture.md demo://resource/static/document/architecture.md
> extension.md demo://resource/static/document/extension.md
> features.md demo://resource/static/document/features.md
> how-it-works.md demo://resource/static/document/how-it-works.md
> instructions.md demo://resource/static/document/instructions.md
> startup.md demo://resource/static/document/startup.md
> structure.md demo://resource/static/document/structure.md
> summer-specials demo://resource/collection/summer-specials
>
> === Prompts ===
> simple-prompt
> args-prompt
> completable-prompt
> resource-prompt
>
> === echo 결과 ===
> 도구 실행 오류: False
> Echo: MCP 연결 테스트
> ```
> - 첫 줄 `Starting default (STDIO) server...`는 Python 코드가 아니라 **Server가 표준 오류(stderr)에 쓴 로그**입니다. STDIO 방식에서는 표준 출력이 MCP 메시지 통로라서, Server는 로그를 표준 오류로 보냅니다.
> - 처음 실행할 때는 `npx -y`가 패키지를 내려받느라 시간이 조금 걸립니다.
> - `-y`만 쓰면 매번 최신 버전을 받으므로, 도구 개수·Resource URI는 버전에 따라 달라질 수 있습니다. 버전을 고정하려면 `@modelcontextprotocol/server-everything@2.5.0`처럼 씁니다. (2강 1절 4번 보충 참고)

### 7-3. 실행 과정에서 확인할 사항

**① 기존 Server 연결**

`StdioServerParameters`를 이용하여 실행할 Server 프로그램을 지정했습니다.

Windows에서는 `cmd`를 통해 `npx`를 실행하도록 구성했습니다.

> ✏️ **[보충]** Windows의 `npx`는 실행 파일이 아니라 배치 파일(`npx.cmd`)이라서 Python이 바로 띄우지 못하기 때문입니다. (2강 1절 5번 보충 참고)

**② Tools 조회**

Server가 제공하는 도구 목록을 확인합니다.

**③ Resources 조회**

Server가 제공하는 데이터의 이름과 URI를 확인합니다.

**④ Prompts 조회**

Server가 제공하는 프롬프트 템플릿 목록을 확인합니다.

**⑤ 실제 도구 실행**

`echo` 도구에 `"MCP 연결 테스트"`라는 메시지를 전달합니다.

정상적으로 실행되면 입력한 메시지에 대응하는 결과가 반환됩니다.

> ✏️ **[실행 확인]** 실제 반환 텍스트는 `Echo: MCP 연결 테스트`입니다(위 7-2 실행 확인).

이 실습에서 중요한 점은 Server를 직접 개발하지 않아도 기존 Server에 연결하여 제공되는 기능을 탐색하고 사용할 수 있다는 것입니다.

> ✏️ **[보충]** 이 코드는 2강 1절 7번 코드를 줄인 버전입니다. 2강 코드에는 Server 정보·`server_capabilities` 확인, `echo`의 입력 스키마 출력, Resource Template 목록, `read_resource()`·`get_prompt()`로 실제 내용 읽기가 더 들어 있습니다. 같은 코드가 프로젝트 루트의 `existing_mcp_client.py`에 있습니다.

---

## 8. MCP 기반 데이터 분석으로 확장하기

앞선 6·7절 실습에서는 매출 증감률 계산 도구와 Everything Server의 테스트 기능을 사용했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 실습에서는" → "앞선 6·7절 실습에서는"

실제 데이터 분석 업무에서는 기존 Filesystem MCP Server를 이용하여 CSV 파일을 조회할 수도 있습니다.

### 8-1. Filesystem MCP Server 활용

Filesystem MCP Server는 허용된 파일과 디렉터리에 접근하는 기능을 제공할 수 있습니다.

대표적인 도구는 다음과 같습니다.

| 도구 | 역할 |
| --- | --- |
| `list_directory` | 파일 및 디렉터리 목록 조회 |
| `read_text_file` | 텍스트 파일 내용 읽기 |
| `read_multiple_files` | 여러 파일 내용 읽기 |
| `get_file_info` | 파일 정보 확인 |

> ✏️ **[실행 확인]** `--read-only`로 띄운 Filesystem Server(`secure-filesystem-server` 2.5.0)의 `list_tools()` 결과는 다음 10개였고, 위 표의 4개가 모두 들어 있습니다.
> `read_file`, `read_text_file`, `read_media_file`, `read_multiple_files`, `list_directory`, `list_directory_with_sizes`, `directory_tree`, `search_files`, `get_file_info`, `list_allowed_directories`
>
> `read_text_file`의 결과에는 `structured_content`가 `{"content": "파일 내용"}` 형태로 들어 있었습니다. 2강 2절 6번 ⑥에서 "실행하지 못해 확인하지 못했다"고 적은 부분이 이렇게 확인되었습니다.

예를 들어 매출 데이터가 다음 CSV 파일에 저장되어 있다고 가정하겠습니다.

```text
category,previous,current
의류,10000000,7000000
전자제품,8000000,8500000
생활용품,5000000,4500000
```

MCP를 이용하여 다음과 같은 작업을 수행할 수 있습니다.

```text
MCP Client
    ↓
Filesystem MCP Server
    ↓
sales.csv 파일 읽기
    ↓
CSV 내용 반환
    ↓
Python에서 DataFrame 변환
    ↓
전체 매출·증감률 계산
    ↓
LLM에 분석 결과 전달
    ↓
최종 답변 생성
```

이번 예시에서 실제 계산 결과는 다음과 같습니다.

| 항목 | 결과 |
| --- | --- |
| 지난주 전체 매출 | 2,300만 원 |
| 이번 주 전체 매출 | 2,000만 원 |
| 매출 증감률 | 약 -13.04% |
| 최대 감소 상품군 | 의류 |
| 의류 매출 감소액 | 300만 원 |

> ✏️ **[실행 확인]** `(20,000,000 − 23,000,000) / 23,000,000 × 100 = -13.04`(소수 둘째 자리 반올림)이고, 감소액은 의류 300만 원, 생활용품 50만 원이며 전자제품은 50만 원 증가했으므로 표와 같습니다. 같은 데이터가 `mcp_validation_data/sales_valid.csv`에 있습니다.

여기서 MCP Server는 **파일 조회**를, Python은 **데이터 검증과 계산**을, LLM은 **결과 요약**을 담당하도록 구성할 수 있습니다.

### 8-2. MCP를 사용하더라도 Tool Calling은 필요할까?

LLM이 직접 도구를 선택하도록 구성하려면 Tool Calling 등의 기능을 활용할 수 있습니다.

예를 들어 다음과 같은 구조입니다.

```text
사용자 질문
    ↓
LLM: 매출 데이터 조회가 필요하다고 판단
    ↓
Tool Calling 요청
    ↓
Python 애플리케이션
    ↓
MCP Client
    ↓
Filesystem MCP Server
    ↓
CSV 데이터 반환
    ↓
Python 데이터 분석
    ↓
분석 결과를 LLM에 전달
    ↓
최종 답변 생성
```

MCP 연결을 지원하는 LLM API나 프레임워크를 이용하여 MCP 도구를 활용할 수도 있고, 애플리케이션에서 Tool Calling 요청을 처리하여 필요한 MCP 도구를 호출하도록 연결 로직을 직접 작성할 수도 있습니다.

따라서 MCP는 외부 기능을 제공하는 방식이고, LLM이 실제로 어떤 도구를 사용할지 판단하는 과정과는 구분해야 합니다.

> ✏️ **[보충]** 위 구조를 실제로 구현한 코드가 2강 2절 5번입니다. LLM에는 경로를 받지 않는 `load_sales_data` 도구 하나만 주고, 그 도구가 호출되면 Python이 Filesystem Server의 `read_text_file`을 대신 호출합니다. MCP 도구를 그대로 넘기는 방식(`host.py`)과의 비교는 2강 2절 7번 보충을 참고하세요.

---

## 9. MCP 연결 및 실행 결과 검증

MCP Server에 정상적으로 연결했다고 해서 전체 업무가 올바르게 수행되었다는 의미는 아닙니다.

다음과 같은 단계별 검증이 필요합니다.

| 검증 단계 | 확인할 내용 |
| --- | --- |
| MCP 연결 | Server에 정상적으로 연결했는가? |
| 도구 탐색 | 필요한 도구가 제공되는가? |
| 도구 선택 | 사용자 요청에 적절한 도구인가? |
| 매개변수 | 도구에 전달한 입력값이 올바른가? |
| 도구 실행 | 실행 중 오류가 발생했는가? |
| 데이터 검증 | 필요한 데이터가 정상적으로 반환되었는가? |
| 계산 검증 | 계산식과 결과가 올바른가? |
| 최종 답변 검증 | LLM이 실제 결과를 정확하게 설명했는가? |

### 9-1. MCP 도구 실행 오류와 데이터 오류

MCP 도구 실행 결과에서는 다음 정보를 확인할 수 있습니다.

| 항목 | 역할 |
| --- | --- |
| `is_error` | MCP 도구 실행 오류 여부 |
| `content` | 텍스트 등으로 반환된 결과 |
| `structured_content` | 구조화된 형식으로 반환된 결과 |

예를 들어 CSV 파일을 정상적으로 읽었다고 가정하겠습니다.

하지만 파일에서 `current` 컬럼이 누락되어 있다면 매출 증감률을 계산할 수 없습니다.

이 경우 **MCP 도구는 정상적으로 실행되었지만 데이터 검증은 실패한 것**입니다.

| 상황 | MCP 도구 실행 | 데이터 검증 |
| --- | --- | --- |
| 정상 CSV 조회 | 성공 | 통과 |
| 필수 컬럼 누락 CSV 조회 | 성공 | 실패 |
| 존재하지 않는 CSV 조회 | 실패 가능 | 수행 불가 |

또한 MCP Server에서 업무 오류를 정상적인 반환값으로 전달할 수도 있으므로, `is_error`뿐 아니라 실제 반환 데이터에 포함된 오류 상태도 확인해야 합니다.

**MCP 연결 성공, 도구 실행 성공, 데이터 검증 성공은 서로 다른 개념입니다.**

> ✏️ **[실행 확인]** 표의 세 번째 줄과 바로 위 문단을 실제로 확인했습니다.
>
> | 상황 | `is_error` | 반환 내용 |
> | --- | --- | --- |
> | Filesystem Server로 없는 파일(`nope.csv`) 읽기 | `True` | `ENOENT: no such file or directory, lstat '...\nope.csv'` |
> | 6절 Server에 없는 상품군(`"가구"`) 요청 | `False` | `{"status": "error", "message": "존재하지 않는 상품군입니다."}` |
>
> 두 경우 모두 오류 내용이 `TextContent`에 담겨 오므로, `is_error`와 `status`를 확인하지 않고 텍스트를 그대로 CSV로 읽거나 LLM에 넘기면 엉뚱한 결과가 나옵니다. (2강 3절 3번 보충 참고) 세 가지 경우를 나눠 처리하는 코드는 2강 3절 6번(`mcp_validation_demo.py`)에 있습니다.

### 9-2. MCP 활용 시 보안

외부 MCP Server를 사용할 때는 연결 대상의 기능과 권한을 확인해야 합니다.

| 확인 항목 | 주요 내용 |
| --- | --- |
| Server 신뢰성 | 제공 주체와 실행 기능 확인 |
| 접근 범위 | 필요한 파일·데이터만 접근 |
| 실행 권한 | 조회·수정·삭제 권한 구분 |
| 인증 | 사용자와 시스템의 접근 권한 확인 |
| 데이터 보호 | API 키·비밀번호·개인정보 노출 방지 |
| 결과 신뢰성 | 외부 데이터와 지시사항 구분 |

예를 들어 CSV 파일 조회만 필요한 경우에는 파일 수정이나 삭제 도구를 사용할 필요가 없습니다.

따라서 접근 가능한 디렉터리를 제한하고 읽기 전용으로 구성하는 방법을 고려할 수 있습니다.

> ✏️ **[실행 확인]** Filesystem Server는 허용 디렉터리를 **명령행 인수**로 받고, `--read-only`를 붙이면 시작할 때 `Read-only mode: only tools that cannot change the filesystem are served`라고 알린 뒤 쓰기 도구(`write_file`·`edit_file`·`move_file` 등)를 목록에서 아예 빼고 제공합니다(8-1 실행 확인의 10개 목록). 다만 2강 3절 4번 보충처럼 이 제한은 Server 구현에 의존하므로 운영체제 권한도 함께 고려하는 것이 좋습니다.

또한 MCP Server에서 반환한 문서나 텍스트에 시스템 지시사항을 변경하라는 내용이 포함되어 있더라도 이를 새로운 지시사항으로 처리해서는 안 됩니다.

이는 **프롬프트 인젝션(Prompt Injection)** 문제와 관련이 있습니다.

외부 데이터는 분석 대상이지, AI 시스템의 동작 규칙을 변경할 권한을 가진 지시사항이 아닙니다.

---

## 질문 · 더 알아볼 것



---

## ✏️ 수정 내역

원문에서 개념상 오류나 실행되지 않는 코드는 발견되지 않았습니다. 수정은 "앞선 강의"·"앞선 실습" 같은 **지칭 표현**과 형식 정리뿐이고, 나머지는 보충 설명과 실행 확인입니다.

2강 노트 정리 때와 달리 이번에는 Node.js(v26.15.1)가 있어서, **6절·7절 코드를 그대로 실행**했고 8절의 **Filesystem Server도 실제로 띄워** 도구 목록과 오류 결과를 확인했습니다(2026-12-22, `mcp` 2.3.0, Python 3.14, Windows). 검증용 스크립트는 프로젝트에 추가하지 않았습니다.

| # | 위치 | 종류 | 원문 | 수정 / 추가 내용 |
| --- | --- | --- | --- | --- |
| 1 | 전체 | 형식 | 줄글로 풀린 표, 언어 표시 없는 코드 블록 | Markdown 표로 복원, `python` / `bash` / `json` / `text` 표시 추가 |
| 2 | 1-1, 4-1 | 표현 수정 | "앞선 강의에서는" | "앞선 2장에서는" |
| 3 | 2-1 | 보충 | (없음) | Client는 Host 안의 연결 객체, 1강 2절 7번 참고 |
| 4 | 2-2 | 보충 | (없음) | 재고 조회가 매출 결과에 의존 → 반복 Tool Calling 구조 |
| 5 | 3-1 | 보충 | (없음) | 실제 결과에는 `"status": "success"`도 포함 |
| 6 | 3-2 | 실행 확인 | (없음) | Everything Server의 실제 Resource URI 형식(`demo://...`) |
| 7 | 3-3 | 보충 | (없음) | 6절·7절 Server의 제공 기능 비교, `server_capabilities` 확인 |
| 8 | 4-3 | 보충 | (없음) | 스키마 변환이 복사로 끝나지 않는 예(strict 모드), `host.py` 참고 |
| 9 | 5-2 | 보충 | (없음) | `Client(mcp)`는 메모리 내 연결 |
| 10 | 5-3 | 보충 | (없음) | MCP 메서드 ↔ Python SDK 메서드 ↔ 결과 속성 대응표, `next_cursor` |
| 11 | 6-1 | 보충 | (없음) | `mcp` 2.3.0 이미 설치, 프로젝트는 Python 3.14 이상 |
| 12 | 6-2 | 실행 확인 | (없음) | 실제 출력, `structured_content`·`output_schema`는 `None`, 없는 상품군은 `is_error=False` |
| 13 | 6-2 | 보충 | (없음) | 노트북에서는 `await main()` |
| 14 | 6-3 ② | 실행 확인 | (없음) | SDK가 만든 실제 입력 스키마 |
| 15 | 7절 도입 | 표현 수정 | "앞선 실습에서는" | "앞선 6절 실습에서는" |
| 16 | 7-1 | 보충 | (없음) | Node.js·`npx` 설치 확인, 이번에는 실제 실행함 |
| 17 | 7-2 | 실행 확인 | (없음) | 실제 출력(Tools 23개·Resources 8개·Prompts 4개), stderr 로그, 버전 고정 |
| 18 | 7-3 ① | 보충 | (없음) | Windows에서 `cmd /c`가 필요한 이유 |
| 19 | 7-3 ⑤ | 실행 확인 | (없음) | 실제 반환 `Echo: MCP 연결 테스트` |
| 20 | 7-3 끝 | 보충 | (없음) | 2강 1절 7번 코드(`existing_mcp_client.py`)와의 차이 |
| 21 | 8절 도입 | 표현 수정 | "앞선 실습에서는" | "앞선 6·7절 실습에서는" |
| 22 | 8-1 | 실행 확인 | (없음) | read-only Filesystem Server의 실제 도구 10개, `read_text_file`의 `structured_content` |
| 23 | 8-1 | 실행 확인 | (없음) | 증감률·감소액 검산, `sales_valid.csv` |
| 24 | 8-2 | 보충 | (없음) | 구현 코드는 2강 2절 5번, 감싸서 넘기기 vs 그대로 넘기기 |
| 25 | 9-1 | 실행 확인 | (없음) | 없는 파일 → `is_error=True`, 없는 상품군 → `is_error=False` + `status: error` |
| 26 | 9-2 | 실행 확인 | (없음) | `--read-only` 시작 메시지와 쓰기 도구 제외, 운영체제 권한 병행 |
