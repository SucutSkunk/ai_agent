# MCP의 개념과 구조

> 구분: 3장 1강
>
> ✏️ 표시는 원문을 수정하거나 보충한 부분입니다. 전체 수정 내역은 문서 끝에 있습니다.

## 학습 목표

- MCP의 개념과 목적을 설명할 수 있다.
- 기존 Tool Calling 방식에서 외부 도구를 연동하는 과정과 MCP를 활용하는 방식의 차이를 이해할 수 있다.
- MCP에서 도구와 데이터가 제공되고 활용되는 기본 동작 원리를 설명할 수 있다.
- MCP가 제공하는 Tools·Resources·Prompts의 기본적인 역할을 구분할 수 있다.
- 외부 시스템과 연동할 때 MCP를 활용할 수 있는 상황을 판단할 수 있다.

---

## 이번에 배울 것

앞선 2장에서는 Tool Calling을 이용하여 LLM이 Python 함수를 선택하고, 실제 함수 실행 결과를 활용하도록 구성했습니다.

예를 들어 외부 기상 API에서 데이터를 조회하는 Python 함수를 작성하고, LLM에 Tool Schema를 제공하여 자연어 요청에 따라 데이터를 조회하도록 구현했습니다.

하지만 실제 업무에서는 데이터베이스, 파일 저장소, 외부 API 등 다양한 시스템과 연결해야 할 수 있습니다.

또한 서로 다른 AI 애플리케이션에서 동일한 외부 도구를 활용하려면 각 애플리케이션에 맞는 연결 방식을 추가로 구현해야 할 수도 있습니다.

이번 강의에서는 이러한 외부 데이터 및 도구 연동을 표준화하기 위한 MCP를 살펴봅니다.

**1. MCP의 목적과 기본 동작 원리**

MCP가 필요한 이유를 이해하고, 외부 시스템의 도구와 데이터를 표준화된 방식으로 제공하는 기본 구조를 학습합니다.

**2. MCP Host·Client·Server의 역할**

MCP의 주요 구성 요소인 Host·Client·Server의 역할을 구분하고, 서로 연결되어 동작하는 과정을 살펴봅니다.

**3. 기존 Tool Calling 방식과 MCP의 차이**

직접 작성한 Tool Schema와 실행 함수를 연결하는 방식과 MCP를 이용한 도구 연동을 비교하고, 각각의 적절한 활용 상황을 판단합니다.

> ✏️ **[보충]** 이 강의의 많은 개념(Host·Client·Server, Tools·Resources·Prompts, STDIO·Streamable HTTP)은 [참고자료: MCP를 위한 사전지식](01_ref_mcp_prerequisites.md)에서 먼저 다뤘습니다. 참고자료는 `server.py`·`client.py`를 **별도 프로세스(STDIO)**로 연결했고, 이번 강의의 실습 코드는 **한 파일 안에서** Server 객체에 직접 연결한다는 점이 다릅니다.

---

## 1. MCP의 목적과 기본 동작 원리

기업에서 데이터 분석 업무를 자동화하는 AI Agent를 개발하고 있습니다.

앞선 2장에서는 Python 함수를 작성하고 Tool Calling을 이용하여 LLM이 외부 데이터에 접근하도록 구성했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는" → "앞선 2장에서는" (2장 Tool Calling 내용을 가리키므로)

이번에는 Agent가 다음과 같은 시스템의 데이터를 활용해야 한다고 가정하겠습니다.

| 외부 시스템 | 제공하는 데이터 또는 기능 |
| --- | --- |
| 매출 데이터베이스 | 상품군별 매출 조회 |
| 재고 관리 시스템 | 상품별 재고 현황 조회 |
| 파일 저장소 | CSV·보고서 파일 조회 |
| 외부 기상 API | 기온·강수량 조회 |

사용자는 다음과 같이 질문할 수 있습니다.

**사용자 질문**

> 이번 주 매출이 가장 많이 감소한 상품군을 찾고, 해당 상품군의 재고 현황을 확인해 주세요.

이 질문에 답하려면 매출 데이터베이스와 재고 관리 시스템의 기능을 활용해야 합니다.

앞서 학습한 Tool Calling 방식에서는 다음 작업을 직접 구현했습니다.

1. 외부 시스템에 접근하는 Python 함수를 작성합니다.
2. LLM에 제공할 Tool Schema를 정의합니다.
3. LLM이 도구 호출을 요청하면 Python에서 실제 함수를 실행합니다.
4. 실행 결과를 LLM에 다시 전달합니다.

이 방식으로도 충분히 시스템을 구현할 수 있습니다.

하지만 여러 AI 애플리케이션에서 동일한 기능을 사용하려면 어떻게 해야 할까요?

예를 들어 다음과 같은 프로그램이 있다고 가정하겠습니다.

- 데이터 분석 챗봇
- 코드 작성 AI 도구
- 사내 업무용 AI Assistant

세 프로그램이 모두 매출 데이터 조회 기능을 사용한다면 각 프로그램에서 도구 연결을 별도로 구현해야 할 수도 있습니다.

이때 외부 시스템의 기능을 표준화된 형태로 제공하고, AI 애플리케이션이 공통된 방식으로 해당 기능을 사용할 수 있도록 연결하는 방법을 고려할 수 있습니다.

이러한 목적을 위해 사용할 수 있는 기술이 MCP입니다.

**MCP(Model Context Protocol)는 AI 애플리케이션과 외부 데이터·도구 사이의 연결을 표준화하는 개방형 프로토콜입니다.**

MCP를 이용하면 외부 시스템의 기능을 MCP Server에서 제공하고, MCP를 지원하는 AI 애플리케이션에서 해당 기능을 검색하고 호출할 수 있습니다.

**기본 구조**

```text
사용자
   ↓
AI 애플리케이션
   ↓
MCP 연결
   ↓
MCP Server
   ├── 매출 데이터 조회
   ├── 재고 데이터 조회
   └── 분석 도구 실행
   ↓
도구 실행 결과 반환
   ↓
AI 애플리케이션
   ↓
최종 답변
```

여기서 중요한 점은 MCP가 LLM을 대신하여 분석하거나 자동으로 AI Agent를 만들어 주는 기술은 아니라는 것입니다.

MCP는 외부 데이터와 도구를 제공하고 연결하기 위한 규칙이며, LLM의 도구 선택과 후속 작업 판단은 AI 애플리케이션 또는 Agent에서 수행합니다.

**핵심 개념**

- **MCP(Model Context Protocol):** AI 애플리케이션과 외부 데이터·도구 사이의 연결을 표준화하는 개방형 프로토콜
- **프로토콜(Protocol):** 서로 다른 프로그램이 데이터를 주고받을 때 따르는 통신 규칙
- **MCP Server:** 외부 데이터와 도구 등의 기능을 MCP 방식으로 제공하는 프로그램
- **MCP Client:** MCP Server에 연결하여 제공 기능을 확인하고 요청하는 구성 요소
- **MCP Host:** MCP Client를 관리하고 LLM 및 사용자와 상호작용하는 AI 애플리케이션
- **도구 탐색(Tool Discovery):** MCP Server가 제공하는 도구 목록과 사용 방법을 확인하는 과정

### 1. MCP란 무엇인가?

MCP는 Model Context Protocol의 약자로, AI 애플리케이션이 외부 데이터와 도구를 표준화된 방식으로 사용할 수 있도록 정의한 프로토콜입니다.

앞선 2장에서는 Tool Calling을 구현하기 위해 다음과 같은 작업을 수행했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는" → "앞선 2장에서는"

- Python 함수 작성
- Tool Schema 정의
- LLM의 도구 호출 요청 확인
- Python 함수 실행
- 실행 결과를 LLM에 전달

이 방식은 특정 애플리케이션에서 필요한 도구를 직접 연결하는 방법입니다.

반면 MCP에서는 외부 데이터와 도구를 제공하는 MCP Server를 구성하고, MCP를 지원하는 애플리케이션에서 해당 Server의 기능을 활용할 수 있습니다.

예를 들어 다음과 같이 구성할 수 있습니다.

| 구분 | 기존 직접 연동 방식 | MCP 활용 방식 |
| --- | --- | --- |
| 도구 제공 | 애플리케이션에 Python 함수 직접 연결 | MCP Server에서 도구 제공 |
| 도구 정보 | Tool Schema 등을 직접 정의 | MCP 방식으로 도구 정보 제공 |
| 도구 사용 | 애플리케이션에서 함수 호출 처리 | MCP Client를 통해 Server에 요청 |
| 다른 프로그램에서 활용 | 별도 연결 코드가 필요할 수 있음 | MCP 지원 프로그램에서 공통 방식으로 연결 가능 |

MCP의 주요 목적은 AI 애플리케이션과 외부 시스템 사이의 연결 방식을 표준화하여 도구와 데이터를 재사용하기 쉽게 만드는 것입니다.

다만 MCP Server를 작성하거나 연결 설정을 하는 작업은 여전히 필요합니다.

또한 MCP를 지원한다고 해서 모든 AI 애플리케이션에서 모든 기능을 동일하게 사용할 수 있는 것은 아닙니다. 애플리케이션의 지원 범위와 권한 설정에 따라 차이가 있을 수 있습니다.

### 2. MCP가 필요한 이유

기업에서 다음과 같은 AI 애플리케이션을 운영한다고 가정하겠습니다.

| 애플리케이션 | 용도 |
| --- | --- |
| 애플리케이션 A | 매출 데이터 분석 챗봇 |
| 애플리케이션 B | 업무용 AI Assistant |
| 애플리케이션 C | 개발자를 위한 AI 도구 |

세 애플리케이션 모두 사내 매출 데이터 조회 기능이 필요합니다.

이때 각 애플리케이션에 조회 코드를 별도로 작성하면 동일한 기능을 중복 구현하거나 관리해야 할 수 있습니다.

예를 들어 매출 데이터베이스의 구조가 변경되면 각 프로그램의 연결 코드를 수정해야 할 수도 있습니다.

반면 매출 조회 기능을 MCP Server로 제공하면 여러 MCP 지원 애플리케이션에서 동일한 도구에 접근하도록 구성할 수 있습니다.

**기존 직접 연동**

```text
데이터 분석 챗봇 ── 매출 조회 함수 ── DB

업무용 AI ─────── 매출 조회 함수 ── DB

개발용 AI ─────── 매출 조회 함수 ── DB
```

**MCP 활용**

```text
데이터 분석 챗봇 ──┐
                  │
업무용 AI ────────┼── MCP Server ── 매출 DB
                  │
개발용 AI ────────┘
```

이처럼 여러 애플리케이션이 동일한 MCP Server의 기능을 활용하도록 구성할 수 있습니다.

단, 실제 DB 연결과 인증·권한 관리는 MCP Server 및 관련 시스템에서 적절하게 구현해야 합니다.

### 3. MCP의 기본 구성 요소

MCP에서는 AI 애플리케이션과 외부 도구 사이의 역할을 구분합니다.

대표적인 구성 요소는 다음과 같습니다.

| 구성 요소 | 주요 역할 |
| --- | --- |
| MCP Host | 사용자 및 LLM과 상호작용하는 AI 애플리케이션 |
| MCP Client | MCP Server와 통신하는 구성 요소 |
| MCP Server | 외부 데이터·도구·프롬프트 등의 기능 제공 |

예를 들어 매출 분석 AI를 사용한다고 가정하겠습니다.

**MCP Host**

사용자가 질문을 입력하고 답변을 확인하는 AI 애플리케이션입니다.

**MCP Client**

Host 내부에서 MCP Server에 연결하고, 제공되는 도구 목록과 실행 결과를 주고받는 역할을 합니다.

**MCP Server**

매출 데이터 조회나 계산 기능을 제공합니다.

**기본 흐름**

```text
사용자 질문
    ↓
MCP Host
(LLM과 사용자 상호작용)
    ↓
MCP Client
(MCP 통신)
    ↓
MCP Server
(도구 및 데이터 제공)
    ↓
실제 데이터 조회·계산
    ↓
실행 결과 반환
    ↓
MCP Host의 LLM
    ↓
최종 답변
```

이러한 구조에서 MCP Server는 직접 LLM의 답변을 생성하지 않아도 됩니다.

외부 시스템의 기능을 MCP 방식으로 제공하는 것이 주요 역할입니다.

Host·Client·Server의 구체적인 역할과 통신 과정은 2절에서 자세히 살펴보겠습니다.

> ✏️ **[표현 수정]** 원문 "다음 섹션에서" → "2절에서"

### 4. MCP에서 제공하는 주요 기능

MCP Server는 대표적으로 세 가지 종류의 기능을 제공할 수 있습니다.

**① Tools**

외부 기능을 실행하는 도구입니다.

예를 들어 다음과 같은 기능을 제공할 수 있습니다.

- 매출 데이터 조회
- 통계 지표 계산
- 재고 현황 조회
- 외부 API 호출

**② Resources**

AI 애플리케이션이 읽거나 참고할 수 있는 데이터입니다.

예를 들어 다음과 같습니다.

- 문서 내용
- 파일 데이터
- 업무 규정
- 분석 결과 파일

**③ Prompts**

특정 작업을 수행할 때 사용할 수 있도록 미리 정의한 프롬프트 템플릿입니다.

예를 들어 다음과 같습니다.

- 매출 분석 보고서 작성 지침
- 데이터 품질 점검 요청
- 회의록 요약 템플릿

세 가지 기능을 비교하면 다음과 같습니다.

| 구분 | 주요 역할 | 예시 |
| --- | --- | --- |
| Tools | 함수나 외부 기능 실행 | 매출 증감률 계산 |
| Resources | 외부 데이터 제공 | CSV 파일 내용 |
| Prompts | 재사용할 프롬프트 제공 | 매출 보고서 작성 템플릿 |

일반적으로 Tools는 모델의 도구 선택과 연결되고, Resources는 애플리케이션이 필요한 데이터를 가져오는 데 활용하며, Prompts는 사용자가 특정 작업 템플릿을 선택하는 방식으로 활용할 수 있습니다.

이번 과정에서는 AI Agent가 외부 기능을 실행하는 데 필요한 Tools를 중심으로 학습합니다.

Resources와 Prompts는 MCP의 전체 구조를 이해하기 위한 개념으로 살펴봅니다.

> ✏️ **[보충]** 세 기능을 "누가 사용을 결정하는가"로 나누면 기억하기 쉽습니다. Tools는 **모델**, Resources는 **애플리케이션**, Prompts는 **사용자**가 주로 결정합니다(MCP 사양의 구분). 참고자료 5-4에서 같은 내용을 표로 정리했습니다.

### 5. MCP Server에서 도구를 제공하는 과정

2장의 Tool Calling 강의에서는 다음과 같이 Python 함수를 작성했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 Tool Calling 강의에서는" → "2장의 Tool Calling 강의에서는"

```python
def get_sales_change(category: str) -> dict:
    ...
```

그런데 이 함수는 일반적인 Python 함수이므로 다른 MCP 애플리케이션에서 자동으로 사용할 수는 없습니다.

MCP Server를 구성하고 해당 함수를 도구로 등록해야 합니다.

MCP Python SDK를 이용하면 Python 함수를 MCP 도구로 등록할 수 있습니다.

예를 들어 다음과 같은 구조입니다.

```python
from mcp.server import MCPServer

mcp = MCPServer("sales-analysis")


@mcp.tool()
def get_sales_change(category: str) -> dict:
    """지정한 상품군의 매출 증감률을 계산합니다."""
    ...
```

여기서 주요 구성 요소는 다음과 같습니다.

| 코드 | 역할 |
| --- | --- |
| `MCPServer()` | MCP Server 생성 |
| `@mcp.tool()` | Python 함수를 MCP 도구로 등록 |
| `get_sales_change()` | 실제 매출 분석 기능 |
| 함수 매개변수 | 도구 실행에 필요한 입력 |
| 함수 설명 | 도구가 수행하는 작업 안내 |

2장에서는 Tool Schema를 직접 작성했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는" → "2장에서는"

MCP Python SDK에서는 함수 이름과 설명, 타입 힌트 등을 이용하여 필요한 도구 정보와 입력 스키마를 생성할 수 있습니다.

> ✏️ **[실행 확인]** 위 함수를 등록한 뒤 `list_tools()`로 받은 도구 정보에서 `input_schema`를 출력하면 다음과 같습니다(`mcp==2.3.0`).
>
> ```python
> {'type': 'object',
>  'properties': {'category': {'title': 'Category', 'type': 'string'}},
>  'required': ['category'],
>  'title': 'get_sales_changeArguments'}
> ```
>
> 2장에서 손으로 쓴 Tool Schema의 `parameters` 부분과 거의 같은 모양입니다. 기본값이 없는 매개변수는 `required`에 들어가고, 함수의 docstring은 도구의 `description`이 됩니다.

다만 함수 설명과 타입을 정의하는 것만으로 데이터 접근 권한이나 분석 결과의 정확성이 보장되지는 않습니다.

실제 데이터 조회와 입력값 검증은 Python 함수에서 수행해야 합니다.

> **참고:** 이번 코드에서는 MCP Python SDK 2.x 기준의 `MCPServer`를 사용합니다. 기존 1.x 예제에서는 `FastMCP`가 사용되므로 SDK 버전에 따라 import 경로가 다를 수 있습니다.

> ✏️ **[보충]** 1.x와 2.x의 이름 차이는 참고자료 7-2의 표에 정리되어 있습니다. 이 프로젝트에는 `mcp` 2.3.0이 설치되어 있습니다.

### 6. Python으로 간단한 MCP Server 구현하기

이번에는 외부 API나 LLM을 연결하기 전에 가장 단순한 MCP Server를 구현하겠습니다.

기존 Tool Calling 실습에서 사용했던 상품군별 매출 증감률 계산 함수를 MCP 도구로 제공하겠습니다.

**실습 목표**

1. MCP Server를 생성합니다.
2. Python 함수를 MCP 도구로 등록합니다.
3. MCP Client를 통해 제공되는 도구 목록을 확인합니다.
4. MCP Client에서 도구를 호출하고 실행 결과를 확인합니다.

이번 실습에서는 MCP Server와 Client의 연결 자체에 집중하므로 OpenAI API를 호출하지 않습니다.

**실행 환경 준비**

Python 3.11 이상의 환경에서 다음 패키지를 설치합니다.

```bash
uv add "mcp[cli]>=2,<3"
```

> ✏️ **[보충]** 이 프로젝트에는 이미 `pyproject.toml`에 `mcp>=2.3.0`이 들어 있어서 다시 설치하지 않아도 됩니다. `[cli]`는 `mcp dev`(MCP Inspector 실행) 같은 명령줄 도구를 함께 설치하는 옵션이고, 이번 실습 코드를 실행하는 데는 필요하지 않습니다.

**전체 실행 코드**

다음 코드를 `mcp_sales_demo.py` 파일로 저장합니다.

```python
import asyncio

from mcp import Client
from mcp.server import MCPServer

# 1. MCP Server 생성
mcp = MCPServer("sales-analysis")

# 2. 가상의 매출 데이터
sales_data = {
    "의류": {
        "previous": 10000000,
        "current": 7000000
    },
    "전자제품": {
        "previous": 8000000,
        "current": 8500000
    },
    "생활용품": {
        "previous": 5000000,
        "current": 4500000
    }
}

# 3. MCP 도구 등록
@mcp.tool()
def get_sales_change(category: str) -> dict:
    """지정한 상품군의 지난주 대비 이번 주 매출 변화를 계산합니다."""

    if category not in sales_data:
        return {
            "status": "error",
            "message": "존재하지 않는 상품군입니다."
        }

    values = sales_data[category]

    previous = values["previous"]
    current = values["current"]

    change = current - previous
    growth_rate = change / previous * 100

    return {
        "status": "success",
        "category": category,
        "previous_sales": previous,
        "current_sales": current,
        "change": change,
        "growth_rate": round(growth_rate, 2)
    }


# 4. MCP Client를 이용한 도구 확인
async def main():
    # 동일한 프로그램 안에서 MCP Server와 연결
    async with Client(mcp) as client:

        # MCP Server가 제공하는 도구 목록
        tools = await client.list_tools()

        print("=== MCP 도구 목록 ===")

        for tool in tools.tools:
            print("도구 이름:", tool.name)
            print("설명:", tool.description)

        # 5. MCP 방식으로 도구 호출
        print("\n=== MCP 도구 실행 ===")

        result = await client.call_tool(
            "get_sales_change",
            {"category": "의류"}
        )

        print("호출 성공:", not result.is_error)

        for content in result.content:
            if content.type == "text":
                print("실행 결과:", content.text)


# 6. 실행
if __name__ == "__main__":
    asyncio.run(main())
```

**코드 실행**

터미널에서 다음과 같이 실행합니다.

```bash
uv run python mcp_sales_demo.py
```

> ✏️ **[실행 확인]** `mcp==2.3.0`(Python 3.14)에서 위 코드를 그대로 실행한 출력입니다.
>
> ```text
> === MCP 도구 목록 ===
> 도구 이름: get_sales_change
> 설명: 지정한 상품군의 지난주 대비 이번 주 매출 변화를 계산합니다.
>
> === MCP 도구 실행 ===
> 호출 성공: True
> 실행 결과: {
>   "status": "success",
>   "category": "의류",
>   "previous_sales": 10000000,
>   "current_sales": 7000000,
>   "change": -3000000,
>   "growth_rate": -30.0
> }
> ```
>
> `content.text`는 반환한 딕셔너리를 **JSON 문자열**로 바꾼 것이라 들여쓰기된 텍스트로 출력됩니다. 딕셔너리로 다시 쓰려면 `json.loads(content.text)`가 필요합니다(2절 7번 코드가 이 방식을 씁니다).

**코드 설명**

**① MCP Server 생성**

`MCPServer("sales-analysis")`를 이용하여 MCP Server 객체를 생성합니다.

**② Python 분석 함수 작성**

`get_sales_change()`는 실제 매출 데이터를 이용하여 매출 증감액과 증감률을 계산합니다.

**③ MCP 도구 등록**

`@mcp.tool()`을 사용하여 Python 함수를 MCP Server에서 제공하는 도구로 등록합니다.

**④ MCP Client 연결**

`Client(mcp)`를 이용하여 현재 프로그램 안에서 MCP Server에 연결합니다.

이번 예제에서는 MCP의 기본적인 도구 제공 및 호출 과정을 확인하기 위해 동일한 프로세스 내에서 Server 객체에 직접 연결합니다.

따라서 별도의 Server 프로세스를 실행하거나 STDIO 또는 HTTP를 통해 메시지를 전송하지 않습니다.

실제 외부 AI 애플리케이션에서 MCP Server를 활용하려면 해당 애플리케이션에서 지원하는 연결 방식을 별도로 구성해야 합니다.

> ✏️ **[보충]** 참고자료 8절과 비교하면 차이가 분명합니다. 참고자료의 `client.py`는 `server.py`를 **자식 프로세스로 띄우고** STDIO로 연결했지만, 여기서는 `Client(mcp)`에 Server **객체**를 바로 넘깁니다. 이 방식(메모리 내 연결)은 테스트나 학습용으로 편하고, 다른 애플리케이션은 이 Server에 접속할 수 없습니다. 같은 Server를 외부에 공개하려면 파일 끝에 `mcp.run()`을 두고 STDIO나 Streamable HTTP로 실행해야 합니다.

**⑤ 도구 목록 확인**

`client.list_tools()`를 이용하여 서버가 제공하는 도구를 조회합니다.

**⑥ 도구 호출**

`client.call_tool()`을 이용하여 도구 이름과 매개변수를 전달합니다.

**⑦ 실행 결과 확인**

`result.is_error`를 이용하여 MCP 도구 실행 과정에서 오류가 발생했는지 확인합니다.

다만 Python 함수에서 오류가 발생했다는 정보를 딕셔너리로 정상적으로 반환한 경우에는 `result.is_error`가 `False`일 수 있습니다.

예를 들어 존재하지 않는 상품군을 입력하면 이번 실습의 Python 함수는 `status`가 `error`인 딕셔너리를 반환합니다.

따라서 MCP 도구 실행 자체의 성공 여부와 실제 업무 처리의 성공 여부를 구분하여 확인해야 합니다.

- `result.is_error`: MCP 도구 실행 오류 여부
- 반환값의 `status`: 실제 업무 처리의 성공 또는 실패 여부

> ✏️ **[실행 확인]** 두 경우를 직접 호출해 보면 차이가 보입니다.
>
> | 호출 | `is_error` | 결과 |
> | --- | --- | --- |
> | `{"category": "가구"}` (없는 상품군) | `False` | `{"status": "error", "message": "존재하지 않는 상품군입니다."}` |
> | `{}` (필수 매개변수 누락) | `True` | `Error executing tool get_sales_change: 1 validation error ... Field required` |
>
> 매개변수 자체가 입력 스키마에 맞지 않으면 함수가 **실행되기 전에** SDK가 거부하고 `is_error=True`가 됩니다. 반면 스키마는 맞지만 업무상 잘못된 값(없는 상품군)은 함수가 정상 실행되어 `status`로만 알 수 있습니다.

이번 코드는 LLM이 자동으로 도구를 선택하는 Agent 구현이 아닙니다.

Python 코드에서 MCP Client를 직접 사용하여 도구를 호출했습니다.

따라서 MCP를 통해 도구를 제공하고 호출하는 과정과 LLM이 도구를 선택하는 과정은 별도로 구분해야 합니다.

### 7. MCP의 도구 탐색과 실행

앞선 코드에서 다음 두 함수는 서로 다른 역할을 수행합니다.

**① 도구 목록 확인**

```python
tools = await client.list_tools()
```

MCP Server에서 사용할 수 있는 도구를 확인합니다.

예를 들어 서버가 다음 두 도구를 제공한다고 가정하겠습니다.

- `get_sales_change`
- `get_inventory_status`

MCP Client는 서버에 어떤 도구가 등록되어 있는지 조회할 수 있습니다.

**② 도구 실행**

```python
result = await client.call_tool(
    "get_sales_change",
    {"category": "의류"}
)
```

선택한 도구의 이름과 입력값을 전달하여 실행을 요청합니다.

이처럼 MCP에서는 도구 정보를 확인하는 과정과 실제로 도구를 호출하는 과정을 구분할 수 있습니다.

AI Agent와 연결하는 경우에는 Host가 확인한 도구 정보를 LLM에 제공하고, LLM의 선택을 바탕으로 MCP Client가 해당 도구를 요청하도록 구성할 수 있습니다.

다만 MCP Client가 도구를 직접 호출하는 것 자체가 LLM의 판단을 의미하는 것은 아닙니다.

### 8. MCP가 Tool Calling을 대체하는 기술일까요?

MCP와 Tool Calling은 서로 다른 역할을 수행합니다.

**Tool Calling**

LLM이 필요한 도구와 매개변수를 결정하고 실행 결과를 활용하도록 연결하는 방식입니다.

**MCP**

외부 도구와 데이터를 AI 애플리케이션에 표준화된 방식으로 제공하는 프로토콜입니다.

예를 들어 다음과 같이 함께 사용할 수 있습니다.

```text
사용자 요청
    ↓
LLM
(도구 호출 필요 판단)
    ↓
MCP Client
(도구 실행 요청)
    ↓
MCP Server
(실제 기능 제공)
    ↓
매출 데이터 조회 및 계산
    ↓
MCP Client
(실행 결과 수신)
    ↓
LLM
(최종 답변 생성)
```

즉, LLM의 Tool Calling과 MCP를 통한 도구 연결은 함께 활용할 수 있습니다.

MCP를 사용하면 Tool Calling 자체가 불필요해지는 것이 아닙니다.

또한 MCP를 연결했다고 해서 LLM이 자동으로 여러 도구를 적절하게 조합하거나 오류를 모두 처리하는 것도 아닙니다.

이러한 작업은 Agent의 실행 로직과 검증 체계를 별도로 구성해야 합니다.

> ✏️ **[보충]** 참고자료 9절의 `host.py`가 바로 이 그림을 코드로 만든 것입니다. `list_tools()` 결과를 OpenAI Tool Schema로 **변환**해 LLM에 주고(Tool Calling), LLM이 고른 도구를 `call_tool()`로 실행(MCP)합니다.

### 9. MCP 활용 시 고려할 사항

> ✏️ **[번호 수정]** 원문은 8번 다음이 "10."이었습니다(9번 누락). 9번으로 바로잡았습니다.

MCP는 외부 시스템 연동을 표준화하는 데 도움이 되지만 실제 활용 전에 다음 사항을 확인해야 합니다.

| 고려사항 | 확인할 내용 |
| --- | --- |
| MCP 지원 여부 | 사용하는 AI 애플리케이션이 MCP를 지원하는가? |
| 도구의 적절성 | 필요한 기능을 제공하는 MCP Server가 있는가? |
| 접근 권한 | Server가 접근할 수 있는 데이터와 작업 범위는 무엇인가? |
| 인증 | 외부 데이터와 도구에 안전하게 접근할 수 있는가? |
| 실행 오류 | 도구 실행에 실패했을 때 결과를 확인할 수 있는가? |
| 데이터 신뢰성 | 반환된 데이터가 정확하고 최신 상태인가? |
| 운영 비용 | 서버 운영 및 외부 API 사용 비용은 적절한가? |

예를 들어 MCP Server가 매출 데이터 조회 기능을 제공한다고 가정하겠습니다.

해당 도구를 사용할 수 있다고 해서 모든 사용자가 모든 매출 데이터에 접근하도록 허용해서는 안 됩니다.

또한 외부에서 제공된 MCP Server를 연결한다면 서버의 제공 주체와 요청하는 접근 권한, 실제 수행 가능한 작업을 확인해야 합니다.

특히 파일 수정·삭제·외부 전송처럼 실제 상태를 변경하는 도구는 권한과 승인 조건을 별도로 관리해야 합니다.

따라서 MCP의 핵심은 외부 도구 연결을 표준화하는 것이며, 실제 업무에서 도구를 안전하고 정확하게 사용할 수 있도록 관리하는 작업은 여전히 필요합니다.

이번 실습에서는 직접 작성한 간단한 MCP Server를 이용하여 도구 등록·목록 확인·호출의 기본 과정을 살펴봤습니다.

2절에서는 MCP Host·Client·Server가 각각 어떤 역할을 수행하며 연결되는지 자세히 학습합니다.

> ✏️ **[표현 수정]** 원문 "다음 섹션에서는" → "2절에서는"

---

### 연습문제 1. MCP의 목적과 기본 동작 원리

다음 문제를 통해 MCP의 목적과 기본 동작 원리를 확인해 보겠습니다.

#### 문제 1. MCP의 목적

기업에서 다음과 같은 세 가지 AI 애플리케이션을 운영하고 있습니다.

- 매출 분석 챗봇
- 업무용 AI Assistant
- 개발용 AI 도구

세 애플리케이션 모두 매출 데이터베이스의 데이터를 조회해야 합니다.

1. 각 애플리케이션에서 외부 데이터 조회 기능을 별도로 구현하면 어떤 문제가 발생할 수 있나요?
2. MCP Server를 활용하면 어떤 장점이 있나요?
3. MCP Server를 사용하면 LLM이 자동으로 정확한 분석 결과를 생성한다고 볼 수 있나요?

#### 문제 2. MCP의 기본 구성 요소

다음과 같은 구조가 있습니다.

```text
사용자
    ↓
AI 애플리케이션
    ↓
MCP Client
    ↓
MCP Server
    ↓
매출 데이터베이스
```

1. MCP Host는 어떤 역할을 하나요?
2. MCP Client는 어떤 역할을 하나요?
3. MCP Server는 어떤 역할을 하나요?
4. MCP Server가 반드시 LLM 모델을 직접 실행해야 하나요?

#### 문제 3. MCP와 Tool Calling

다음과 같은 Python 함수가 있습니다.

```python
def get_sales_change(category: str) -> dict:
    """상품군별 매출 증감률을 계산합니다."""
    ...
```

이를 MCP Server의 도구로 등록하려고 합니다.

1. Python 함수를 MCP 도구로 등록하려면 어떤 구성을 사용할 수 있나요?
2. MCP Client가 서버에서 제공하는 도구 목록을 확인하는 과정을 무엇이라고 하나요?
3. MCP Client에서 도구를 호출하는 것과 LLM이 도구 사용을 판단하는 것은 같은 과정인가요?
4. Tool Calling과 MCP는 어떤 관계가 있나요?

<details>
<summary><b>예시 답안 (클릭해서 펼치기)</b></summary>

> ✏️ **[보충]** 받은 교안에는 예시 답안의 내용이 들어 있지 않아(접힌 토글 제목만 있음), 본문 내용을 바탕으로 새로 작성했습니다.

**1. MCP의 목적**

1. 같은 조회 기능을 세 번 구현·관리해야 합니다. DB 구조나 조회 규칙이 바뀌면 세 곳을 모두 고쳐야 하고, 한 곳만 고치면 애플리케이션마다 다른 결과가 나올 수 있습니다. 권한 관리도 애플리케이션마다 따로 해야 합니다.
2. 조회 기능을 MCP Server 한 곳에서 제공하므로, MCP를 지원하는 애플리케이션들이 같은 방식으로 연결해 재사용할 수 있습니다. 조회 로직이 바뀌어도 Server를 중심으로 수정하면 됩니다.
3. 아닙니다. MCP는 도구와 데이터를 연결하는 규칙일 뿐입니다. 어떤 도구를 쓸지 판단하고 결과를 해석하는 것은 Host의 LLM·Agent이고, 반환 데이터의 정확성과 최종 답변은 별도로 검증해야 합니다.

**2. MCP의 기본 구성 요소**

1. 위 구조에서 "AI 애플리케이션"이 Host입니다. 사용자와 상호작용하고, LLM과 연동하며, MCP Client와 실행 흐름·권한을 관리합니다.
2. MCP Server에 연결해 도구 목록을 조회(`tools/list`)하고, 도구 실행을 요청(`tools/call`)하고, 결과를 받아 Host에 전달합니다.
3. 매출 데이터베이스 조회·계산 같은 실제 기능을 도구로 제공하고, 요청이 오면 실행해 결과를 반환합니다.
4. 아닙니다. Server는 기능을 제공하는 역할이면 충분하며, LLM 호출과 최종 답변 생성은 일반적으로 Host에서 담당합니다.

**3. MCP와 Tool Calling**

1. `MCPServer()`로 Server를 만들고 함수 위에 `@mcp.tool()` 데코레이터를 붙여 등록합니다. SDK가 함수 이름·docstring·타입 힌트로 도구 정보와 입력 스키마를 만들어 줍니다.
2. 도구 탐색(Tool Discovery)이라고 합니다. Python SDK에서는 `client.list_tools()`, MCP 메서드로는 `tools/list`입니다.
3. 아닙니다. `call_tool()`은 정해진 도구를 실행해 달라고 Server에 요청하는 **통신**이고, 어떤 도구를 어떤 매개변수로 쓸지는 LLM(또는 개발자의 코드)이 **판단**합니다. 1절 6번 코드는 LLM 없이 개발자가 직접 호출했습니다.
4. 서로 대체하는 관계가 아니라 함께 쓰는 관계입니다. Tool Calling은 LLM이 도구 사용을 요청하고 결과를 활용하는 방식이고, MCP는 그 도구를 표준화된 방식으로 제공·연결하는 프로토콜입니다. LLM이 Tool Calling으로 도구를 고르면, Host가 MCP Client를 통해 실행할 수 있습니다.

</details>

---

## 2. MCP Host·Client·Server의 역할

기업에서 매출과 재고 데이터를 함께 분석하는 AI Assistant를 개발하고 있습니다.

이 AI Assistant는 다음 두 시스템에 접근해야 합니다.

| 외부 시스템 | 제공하는 기능 |
| --- | --- |
| 매출 관리 시스템 | 상품군별 매출 조회 및 분석 |
| 재고 관리 시스템 | 상품군별 현재 재고 조회 |

사용자는 다음과 같이 질문했습니다.

**사용자 질문**

> 지난주보다 매출이 가장 많이 감소한 상품군을 찾고, 해당 상품군의 재고 상태도 확인해 주세요.

이 요청을 처리하려면 매출 관리 시스템에서 먼저 데이터를 조회하고, 결과로 확인된 상품군을 기준으로 재고 관리 시스템의 데이터를 조회해야 합니다.

MCP를 이용한다면 두 시스템의 기능을 각각 MCP Server로 제공할 수 있습니다.

**MCP 구성 예시**

```text
              사용자
                │
                ▼
        ┌─────────────────┐
        │    MCP Host     │
        │  AI Assistant   │
        │                 │
        │  LLM 및 실행 관리 │
        └─────────────────┘
                │
       ┌────────┴────────┐
       │                 │
       ▼                 ▼
 ┌──────────┐       ┌──────────┐
 │ Client A │       │ Client B │
 └──────────┘       └──────────┘
       │                 │
       ▼                 ▼
 ┌──────────┐       ┌──────────┐
 │ 매출 MCP │       │ 재고 MCP │
 │  Server  │       │  Server  │
 └──────────┘       └──────────┘
       │                 │
       ▼                 ▼
   매출 데이터          재고 데이터
```

이 구조에서 각 구성 요소의 역할은 다음과 같습니다.

**MCP Host**

사용자의 질문을 받고 LLM과 상호작용하며, 필요한 MCP 연결과 실행 흐름을 관리합니다.

**MCP Client**

MCP Server에 연결하여 도구 목록을 확인하고 실행 요청과 결과를 주고받습니다.

**MCP Server**

실제 매출·재고 조회 기능을 제공하고 요청에 따라 해당 기능을 실행합니다.

예를 들어 다음과 같이 동작할 수 있습니다.

1. 사용자가 매출 감소 상품군과 재고 확인을 요청합니다.
2. Host의 LLM이 매출 분석이 필요하다고 판단합니다.
3. Client A가 매출 MCP Server에 도구 실행을 요청합니다.
4. 매출 MCP Server가 의류 매출이 300만 원 감소했다는 결과를 반환합니다.
5. Host는 해당 결과를 LLM에 전달합니다.
6. LLM이 의류 재고 조회가 필요하다고 판단합니다.
7. Client B가 재고 MCP Server에 도구 실행을 요청합니다.
8. 재고 MCP Server가 의류의 재고 상태를 반환합니다.
9. Host의 LLM이 두 결과를 종합하여 답변합니다.

여기서 중요한 점은 **Host·Client·Server가 모두 같은 역할을 수행하는 것이 아니라, AI 애플리케이션 관리·MCP 통신·실제 기능 제공이라는 역할을 나누어 담당한다는 것**입니다.

**핵심 개념**

- **MCP Host:** 사용자·LLM과 상호작용하고 하나 이상의 MCP Client를 관리하는 AI 애플리케이션
- **MCP Client:** 특정 MCP Server와 연결하여 MCP 메시지를 주고받는 구성 요소
- **MCP Server:** Tools·Resources·Prompts 등의 기능을 제공하는 프로그램
- **Transport:** MCP Client와 Server 사이에서 메시지를 전달하는 통신 방식
- **Tool Discovery:** MCP Server가 제공하는 도구 목록과 입력 구조를 확인하는 과정
- **Tool Invocation:** MCP Server에 특정 도구의 실행을 요청하는 과정

### 1. MCP Host의 역할

MCP Host는 사용자가 실제로 이용하는 AI 애플리케이션입니다.

예를 들어 다음과 같은 프로그램이 MCP Host가 될 수 있습니다.

- AI 챗봇
- AI 기능이 포함된 개발 도구
- 사내 업무용 AI Assistant
- 데이터 분석 자동화 애플리케이션

MCP Host는 하나 이상의 MCP Client를 관리하여 외부 도구와 데이터에 접근하도록 구성할 수 있습니다.

주요 역할은 다음과 같습니다.

| 역할 | 설명 |
| --- | --- |
| 사용자와 상호작용 | 질문을 입력받고 결과를 제공 |
| LLM 연동 | 사용자 요청을 모델에 전달하고 응답 처리 |
| Client 관리 | 필요한 MCP Server와의 연결 관리 |
| 도구 사용 제어 | 허용된 도구와 실행 조건 관리 |
| 결과 전달 | MCP 도구 결과를 LLM이나 애플리케이션에 전달 |
| 권한·보안 관리 | 외부 시스템 접근 및 승인 기준 관리 |

예를 들어 매출 분석 AI Assistant에서는 사용자의 질문을 받은 뒤 LLM에 필요한 도구 정보를 제공할 수 있습니다.

LLM이 매출 조회 도구 사용을 요청하면 Host는 적절한 MCP Client를 통해 실행하도록 구성할 수 있습니다.

다만 MCP Host가 모든 도구를 직접 실행하는 것은 아닙니다.

실제 기능 실행은 연결된 MCP Server가 담당할 수 있습니다.

또한 Host는 LLM의 도구 호출 요청을 무조건 실행하는 것이 아니라, 실행을 허용할지 판단하고 필요한 경우 사람의 승인을 요청하도록 구성할 수 있습니다.

### 2. MCP Client의 역할

MCP Client는 MCP Host 내부에서 특정 MCP Server와 통신하는 구성 요소입니다.

MCP Client의 주요 역할은 다음과 같습니다.

1. MCP Server에 연결합니다.
2. Server가 지원하는 기능을 확인합니다.
3. 제공되는 도구 목록을 조회합니다.
4. 도구 실행 요청을 전달합니다.
5. 실행 결과를 수신합니다.
6. 결과를 Host가 활용할 수 있도록 전달합니다.

예를 들어 매출 관리 MCP Server가 다음 도구를 제공한다고 가정하겠습니다.

- `get_sales_data`
- `get_sales_change`
- `get_largest_decrease`

MCP Client는 Server에 도구 목록을 요청하여 이러한 정보를 확인할 수 있습니다.

이후 Host에서 특정 도구의 실행이 필요하다고 판단하면 해당 도구의 이름과 매개변수를 MCP Server에 전달할 수 있습니다.

MCP Client는 도구를 실행하는 서버와 실제 AI 애플리케이션 사이에서 MCP 통신을 담당합니다.

여기서 주의할 점은 MCP Client가 반드시 별도 프로그램이나 독립된 서버여야 하는 것은 아니라는 점입니다.

일반적으로 MCP Client는 Host 내부의 구성 요소로 동작합니다.

> ✏️ **[보충]** 2번 "Server가 지원하는 기능을 확인합니다"는 연결 직후의 `initialize` 단계에서 이루어집니다. Client와 Server가 프로토콜 버전과 서로 지원하는 기능(tools·resources·prompts 지원 여부 등)을 교환합니다. Python SDK에서는 `async with Client(...)`에 들어갈 때 자동으로 처리됩니다(참고자료 6-3 끝의 JSON-RPC 예시 참고).

### 3. MCP Server의 역할

MCP Server는 외부 데이터나 기능을 MCP 방식으로 제공하는 프로그램입니다.

예를 들어 다음과 같은 Server를 구성할 수 있습니다.

| MCP Server | 제공하는 기능 |
| --- | --- |
| 매출 관리 Server | 매출 데이터 조회·증감률 계산 |
| 재고 관리 Server | 재고 현황 조회 |
| 파일 관리 Server | 파일 목록 확인·내용 조회 |
| 데이터베이스 Server | 허용된 데이터베이스 쿼리 |
| 외부 API Server | 기상·공공데이터 등 조회 |

MCP Server는 도구의 기능과 입력 구조를 제공하고, Client가 실행을 요청하면 실제 작업을 수행합니다.

예를 들어 다음과 같은 Python 함수를 MCP 도구로 등록할 수 있습니다.

```python
from mcp.server import MCPServer

mcp = MCPServer("sales-analysis")


@mcp.tool()
def get_sales_change(category: str) -> dict:
    """상품군별 매출 증감률을 계산합니다."""

    sales = {
        "의류": {
            "previous": 10000000,
            "current": 7000000
        }
    }

    if category not in sales:
        return {
            "status": "error",
            "message": "존재하지 않는 상품군입니다."
        }

    values = sales[category]

    growth = (
        (values["current"] - values["previous"])
        / values["previous"]
        * 100
    )

    return {
        "status": "success",
        "category": category,
        "growth_rate": round(growth, 2)
    }
```

이 코드는 다음과 같이 구성되어 있습니다.

- `MCPServer()`: MCP Server 생성
- `@mcp.tool()`: Python 함수를 MCP 도구로 등록
- `get_sales_change()`: 실제 매출 계산 수행
- `category`: 도구 실행에 필요한 입력
- 반환값: 도구 실행 결과

MCP Server는 이처럼 도구를 제공하는 역할을 수행합니다.

LLM을 직접 호출하거나 사용자의 최종 답변을 생성하는 기능이 반드시 포함되어야 하는 것은 아닙니다.

### 4. Host와 Client, Server의 연결 관계

MCP에서는 하나의 Host가 여러 MCP Client를 관리할 수 있습니다.

일반적으로 하나의 MCP Client 인스턴스는 하나의 MCP Server와 연결되는 구조입니다.

예를 들어 다음과 같습니다.

```text
             MCP Host
                │
        ┌───────┴───────┐
        │               │
    MCP Client A    MCP Client B
        │               │
        ▼               ▼
  매출 MCP Server   재고 MCP Server
```

이때 매출 MCP Client는 매출 MCP Server와 통신합니다.

재고 MCP Client는 재고 MCP Server와 통신합니다.

Host는 각각의 Client를 관리하여 두 Server의 도구를 활용할 수 있습니다.

다만 Client와 Server 사이의 1:1 관계는 Client 인스턴스 하나가 특정 Server에 연결된다는 의미입니다.

하나의 원격 MCP Server에 여러 AI 애플리케이션이 각각 자신의 Client를 통해 연결할 수도 있습니다.

따라서 MCP Server 하나가 오직 하나의 Client에서만 사용될 수 있다는 의미는 아닙니다.

> ✏️ **[보충]** 연결 방식에 따라 차이가 있습니다. **STDIO** Server는 Host가 자식 프로세스로 직접 띄우므로 보통 그 Host 하나만 사용합니다(Host가 두 개면 Server 프로세스도 두 개 뜸). 여러 애플리케이션이 **같은 Server 하나**에 붙는 것은 주로 Streamable HTTP로 원격 배포한 경우입니다.

### 5. MCP Client와 Server의 통신 과정

MCP Client와 Server 사이에서는 MCP에서 정의한 메시지 형식을 이용하여 정보를 주고받습니다.

대표적으로 다음 두 가지 작업을 생각할 수 있습니다.

**① 도구 목록 확인**

Client가 Server에서 어떤 도구를 제공하는지 조회합니다.

MCP에서는 이러한 요청을 `tools/list` 메서드로 표현합니다.

**② 도구 실행**

Client가 특정 도구의 실행을 요청합니다.

MCP에서는 이러한 요청을 `tools/call` 메서드로 표현합니다.

이를 정리하면 다음과 같습니다.

| MCP 메서드 | 역할 |
| --- | --- |
| `tools/list` | Server가 제공하는 도구 목록 조회 |
| `tools/call` | 특정 도구 실행 요청 |
| `resources/list` | 이용 가능한 Resource 목록 조회 |
| `resources/read` | Resource 내용 조회 |
| `prompts/list` | 제공되는 Prompt 목록 조회 |
| `prompts/get` | 특정 Prompt 조회 |

MCP는 이러한 메시지 교환에 JSON-RPC를 사용합니다.

JSON-RPC는 프로그램 사이에서 메서드 이름과 매개변수, 요청 식별자 등을 주고받기 위한 규칙입니다.

다만 실제 Python 개발에서는 MCP SDK가 통신 처리의 상당 부분을 담당하므로, 모든 메시지를 개발자가 직접 작성할 필요는 없습니다.

> ✏️ **[보충]** Python SDK의 메서드와 MCP 메서드는 다음처럼 대응합니다.
>
> | Python SDK (`Client`) | MCP 메서드 |
> | --- | --- |
> | `list_tools()` | `tools/list` |
> | `call_tool(name, arguments)` | `tools/call` |
> | `list_resources()` | `resources/list` |
> | `read_resource(uri)` | `resources/read` |
> | `list_prompts()` | `prompts/list` |
> | `get_prompt(name, arguments)` | `prompts/get` |
>
> `tools/call` 요청이 실제로 어떤 JSON으로 오가는지는 참고자료 6-3 끝에 예시가 있습니다.

### 6. MCP의 연결 방식: STDIO와 Streamable HTTP

MCP Client와 Server는 서로 다른 방식으로 연결될 수 있습니다.

대표적인 방식은 다음과 같습니다.

**① STDIO**

로컬에서 실행되는 MCP Server와 표준 입력·출력을 이용하여 통신하는 방식입니다.

예를 들어 AI 개발 도구가 로컬 Python 프로그램을 MCP Server로 실행하여 도구를 사용할 수 있습니다.

**② Streamable HTTP**

HTTP를 이용하여 MCP Client와 Server가 통신하는 방식입니다.

원격에 배포된 MCP Server와 연결할 때 활용할 수 있습니다.

| 구분 | STDIO | Streamable HTTP |
| --- | --- | --- |
| 대표 환경 | 로컬 프로그램 | 원격 또는 네트워크 서비스 |
| 통신 방식 | 표준 입력·출력 | HTTP |
| 활용 사례 | 로컬 파일·개발 도구 연동 | 사내 API·원격 업무 시스템 연동 |
| 주요 고려사항 | 로컬 프로그램 실행 권한 | 네트워크·인증·접근 권한 |

두 방식은 Client와 Server 사이의 통신 방법이 다를 뿐, MCP 도구를 제공하고 호출한다는 기본 원리는 같습니다.

또한 MCP 버전에 따라 연결 설정과 초기 통신 방식이 달라질 수 있습니다.

이번 강의에서는 Python SDK가 이러한 부분을 처리하도록 하고, Host·Client·Server의 역할과 도구 호출 과정에 집중하겠습니다.

> ✏️ **[보충]** 이번 강의의 실습 코드(`Client(mcp)`)는 STDIO도 HTTP도 아닌 **메모리 내 연결**입니다(1절 6번 ④ 보충 참고). 세 방식 모두 `list_tools()`·`call_tool()` 코드는 똑같고, `Client(...)`에 무엇을 넘기느냐만 달라집니다.

### 7. Python으로 두 MCP Server를 연결하기

이번에는 하나의 프로그램에서 매출 관리 MCP Server와 재고 관리 MCP Server를 연결해 보겠습니다.

앞선 1절에서는 하나의 MCP Server에 연결하여 도구를 호출했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 섹션에서는" → "앞선 1절에서는"

이번에는 두 MCP Server를 각각 별도의 MCP Client로 연결하여 하나의 애플리케이션이 여러 Server를 활용하는 구조를 확인하겠습니다.

**실습 목표**

1. 매출 관리 MCP Server를 생성합니다.
2. 재고 관리 MCP Server를 생성합니다.
3. 각 Server에 Python 분석 함수를 등록합니다.
4. 두 MCP Client를 각각 연결합니다.
5. 각 Server에서 제공하는 도구 목록을 확인합니다.
6. 매출 분석 결과를 이용하여 재고 조회 도구를 호출합니다.

이번 실습에서는 Host의 연결 관리 역할을 이해하기 위해 Python 코드에서 도구 실행 순서를 직접 지정합니다.

따라서 LLM API 호출은 포함하지 않습니다.

**실행 환경 준비**

Python 3.11 이상에서 MCP Python SDK 2.x를 사용합니다.

```bash
uv add "mcp[cli]>=2,<3"
```

**전체 실행 코드**

다음 코드를 `mcp_multi_server_demo.py` 파일로 저장합니다.

```python
import asyncio
import json

from mcp import Client
from mcp.server import MCPServer

# 1. 두 개의 MCP Server 생성
sales_server = MCPServer("sales-analysis")
inventory_server = MCPServer("inventory-management")

# 2. 가상 매출 데이터
sales_data = {
    "의류": {
        "previous": 10000000,
        "current": 7000000
    },
    "전자제품": {
        "previous": 8000000,
        "current": 8500000
    },
    "생활용품": {
        "previous": 5000000,
        "current": 4500000
    }
}

# 3. 가상 재고 데이터
inventory_data = {
    "의류": {
        "current_stock": 12,
        "minimum_stock": 20
    },
    "전자제품": {
        "current_stock": 110,
        "minimum_stock": 50
    },
    "생활용품": {
        "current_stock": 35,
        "minimum_stock": 30
    }
}

# 4. 매출 MCP Server의 도구 등록
@sales_server.tool()
def get_largest_decrease() -> dict:
    """매출 감소액이 가장 큰 상품군을 반환합니다."""

    changes = {
        category: values["current"] - values["previous"]
        for category, values in sales_data.items()
    }

    if not changes:
        return {
            "status": "error",
            "message": "분석할 매출 데이터가 없습니다."
        }

    category = min(changes, key=changes.get)
    change = changes[category]

    if change >= 0:
        return {
            "status": "no_decrease"
        }

    return {
        "status": "success",
        "category": category,
        "change": change
    }


# 5. 재고 MCP Server의 도구 등록
@inventory_server.tool()
def get_inventory_status(category: str) -> dict:
    """지정한 상품군의 재고 상태를 반환합니다."""

    if category not in inventory_data:
        return {
            "status": "error",
            "message": "존재하지 않는 상품군입니다."
        }

    values = inventory_data[category]

    current = values["current_stock"]
    minimum = values["minimum_stock"]

    return {
        "status": "success",
        "category": category,
        "current_stock": current,
        "minimum_stock": minimum,
        "below_minimum": current < minimum
    }


# 6. Host 역할을 확인하는 실행 함수
async def main():

    # 각 Server에 별도의 Client 연결
    async with Client(sales_server) as sales_client:
        async with Client(inventory_server) as inventory_client:

            # 7. Server별 도구 목록 조회
            sales_tools = await sales_client.list_tools()
            inventory_tools = await inventory_client.list_tools()

            print("=== 매출 Server 도구 ===")
            for tool in sales_tools.tools:
                print(tool.name)

            print("\n=== 재고 Server 도구 ===")
            for tool in inventory_tools.tools:
                print(tool.name)

            # 8. 매출 분석 도구 호출
            sales_result = await sales_client.call_tool(
                "get_largest_decrease",
                {}
            )

            if sales_result.is_error:
                raise RuntimeError("매출 도구 실행 실패")

            sales = sales_result.structured_content

            if sales is None:
                sales = json.loads(sales_result.content[0].text)

            if sales["status"] == "no_decrease":
                print("매출 감소 상품군이 없습니다.")
                return

            if sales["status"] != "success":
                print("매출 분석 실패:", sales["message"])
                return

            print("\n=== 매출 분석 결과 ===")
            print(sales)

            # 9. 매출 분석 결과에서 상품군 추출
            category = sales["category"]

            # 10. 재고 조회 도구 호출
            inventory_result = await inventory_client.call_tool(
                "get_inventory_status",
                {"category": category}
            )

            if inventory_result.is_error:
                raise RuntimeError("재고 도구 실행 실패")

            inventory = inventory_result.structured_content

            if inventory is None:
                inventory = json.loads(inventory_result.content[0].text)

            if inventory["status"] != "success":
                print("재고 조회에 실패했습니다.")
                return

            print("\n=== 재고 조회 결과 ===")
            print(inventory)

            # 11. 두 결과 종합
            print("\n=== 최종 결과 ===")
            print(
                f"매출 감소액이 가장 큰 상품군: {category}"
            )
            print(
                f"매출 증감액: {sales['change']:,}원"
            )
            print(
                f"현재 재고: {inventory['current_stock']}개"
            )
            print(
                f"관리 기준: {inventory['minimum_stock']}개"
            )
            print(
                "기준 미만 여부:",
                inventory["below_minimum"]
            )


# 12. 실행
if __name__ == "__main__":
    asyncio.run(main())
```

**코드 실행**

```bash
uv run python mcp_multi_server_demo.py
```

> ✏️ **[실행 확인]** `mcp==2.3.0`에서 위 코드를 그대로 실행한 출력입니다.
>
> ```text
> === 매출 Server 도구 ===
> get_largest_decrease
>
> === 재고 Server 도구 ===
> get_inventory_status
>
> === 매출 분석 결과 ===
> {'status': 'success', 'category': '의류', 'change': -3000000}
>
> === 재고 조회 결과 ===
> {'status': 'success', 'category': '의류', 'current_stock': 12, 'minimum_stock': 20, 'below_minimum': True}
>
> === 최종 결과 ===
> 매출 감소액이 가장 큰 상품군: 의류
> 매출 증감액: -3,000,000원
> 현재 재고: 12개
> 관리 기준: 20개
> 기준 미만 여부: True
> ```
>
> 감소액은 의류 -300만 원, 생활용품 -50만 원이므로 `min()`이 의류를 고릅니다. 의류 재고 12개는 기준 20개 미만이라 `below_minimum`이 `True`입니다.

**코드 설명**

**① 두 MCP Server 생성**

```python
sales_server = MCPServer("sales-analysis")
inventory_server = MCPServer("inventory-management")
```

매출 관리 기능과 재고 관리 기능을 서로 다른 Server로 구성합니다.

**② Server별 도구 등록**

매출 Server에는 `get_largest_decrease()`를 등록합니다.

재고 Server에는 `get_inventory_status()`를 등록합니다.

**③ 두 MCP Client 연결**

```python
async with Client(sales_server) as sales_client:
    async with Client(inventory_server) as inventory_client:
```

각 Client가 서로 다른 Server와 연결됩니다.

이번에는 하나의 Python 프로그램 안에서 Server 객체에 직접 연결하는 방식으로 실습합니다.

따라서 별도의 서버 프로세스나 네트워크 요청 없이 MCP 연결과 도구 호출을 확인할 수 있습니다.

**④ 도구 목록 확인**

각 Client에서 `list_tools()`를 호출하여 해당 Server가 제공하는 도구를 확인합니다.

**⑤ 매출 분석 도구 호출**

`sales_client.call_tool()`을 이용하여 매출 감소액이 가장 큰 상품군을 조회합니다.

> ✏️ **[보충]** `get_largest_decrease()`처럼 매개변수가 없는 도구도 `arguments` 자리에 빈 딕셔너리 `{}`를 넘깁니다.

**⑥ 첫 번째 실행 결과 활용**

매출 분석 결과에서 `category` 값을 추출합니다.

**⑦ 재고 도구 호출**

앞서 확인한 상품군을 `inventory_client.call_tool()`에 전달하여 재고를 조회합니다.

**⑧ 실행 결과 확인**

`is_error`를 이용하여 MCP 도구 실행의 오류 여부를 확인합니다.

또한 `structured_content`에서 구조화된 반환값을 가져옵니다.

> ✏️ **[실행 확인 · 주의] 이 코드에서는 `structured_content`가 `None`입니다.**
> 실제로 실행해 보면 두 도구 모두 `structured_content`가 `None`이고, 코드는 그 아래의 `json.loads(...content[0].text)` 대체 경로로 결과를 읽습니다. 출력은 같아서 겉으로는 차이가 보이지 않습니다.
>
> 원인은 반환 타입 힌트입니다. `-> dict`처럼 **키·값 타입이 없는 `dict`**는 SDK가 출력 스키마(`output_schema`)를 만들지 않아 구조화된 결과가 생기지 않습니다(`mcp==2.3.0`에서 확인).
>
> | 반환 타입 힌트 | `output_schema` | `structured_content` |
> | --- | --- | --- |
> | `-> dict` (이번 강의 코드) | `None` | `None` |
> | `-> dict[str, Any]` | 생성됨 | 딕셔너리 |
> | `-> dict[str, str \| float]` (참고자료 `server.py`) | 생성됨 | 딕셔너리 |
> | `-> TypedDict` 클래스 | 키별 타입까지 생성됨 | 딕셔너리 |
>
> 그래서 교안 코드의 `if ... is None:` 대체 처리가 꼭 필요합니다. 이 줄을 빼면 `sales["status"]`에서 `TypeError: 'NoneType' object is not subscriptable`이 납니다. 반대로 반환 타입을 `dict[str, Any]`(`from typing import Any`)로 바꾸면 대체 경로 없이 `structured_content`로 바로 읽힙니다.

**⑨ 최종 결과 종합**

매출과 재고 결과를 함께 출력합니다.

이번 실습에서는 하나의 프로그램이 두 MCP Client를 관리하므로 Host가 여러 Server의 기능을 조합하는 구조를 이해할 수 있습니다.

다만 이번 코드에는 LLM이 포함되어 있지 않습니다.

도구 선택과 호출 순서는 Python 코드에서 미리 정의했으므로 **MCP를 활용한 자동화 워크플로우 예제이며, AI Agent 구현은 아닙니다.**

실제 AI Agent에서는 Host의 LLM이 필요한 도구를 판단하고 MCP Client를 통해 실행하도록 구성할 수 있습니다.

### 8. MCP Host와 LLM의 관계

앞선 예제에서는 Python에서 도구를 직접 호출했습니다.

하지만 실제 AI Agent에서는 Host에서 LLM을 활용하여 도구를 선택하도록 구성할 수 있습니다.

예를 들어 다음과 같은 질문이 있다고 가정하겠습니다.

> 매출이 가장 많이 감소한 상품군의 재고 상태도 확인해 주세요.

| 단계 | 동작 |
| --- | --- |
| Host의 LLM | 매출 분석 도구가 필요하다고 판단합니다. |
| 매출 MCP Client | 매출 Server에 도구 호출을 요청합니다. |
| 매출 MCP Server | 실제 매출 데이터를 계산하고 결과를 반환합니다. |
| Host의 LLM | 매출 감소 상품군이 의류임을 확인하고, 재고 조회가 필요하다고 판단합니다. |
| 재고 MCP Client | 재고 Server에 의류 재고 조회를 요청합니다. |
| 재고 MCP Server | 재고 데이터를 확인하고 결과를 반환합니다. |
| Host의 LLM | 두 결과를 바탕으로 최종 답변을 생성합니다. |

이러한 구조에서 LLM은 MCP Server 내부에 반드시 포함되어야 하는 것은 아닙니다.

Host에서 LLM을 호출하고 필요한 MCP 도구를 선택하도록 구성할 수 있습니다.

예를 들어 OpenAI API를 이용하는 경우에는 다음과 같은 모델을 사용할 수 있습니다.

```python
MODEL = "gpt-5.6-luna"
```

> ✏️ **[보충]** `gpt-5.6-luna`는 강의 자료에 적힌 이름입니다. 모델 이름은 자주 바뀌므로, 오류가 나면 OpenAI 문서에서 현재 사용할 수 있는 이름을 확인하세요.

실제 모델 호출과 MCP 도구 실행을 연결하는 과정은 이후 MCP 활용 실습에서 다룹니다.

> ✏️ **[보충]** 여러 Server의 도구를 LLM 하나에 함께 주려면, Host가 두 Client의 `list_tools()` 결과를 합쳐 하나의 도구 목록으로 만들고 **"도구 이름 → 담당 Client"** 표를 따로 들고 있어야 합니다. LLM이 `get_inventory_status`를 고르면 그 표를 보고 `inventory_client.call_tool()`로 보내는 식입니다. 아래 9번의 "도구 이름 중복" 문제가 바로 이 표를 만들 때 생깁니다.

### 9. MCP 연결과 실행 결과 검증

MCP Server가 여러 개 연결되면 각 도구의 실행 결과와 권한을 구분하여 확인해야 합니다.

예를 들어 다음과 같은 사항을 점검할 수 있습니다.

| 검증 대상 | 확인할 사항 |
| --- | --- |
| Host | 필요한 Client만 연결했는가? |
| Client | 올바른 Server에 요청했는가? |
| Server | 허용된 도구와 데이터만 제공하는가? |
| 도구 입력 | 매개변수가 올바른가? |
| 도구 실행 | 오류 없이 실행되었는가? |
| 반환 데이터 | 구조와 값이 적절한가? |
| 최종 답변 | 실제 도구 결과와 일치하는가? |

특히 하나의 Host가 여러 Server에 연결된 경우에는 도구 이름이 중복될 수도 있습니다.

예를 들어 두 Server가 모두 `search`라는 이름의 도구를 제공할 수 있습니다.

이때 Host는 어떤 Server의 `search` 도구인지 구분하여 요청을 전달해야 합니다.

> ✏️ **[보충]** 흔히 쓰는 방법은 Host가 LLM에 도구를 넘길 때 이름 앞에 Server 이름을 붙이는 것입니다. 예를 들어 `sales__search`, `inventory__search`처럼 바꿔서 주고, LLM이 고른 이름을 다시 쪼개 해당 Client에 원래 이름 `search`로 요청합니다. 실제 MCP 지원 애플리케이션들도 대부분 이런 식으로 이름을 구분합니다.

또한 MCP Server에 연결했다고 해서 해당 Server가 제공하는 모든 도구의 실행을 무조건 허용해야 하는 것은 아닙니다.

데이터 수정·삭제·외부 전송처럼 실제 시스템에 영향을 줄 수 있는 작업은 권한과 승인 기준을 별도로 적용해야 합니다.

### 10. MCP Host·Client·Server의 역할 정리

세 구성 요소의 차이를 다시 정리하면 다음과 같습니다.

| 구분 | MCP Host | MCP Client | MCP Server |
| --- | --- | --- | --- |
| 주요 역할 | AI 애플리케이션 관리 | MCP 통신 | 외부 기능 제공 |
| 사용자와 상호작용 | 일반적으로 담당 | 직접적인 역할 아님 | 직접적인 역할 아님 |
| LLM 연동 | 담당 가능 | 자체적으로 필수 아님 | 자체적으로 필수 아님 |
| 도구 목록 확인 | Client를 통해 활용 | Server에 요청 | 도구 정보 제공 |
| 실제 도구 실행 | 실행을 조정·허용 | 실행 요청 전달 | 실제 기능 수행 |
| 결과 처리 | LLM 또는 사용자에게 전달 | Server 결과 수신 | 실행 결과 반환 |

여기서 중요한 점은 세 구성 요소의 역할을 혼동하지 않는 것입니다.

- **Host:** AI 애플리케이션을 관리하고 LLM과 사용자 사이의 상호작용을 담당합니다.
- **Client:** MCP Server에 연결하여 요청과 응답을 전달합니다.
- **Server:** 외부 데이터와 도구 등의 기능을 제공합니다.

이러한 역할 분리가 MCP 구조의 핵심입니다.

또한 MCP는 외부 도구와 데이터를 연결하는 통신 규칙을 제공하지만, LLM이 어떤 도구를 언제 사용할지 판단하는 Agent 설계 자체를 대신하지는 않습니다.

**MCP Host·Client·Server 구조를 이해할 때는 AI 애플리케이션 관리, MCP 통신, 실제 도구 실행이라는 세 역할을 구분하고, 여러 Server의 결과를 하나의 업무 흐름에서 활용하는 방법을 이해하는 것이 중요합니다.**

---

### 연습문제 2. MCP Host·Client·Server의 역할과 연결 구조

다음 문제를 통해 MCP Host·Client·Server의 역할과 연결 구조를 확인해 보겠습니다.

#### 문제 1. MCP 구성 요소 구분

데이터 분석 AI Assistant가 다음과 같이 구성되어 있습니다.

```text
사용자
   ↓
AI Assistant
   ↓
MCP Client
   ↓
매출 MCP Server
   ↓
매출 데이터베이스
```

1. 위 구조에서 MCP Host에 해당하는 것은 무엇인가요?
2. MCP Client는 어떤 역할을 수행하나요?
3. MCP Server는 어떤 역할을 수행하나요?
4. MCP Server가 반드시 LLM을 직접 실행해야 하나요?

#### 문제 2. 여러 MCP Server 연결

기업에서 매출 관리 MCP Server와 재고 관리 MCP Server를 운영하고 있습니다.

AI Assistant는 다음과 같은 요청을 받았습니다.

> 매출이 가장 많이 감소한 상품군을 확인하고, 해당 상품군의 재고 현황도 알려주세요.

1. 이 업무에 필요한 MCP Server는 몇 개인가요?
2. 하나의 Host에서 두 Server에 연결하려면 일반적으로 MCP Client를 어떻게 구성하나요?
3. 먼저 실행해야 할 도구는 무엇인가요?
4. 첫 번째 도구에서 확인한 상품군은 두 번째 도구에서 어떻게 활용되나요?

#### 문제 3. MCP 통신과 Agent의 역할

다음과 같은 코드가 있습니다.

```python
result = await client.call_tool(
    "get_sales_change",
    {"category": "의류"}
)
```

1. `client.call_tool()`은 어떤 작업을 수행하나요?
2. 이 코드가 실행되었다는 사실만으로 LLM이 도구를 선택했다고 볼 수 있나요?
3. MCP Server가 반환한 결과를 LLM의 최종 답변에 활용하려면 어떤 추가 과정이 필요한가요?
4. 도구가 정상 실행되었더라도 최종 답변의 정확성을 검증해야 하는 이유는 무엇인가요?

<details>
<summary><b>예시 답안 (클릭해서 펼치기)</b></summary>

> ✏️ **[보충]** 받은 교안에는 예시 답안의 내용이 들어 있지 않아, 본문 내용을 바탕으로 새로 작성했습니다.

**1. MCP 구성 요소 구분**

1. AI Assistant가 Host입니다. MCP Client는 보통 이 Host 내부의 구성 요소로 동작합니다.
2. 매출 MCP Server에 연결해 도구 목록을 조회하고, 도구 실행 요청을 전달하고, 결과를 받아 Host에 넘깁니다.
3. 매출 데이터베이스에 접근하는 조회·계산 기능을 도구로 제공하고, 요청에 따라 실행해 결과를 반환합니다.
4. 아닙니다. LLM 호출과 답변 생성은 일반적으로 Host가 담당하고, Server는 기능 제공만 해도 됩니다.

**2. 여러 MCP Server 연결**

1. 매출 관리 MCP Server와 재고 관리 MCP Server, 두 개입니다.
2. Server마다 Client를 하나씩 만듭니다. 매출 Server용 Client와 재고 Server용 Client를 Host가 함께 관리합니다(2절 7번 코드의 `sales_client`, `inventory_client`).
3. 매출 Server의 `get_largest_decrease`처럼 매출 감소액이 가장 큰 상품군을 찾는 도구를 먼저 실행해야 합니다. 어떤 상품군의 재고를 볼지가 이 결과로 정해지기 때문입니다.
4. 첫 번째 결과의 `category` 값(예: `"의류"`)을 꺼내 재고 도구 `get_inventory_status`의 `category` 매개변수로 넘깁니다. 이때 첫 번째 결과의 `status`가 `success`인지 먼저 확인해야 합니다.

**3. MCP 통신과 Agent의 역할**

1. 연결된 MCP Server에 `tools/call` 요청을 보내 `get_sales_change` 도구를 `category="의류"`로 실행하게 하고, 그 결과(`CallToolResult`)를 받아 옵니다.
2. 아닙니다. 도구 이름과 매개변수를 코드에 직접 적었으므로 개발자가 선택한 것입니다. LLM이 선택했다고 하려면 LLM의 도구 호출 요청에서 이름과 매개변수를 꺼내 넘겨야 합니다.
3. 결과의 `is_error`와 `status`를 확인하고, 결과를 LLM API 형식(Responses API라면 `function_call_output`과 `call_id`)으로 바꿔 LLM에 다시 전달한 뒤 후속 응답을 받아야 합니다. 그 전에 Host가 MCP 도구 목록을 LLM용 Tool Schema로 변환해 제공하는 과정도 필요합니다.
4. 도구가 정확한 값을 반환해도 LLM이 부호·단위를 잘못 읽거나, 결과에 없는 수치를 지어내거나, 다른 상품군 결과와 섞어 설명할 수 있기 때문입니다. 도구 실행의 성공과 답변의 정확성은 별개입니다.

</details>

---

## 3. 기존 Tool Calling 방식과 MCP의 차이

기업에서 매출 데이터를 분석하는 AI Agent를 개발하고 있습니다.

앞선 2장에서는 Python 함수를 작성하고 Tool Calling을 이용하여 LLM이 함수를 호출하도록 구성했습니다.

또한 1~2절에서는 MCP Server를 구현하고, MCP Client를 통해 해당 Server가 제공하는 도구를 호출하는 방법도 학습했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는 … 또한 MCP Server를 구현하고 … 학습했습니다" → Tool Calling은 "앞선 2장", MCP Server는 "1~2절"로 나누어 표현 (같은 강의의 앞 절이므로)

이번에는 두 방식이 어떤 차이가 있는지 비교하겠습니다.

**업무 요청**

> 지난주 대비 이번 주 의류 매출이 얼마나 변했나요?

매출 데이터는 다음과 같습니다.

| 상품군 | 지난주 매출 | 이번 주 매출 |
| --- | --- | --- |
| 의류 | 1,000만 원 | 700만 원 |
| 전자제품 | 800만 원 | 850만 원 |
| 생활용품 | 500만 원 | 450만 원 |

*위 데이터는 수업을 위한 가상의 매출 데이터입니다.*

이 질문을 처리하기 위해 다음 Python 함수를 작성했다고 가정하겠습니다.

```python
def get_sales_change(category: str) -> dict:
    """지정한 상품군의 매출 증감률을 계산합니다."""
    ...
```

이 함수를 AI 애플리케이션에서 사용하는 방법에는 여러 가지가 있습니다.

**방법 A. 기존 Tool Calling 방식**

Python 함수에 대한 Tool Schema를 직접 정의하고, LLM이 호출을 요청하면 애플리케이션이 해당 함수를 실행합니다.

**방법 B. MCP 활용 방식**

Python 함수를 MCP Server의 도구로 등록합니다. MCP를 지원하는 AI 애플리케이션은 MCP Client를 통해 도구 정보를 확인하고 실행을 요청할 수 있습니다.

두 방법 모두 실제 매출을 계산하는 Python 함수는 동일하게 사용할 수 있습니다.

차이가 발생하는 부분은 LLM 또는 AI 애플리케이션에 도구를 제공하고 연결하는 방법입니다.

| 구분 | 직접 Tool Calling | MCP 활용 |
| --- | --- | --- |
| 실제 분석 기능 | Python 함수 | Python 함수 |
| 도구 정보 제공 | 애플리케이션에서 Tool Schema 구성 | MCP Server가 도구 정보 제공 |
| 도구 실행 연결 | 애플리케이션이 직접 연결 | MCP Client·Server를 통해 연결 |
| 여러 AI 앱에서 활용 | 앱별 연결 구현이 필요할 수 있음 | MCP 지원 앱에서 공통 방식으로 연결 가능 |

여기서 중요한 점은 **MCP가 Tool Calling을 대체하는 기술이 아니라는 것**입니다.

Tool Calling은 LLM이 도구 사용을 요청하는 방식이고, MCP는 외부 도구와 데이터를 AI 애플리케이션에 표준화된 방식으로 제공하는 프로토콜입니다.

따라서 두 기술은 함께 활용할 수 있습니다.

**핵심 개념**

- **직접 Tool Calling:** 애플리케이션이 LLM에 도구 정보를 제공하고 함수 실행을 직접 연결하는 방식
- **MCP(Model Context Protocol):** AI 애플리케이션과 외부 도구·데이터의 연동을 표준화하는 프로토콜
- **도구 재사용(Tool Reusability):** 동일한 도구를 여러 프로그램이나 업무에서 활용하는 것
- **도구 탐색(Tool Discovery):** 외부 Server에서 제공하는 도구와 입력 구조를 확인하는 과정
- **연동 방식(Integration Method):** 프로그램에서 외부 기능을 연결하고 실행 결과를 주고받는 방법

### 1. 기존 Tool Calling 방식 복습

앞선 2장에서는 OpenAI Responses API를 이용하여 Tool Calling을 구현했습니다.

기본적인 실행 흐름은 다음과 같습니다.

**직접 Tool Calling**

```text
사용자 질문
    ↓
LLM
(사용 가능한 Tool Schema 확인)
    ↓
도구 호출 요청
(도구 이름 + 매개변수)
    ↓
Python 애플리케이션
(도구 확인 및 실제 함수 실행)
    ↓
함수 실행 결과
    ↓
function_call_output
    ↓
LLM 최종 답변
```

예를 들어 다음과 같은 함수를 작성할 수 있습니다.

```python
def get_sales_change(category: str) -> dict:
    ...
```

그리고 LLM이 함수를 사용할 수 있도록 Tool Schema를 정의합니다.

```python
tool_schema = {
    "type": "function",
    "name": "get_sales_change",
    "description": "지정한 상품군의 매출 증감률을 계산합니다.",
    "parameters": {
        "type": "object",
        "properties": {
            "category": {
                "type": "string",
                "description": "분석할 상품군"
            }
        },
        "required": ["category"],
        "additionalProperties": False
    },
    "strict": True
}
```

LLM이 도구 사용을 요청하면 애플리케이션이 요청을 확인하고 실제 함수를 실행합니다.

이후 실행 결과를 `function_call_output`으로 전달하여 LLM이 최종 답변을 생성하도록 구성합니다.

이 방식에서는 일반적으로 애플리케이션이 다음 작업을 직접 관리합니다.

- Tool Schema 정의
- LLM의 도구 호출 요청 확인
- 도구 이름과 매개변수 검증
- Python 함수 실행
- 실행 결과를 LLM에 전달
- 후속 도구 호출 또는 종료 처리

따라서 직접 Tool Calling 방식에서는 애플리케이션이 LLM과 Python 함수 사이의 연결을 관리합니다.

### 2. MCP를 활용한 도구 연동

MCP에서는 외부 기능을 MCP Server에서 제공합니다.

MCP를 지원하는 AI 애플리케이션은 MCP Client를 통해 Server의 기능에 접근할 수 있습니다.

기본적인 구조는 다음과 같습니다.

**MCP 기반 도구 연동**

```text
사용자 질문
    ↓
MCP Host
(LLM 및 실행 흐름 관리)
    ↓
MCP Client
(도구 목록 확인 및 실행 요청)
    ↓
MCP Server
(실제 Python 함수 제공)
    ↓
함수 실행 결과
    ↓
MCP Client
    ↓
MCP Host
    ↓
LLM 최종 답변
```

예를 들어 MCP Server에서 다음과 같이 함수를 등록할 수 있습니다.

```python
from mcp.server import MCPServer

mcp = MCPServer("sales-analysis")


@mcp.tool()
def get_sales_change(category: str) -> dict:
    """지정한 상품군의 매출 증감률을 계산합니다."""
    ...
```

이렇게 등록하면 MCP Server는 함수 이름, 설명, 매개변수 등의 정보를 도구로 제공할 수 있습니다.

MCP Client는 Server에서 제공하는 도구 목록을 조회하고 해당 도구를 실행할 수 있습니다.

앞서 학습한 Python SDK에서는 다음과 같은 기능을 사용했습니다.

```python
# 제공되는 도구 목록 확인
tools = await client.list_tools()

# 특정 도구 실행
result = await client.call_tool(
    "get_sales_change",
    {"category": "의류"}
)
```

직접 Tool Calling에서는 LLM에 제공할 도구 명세와 실행 연결을 애플리케이션이 직접 구성했습니다.

반면 MCP에서는 도구를 제공하는 Server와 도구를 사용하는 Client 사이의 통신 방식을 표준화할 수 있습니다.

다만 MCP Server에 함수를 등록했다고 해서 LLM이 자동으로 해당 도구를 사용하는 것은 아닙니다.

LLM의 도구 선택과 후속 답변 생성은 MCP Host 또는 Agent가 별도로 담당하도록 구성해야 합니다.

### 3. Tool Calling과 MCP의 역할 차이

두 기술의 차이를 이해하려면 각각 해결하는 문제를 구분하는 것이 좋습니다.

**Tool Calling이 해결하는 문제**

LLM이 외부 도구의 사용을 요청하고, 실행 결과를 활용하도록 연결하는 방법입니다.

예를 들어 다음과 같은 작업입니다.

> LLM이 `get_sales_change`를 선택하고 `category="의류"`를 전달하도록 구성합니다.

**MCP가 해결하는 문제**

AI 애플리케이션이 외부 도구와 데이터에 공통된 방식으로 연결할 수 있도록 하는 방법입니다.

예를 들어 다음과 같은 작업입니다.

> 매출 분석 도구를 MCP Server에서 제공하여 여러 MCP 지원 애플리케이션에서 활용하도록 구성합니다.

두 기술을 비교하면 다음과 같습니다.

| 비교 항목 | Tool Calling | MCP |
| --- | --- | --- |
| 핵심 목적 | LLM의 도구 사용 요청 및 결과 활용 | 외부 도구·데이터 연결의 표준화 |
| 주요 관심사 | 어떤 도구를 어떤 매개변수로 호출할 것인가? | 도구를 어떻게 제공하고 연결할 것인가? |
| 도구 정보 | Function Schema 등 | MCP Tools 명세 |
| 실행 결과 | LLM API의 도구 결과 입력으로 전달 | MCP Tool Result로 반환 |
| 함께 사용 가능 여부 | MCP 도구를 사용할 수 있음 | LLM의 Tool Calling과 연결 가능 |

따라서 Tool Calling과 MCP는 서로 대체하는 관계가 아닙니다.

LLM의 도구 사용 판단에는 Tool Calling이, 외부 도구 제공과 연결에는 MCP가 활용될 수 있습니다.

> ✏️ **[보충]** 두 명세는 생김새가 거의 같아서 변환이 간단합니다. MCP 도구의 `name`·`description`·`input_schema`를 Responses API Tool Schema의 `name`·`description`·`parameters`에 옮겨 담으면 됩니다. 참고자료 9-5 ②의 `host.py`가 이 변환을 하는 코드입니다.

### 4. MCP를 이용한 도구 재사용

MCP의 실무적 장점 중 하나는 외부 도구를 여러 AI 애플리케이션에서 재사용하기 쉽다는 점입니다.

예를 들어 다음과 같은 프로그램이 있다고 가정하겠습니다.

- 데이터 분석 챗봇
- 사내 업무용 AI Assistant
- 개발자를 위한 AI 도구

세 프로그램이 모두 상품군별 매출 분석 기능을 사용하려고 합니다.

**직접 연동 방식**

```text
데이터 분석 챗봇
    └── 자체 매출 조회 연결

업무용 AI Assistant
    └── 자체 매출 조회 연결

개발용 AI
    └── 자체 매출 조회 연결
```

각 프로그램이 서로 다른 방식으로 도구를 관리한다면 기능이나 연결 코드가 중복될 수 있습니다.

**MCP 활용 방식**

```text
데이터 분석 챗봇 ───┐
                   │
업무용 AI Assistant ┼── 매출 MCP Server
                   │          │
개발용 AI ─────────┘          ▼
                         매출 데이터베이스
```

여러 프로그램이 MCP를 지원한다면 동일한 MCP Server의 기능을 활용하도록 구성할 수 있습니다.

예를 들어 매출 데이터 조회 로직이 변경되더라도 MCP Server를 중심으로 수정할 수 있습니다.

다만 실제로는 각 애플리케이션에서 MCP 연결 설정이 필요할 수 있습니다.

또한 사용자 인증과 접근 권한, 지원하는 MCP 기능 등이 다르다면 별도 연동 작업이 필요할 수 있습니다.

따라서 **MCP는 모든 연동 작업을 없애는 기술이 아니라, 외부 도구를 제공하고 사용하는 인터페이스를 공통화하는 기술**입니다.

### 5. 두 방식의 구현 과정 비교

동일한 매출 분석 함수를 사용하더라도 필요한 구현 작업에는 차이가 있습니다.

| 구현 단계 | 직접 Tool Calling | MCP 활용 |
| --- | --- | --- |
| Python 함수 작성 | 필요 | 필요 |
| 도구 설명·입력 구조 | Tool Schema 직접 작성 가능 | MCP SDK에서 함수 정보를 활용 가능 |
| 도구 목록 확인 | 애플리케이션에 정의된 도구 확인 | `tools/list` 사용 |
| 도구 실행 | 애플리케이션이 함수 실행 | MCP Client가 Server에 요청 |
| 결과 반환 | `function_call_output` 등 | MCP Tool Result |
| LLM의 결과 활용 | 애플리케이션에서 연결 | Host의 연동 구현에 따라 연결 |
| 여러 AI 앱에서 활용 | 앱별 연동 관리 가능 | MCP 지원 앱에서 표준 연결 가능 |

여기서 중요한 점은 MCP를 사용하더라도 Python 함수의 실제 기능은 동일할 수 있다는 것입니다.

예를 들어 매출 증감률 계산식이 달라지는 것은 아닙니다.

**매출 증감률(%) = (이번 주 매출 - 지난주 매출) / 지난주 매출 × 100**

매출 계산을 수행하는 Python 함수는 두 방식에서 재사용할 수 있습니다.

차이는 함수 자체보다 함수를 AI 애플리케이션에 제공하고 실행하는 구조에서 발생합니다.

### 6. Python으로 동일한 도구를 두 방식으로 실행하기

이번에는 하나의 매출 분석 함수를 이용하여 직접 Tool Calling과 MCP 방식의 차이를 확인하겠습니다.

앞서 학습한 내용을 연결하기 위해 다음 두 가지 실행 방식을 하나의 예제로 구성합니다.

**방법 A**

OpenAI Responses API에 Tool Schema를 직접 제공하고, LLM의 요청에 따라 Python 함수를 실행합니다.

**방법 B**

같은 분석 함수를 MCP Server의 도구로 등록한 뒤, MCP Client에서 도구 목록을 조회하고 호출합니다.

이번 실습에서는 두 방법의 도구 연결 구조를 비교합니다.

MCP 측은 연결 자체를 확인하기 위해 Python Client에서 직접 호출하며, LLM의 자동 도구 선택은 방법 A에서 확인합니다.

**실행 환경 준비**

Python 3.11 이상에서 다음 패키지를 설치합니다.

```bash
uv add openai python-dotenv "mcp[cli]>=2,<3"
```

프로젝트 폴더의 `.env` 파일에 API 키를 설정합니다.

```text
OPENAI_API_KEY=발급받은_API_키
```

> ✏️ **[보충]** 이 프로젝트에는 세 패키지가 모두 `pyproject.toml`에 있고, `.env`도 `.gitignore`에 등록되어 있어서 따로 설치하지 않아도 됩니다.

**전체 실행 코드**

```python
import asyncio
import json

from dotenv import load_dotenv
from openai import OpenAI

from mcp import Client
from mcp.server import MCPServer

# 1. 공통 매출 데이터
SALES_DATA = {
    "의류": {
        "previous": 10000000,
        "current": 7000000
    },
    "전자제품": {
        "previous": 8000000,
        "current": 8500000
    },
    "생활용품": {
        "previous": 5000000,
        "current": 4500000
    }
}


# 2. 두 방식에서 재사용할 분석 함수
def calculate_sales_change(category: str) -> dict:
    if category not in SALES_DATA:
        return {
            "status": "error",
            "message": "존재하지 않는 상품군입니다."
        }

    values = SALES_DATA[category]

    previous = values["previous"]
    current = values["current"]

    growth = (
        (current - previous) / previous * 100
    )

    return {
        "status": "success",
        "category": category,
        "previous_sales": previous,
        "current_sales": current,
        "growth_rate": round(growth, 2)
    }


# 3. 방법 A: 직접 Tool Calling
def run_direct_tool_calling():
    load_dotenv()
    client = OpenAI()

    tools = [{
        "type": "function",
        "name": "get_sales_change",
        "description": (
            "지정한 상품군의 지난주 대비 "
            "이번 주 매출 증감률을 계산합니다."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "enum": list(SALES_DATA.keys())
                }
            },
            "required": ["category"],
            "additionalProperties": False
        },
        "strict": True
    }]

    response = client.responses.create(
        model="gpt-5.6-luna",
        instructions=(
            "실제 매출 수치는 반드시 도구로 확인하고 "
            "반환된 결과만 이용하여 답변하세요."
        ),
        input="이번 주 의류 매출은 얼마나 변했나요?",
        tools=tools,
        tool_choice="required",
        parallel_tool_calls=False
    )

    tool_outputs = []

    for call in response.output:
        if call.type != "function_call":
            continue

        try:
            if call.name != "get_sales_change":
                raise ValueError("허용되지 않은 도구입니다.")

            arguments = json.loads(call.arguments)

            if set(arguments) != {"category"}:
                raise ValueError("입력 매개변수가 올바르지 않습니다.")

            result = calculate_sales_change(
                arguments["category"]
            )

        except (ValueError, TypeError, KeyError) as e:
            result = {
                "status": "error",
                "message": str(e)
            }

        print("직접 Tool Calling 결과:", result)

        tool_outputs.append({
            "type": "function_call_output",
            "call_id": call.call_id,
            "output": json.dumps(
                result,
                ensure_ascii=False
            )
        })

    if not tool_outputs:
        raise RuntimeError("도구 호출 요청이 없습니다.")

    final_response = client.responses.create(
        model="gpt-5.6-luna",
        previous_response_id=response.id,
        instructions=(
            "도구 결과에 근거하여 답변하세요. "
            "오류가 있으면 값을 추측하지 마세요."
        ),
        input=tool_outputs
    )

    print("LLM 최종 답변:", final_response.output_text)


# 4. 방법 B: MCP Server 생성
mcp = MCPServer("sales-analysis")


# 5. 공통 분석 함수를 MCP 도구로 등록
@mcp.tool()
def get_sales_change(category: str) -> dict:
    """지정한 상품군의 매출 증감률을 계산합니다."""
    return calculate_sales_change(category)


# 6. MCP Client에서 도구 조회 및 실행
async def run_mcp_tool_calling():
    async with Client(mcp) as client:
        tools = await client.list_tools()

        print("\nMCP 제공 도구:")

        for tool in tools.tools:
            print("-", tool.name)

        result = await client.call_tool(
            "get_sales_change",
            {"category": "의류"}
        )

        if result.is_error:
            raise RuntimeError("MCP 도구 실행에 실패했습니다.")

        # MCP 도구 실행 결과 처리
        data = result.structured_content

        if data is None:
            data = json.loads(result.content[0].text)

        print("MCP 도구 실행 결과:")
        print(data)

# 7. 두 방식 비교 실행
if __name__ == "__main__":
    print("=== 방법 A: 직접 Tool Calling ===")
    run_direct_tool_calling()

    print("\n=== 방법 B: MCP 도구 호출 ===")
    asyncio.run(run_mcp_tool_calling())
```

> ✏️ **[오타 수정]** 원문 코드에 `# 6. MCP Client에서 도구 조회 및 실행` 주석이 두 줄 연속으로 들어 있어 하나를 지웠습니다. 동작에는 영향이 없습니다.

> ✏️ **[실행 확인]** MCP 쪽(방법 B)은 `mcp==2.3.0`으로 **그대로 실행**했고, 방법 A는 OpenAI를 실제로 호출하지 않고(API 키·비용) **LLM 응답만 흉내 내는 가짜 클라이언트**(항상 `get_sales_change`를 `{"category": "의류"}`로 호출)로 바꿔 끼워 Python 쪽 흐름만 확인했습니다. 모델이 실제로 어떤 문장으로 답하는지는 확인하지 않았습니다.
>
> ```text
> === 방법 A: 직접 Tool Calling ===
> 직접 Tool Calling 결과: {'status': 'success', 'category': '의류', 'previous_sales': 10000000, 'current_sales': 7000000, 'growth_rate': -30.0}
> LLM 최종 답변: (실제 모델의 답변 — 확인하지 않음)
>
> === 방법 B: MCP 도구 호출 ===
>
> MCP 제공 도구:
> - get_sales_change
> MCP 도구 실행 결과:
> {'status': 'success', 'category': '의류', 'previous_sales': 10000000, 'current_sales': 7000000, 'growth_rate': -30.0}
> ```
>
> 두 방식의 계산 결과가 똑같습니다. 방법 B에서도 반환 타입이 `-> dict`라서 `structured_content`는 `None`이고 `json.loads()` 대체 경로로 읽혔습니다(2절 7번 ⑧ 참고).

**코드 설명**

**① 공통 Python 함수**

`calculate_sales_change()`는 실제 매출 데이터를 이용하여 증감률을 계산합니다.

두 방식 모두 이 함수를 재사용합니다.

**② 직접 Tool Calling**

Tool Schema를 직접 정의하고 OpenAI Responses API에 전달합니다.

LLM이 도구 호출을 요청하면 Python에서 `calculate_sales_change()`를 실행합니다.

이후 `function_call_output`으로 결과를 다시 전달하여 최종 답변을 생성합니다.

**③ MCP Server**

`MCPServer()`를 이용하여 Server를 생성합니다.

**④ MCP 도구 등록**

`@mcp.tool()`을 사용하여 매출 분석 기능을 도구로 제공합니다.

> ✏️ **[보충]** 공통 함수 `calculate_sales_change()`를 그대로 등록하지 않고 `get_sales_change()`로 한 번 감싼 이유는 두 가지입니다. 도구 이름을 방법 A의 Tool Schema 이름(`get_sales_change`)과 맞추기 위해서이고, 공통 함수에는 docstring이 없어서 감싼 함수의 docstring이 MCP 도구 설명이 되도록 하기 위해서입니다.

**⑤ MCP Client**

`Client(mcp)`를 이용하여 MCP Server에 연결합니다.

**⑥ 도구 목록 확인**

`list_tools()`를 사용하여 Server에서 제공되는 도구를 확인합니다.

**⑦ MCP 도구 실행**

`call_tool()`을 사용하여 도구 이름과 매개변수를 전달합니다.

**⑧ 반환 결과 비교**

두 방식 모두 같은 Python 분석 함수를 사용했으므로 동일한 매출 데이터에 대해 같은 계산 결과를 얻을 수 있습니다.

다만 방법 A는 LLM이 도구를 선택하고 결과를 활용하는 흐름까지 포함합니다.

방법 B는 MCP Client가 도구 정보를 조회하고 실행하는 과정만 구현합니다.

즉, 이 실습은 LLM 기반 Agent 두 개의 성능을 비교하는 것이 아니라, **같은 Python 기능을 직접 Tool Calling과 MCP라는 서로 다른 연결 방식으로 사용하는 방법을 비교한 것**입니다.

이번 MCP 예제는 동일한 프로그램 안에서 Server와 Client를 직접 연결했습니다.

실제 여러 AI 애플리케이션에서 MCP Server를 공유하려면 STDIO 또는 Streamable HTTP 등의 연결 방식을 적절하게 구성해야 합니다.

> ✏️ **[보충] 두 도구 명세가 완전히 같지는 않습니다.** 방법 A의 Tool Schema에는 `"enum": ["의류", "전자제품", "생활용품"]`이 있지만, 방법 B의 MCP 도구는 `category: str`이라 허용값 제한이 없습니다. MCP 쪽에서도 같은 제한을 주려면 타입 힌트를 `Literal`로 바꾸면 됩니다.
>
> ```python
> from typing import Literal
>
> @mcp.tool()
> def get_sales_change(
>     category: Literal["의류", "전자제품", "생활용품"]
> ) -> dict:
>     ...
> ```
>
> 실제로 실행해 보면 `input_schema`에 `'enum': ['의류', '전자제품', '생활용품']`이 생기고, `"가구"`를 넘기면 함수가 실행되기 전에 거부되어 `is_error=True`가 됩니다(`mcp==2.3.0`에서 확인). 그래도 실제 함수 안의 `if category not in SALES_DATA` 검사는 남겨 두는 것이 안전합니다(2장 1강 2절 8번 "Schema 검증과 실제 실행 검증의 차이").

### 7. MCP를 사용하면 Tool Schema를 작성하지 않아도 될까요?

앞선 실습에서 직접 Tool Calling은 다음 항목을 수동으로 작성했습니다.

- 도구 이름
- 도구 설명
- 입력 매개변수
- 데이터 타입
- 필수 매개변수
- 허용값

반면 MCP Python SDK에서는 다음과 같이 함수를 등록했습니다.

```python
@mcp.tool()
def get_sales_change(category: str) -> dict:
    """지정한 상품군의 매출 증감률을 계산합니다."""
    ...
```

이 경우 SDK는 함수의 이름과 설명, 타입 힌트 등을 이용하여 도구의 입력 스키마를 생성할 수 있습니다.

따라서 기본적인 MCP 도구를 작성할 때는 JSON Schema를 모두 수동으로 작성하지 않아도 됩니다.

하지만 다음 사항에 주의해야 합니다.

**① 입력 조건은 여전히 중요합니다.**

상품군에 어떤 값이 허용되는지 실제 함수에서도 검증해야 합니다.

**② 도구 설명이 명확해야 합니다.**

LLM이나 Host가 도구의 기능을 올바르게 이해할 수 있도록 설명을 작성해야 합니다.

**③ Host에서 LLM과 연결하는 과정은 별도로 존재할 수 있습니다.**

MCP SDK에서 제공하는 도구 정보를 LLM API에 맞게 변환하거나, MCP를 직접 지원하는 API·프레임워크를 활용하는 과정이 필요할 수 있습니다.

따라서 MCP를 사용하면 도구 명세의 생성과 통신을 표준화할 수 있지만, 도구 설계와 입력 검증이 불필요해지는 것은 아닙니다.

> ✏️ **[보충]** 위 목록 중 SDK가 타입 힌트에서 만들어 주는 항목과 따로 챙겨야 하는 항목을 나누면 다음과 같습니다.
>
> | 항목 | MCP SDK에서 정하는 방법 |
> | --- | --- |
> | 도구 이름 | 함수 이름 (또는 `@mcp.tool(name=...)`) |
> | 도구 설명 | docstring (또는 `@mcp.tool(description=...)`) |
> | 입력 매개변수·데이터 타입 | 매개변수 이름과 타입 힌트 |
> | 필수 매개변수 | 기본값이 없는 매개변수 |
> | 허용값 | `Literal[...]` 타입 힌트 (3절 6번 보충 참고) |
> | 매개변수별 설명 | 자동으로 생기지 않음 → `Annotated[str, Field(description="분석할 상품군")]` 등으로 지정 |
>
> 앞서 본 실제 `input_schema`에도 `category`의 `description`은 없었습니다. 2장의 Tool Schema처럼 매개변수마다 설명을 넣고 싶다면 따로 지정해야 합니다.

### 8. 직접 Tool Calling과 MCP의 장단점

두 방식의 장단점을 정리하면 다음과 같습니다.

| 구분 | 직접 Tool Calling | MCP |
| --- | --- | --- |
| 주요 장점 | 연결 구조가 단순하고 세부 동작을 직접 제어하기 쉬움 | 도구 제공·탐색·호출 방식 표준화 |
| 적합한 상황 | 특정 앱에서 소수의 도구 사용 | 여러 MCP 지원 앱에서 도구 공유 |
| 도구 관리 | 앱에서 직접 관리 | MCP Server 중심 관리 가능 |
| 추가 구성 | Tool Schema 및 실행 연결 | MCP Server·Client 및 연결 설정 |
| 주요 한계 | 앱이 늘면 연결 구현이 중복될 수 있음 | 프로토콜·서버 운영의 복잡도 증가 가능 |

예를 들어 하나의 데이터 분석 챗봇에서 간단한 통계 계산 함수 세 개만 사용한다면 직접 Tool Calling으로도 충분할 수 있습니다.

반면 동일한 데이터 조회 기능을 여러 AI 애플리케이션에서 사용해야 한다면 MCP를 고려할 수 있습니다.

다만 MCP Server를 별도로 운영해야 하거나 인증·권한 관리가 복잡해지는 경우에는 추가적인 비용과 관리 작업이 발생할 수 있습니다.

또한 MCP를 사용한다고 해서 도구 호출의 정확성이나 LLM의 답변 품질이 자동으로 높아지는 것은 아닙니다.

### 9. 업무 특성에 따른 방식 선택

실제 업무에서는 다음 사항을 고려할 수 있습니다.

| 업무 상황 | 우선 고려할 방식 | 이유 |
| --- | --- | --- |
| 하나의 Python 앱에서 매출 계산 함수 사용 | 직접 Tool Calling | 간단한 구조로 구현 가능 |
| 하나의 Agent에서 소수의 외부 API 활용 | 직접 Tool Calling 또는 MCP | 기존 연동 환경에 따라 선택 |
| 여러 AI 앱이 동일한 DB 조회 기능 사용 | MCP 고려 | 표준화된 도구 제공 및 재사용 |
| 기존 MCP Server가 필요한 기능을 제공 | MCP 고려 | 새로운 도구 연결 코드 감소 가능 |
| 이미 구현된 Python API가 있고 MCP 지원이 불필요 | 직접 연동 | 추가 서버 구조 불필요 |
| 조직 전체에서 다양한 도구를 공통 관리 | MCP 고려 | 도구 제공 방식의 표준화 |

중요한 것은 MCP가 최신 기술이라는 이유만으로 모든 도구를 MCP로 구현할 필요는 없다는 점입니다.

기존 Tool Calling으로 해결할 수 있는 작업이라면 해당 방식을 유지해도 됩니다.

반대로 여러 AI 애플리케이션에서 동일한 도구를 관리해야 한다면 MCP를 도입하는 것이 유리할 수 있습니다.

### 10. MCP 도입 시 고려할 사항

MCP를 실무에 도입하려면 기능뿐 아니라 보안과 운영 측면도 함께 고려해야 합니다.

| 고려사항 | 확인할 내용 |
| --- | --- |
| MCP 지원 | 사용하는 AI 애플리케이션이 MCP를 지원하는가? |
| 도구 재사용 | 실제로 여러 애플리케이션에서 공통으로 필요한가? |
| 인증·권한 | 사용자가 접근 가능한 데이터 범위를 제한하는가? |
| Server 신뢰성 | MCP Server의 제공 주체와 기능을 신뢰할 수 있는가? |
| 도구 실행 안전성 | 데이터 수정·삭제·외부 전송의 실행 조건이 명확한가? |
| 데이터 검증 | 도구가 반환한 정보의 정확성을 검증하는가? |
| 운영 비용 | 서버 유지 및 API 사용 비용이 적절한가? |

예를 들어 사내 매출 데이터를 조회하는 MCP Server를 운영한다고 가정하겠습니다.

MCP Server에 연결할 수 있다는 이유만으로 모든 사용자가 전체 매출 데이터에 접근하도록 허용해서는 안 됩니다.

사용자의 권한에 따라 조회 가능한 범위를 제한해야 합니다.

또한 외부에서 제공하는 MCP Server를 사용하는 경우에는 데이터가 어디로 전달되는지와 Server가 수행할 수 있는 작업을 확인해야 합니다.

특히 외부 데이터에 포함된 지시문을 신뢰하여 임의의 도구를 실행하거나, 승인 없이 데이터를 삭제·수정하도록 구성해서는 안 됩니다.

따라서 MCP는 도구 연결을 표준화하는 기술이지만, 실행 권한과 데이터 품질, 결과의 정확성을 관리하는 책임까지 대신하지는 않습니다.

> ✏️ **[보충]** "외부 데이터에 포함된 지시문"은 프롬프트 인젝션(참고자료 10-3)을, "Server가 수행할 수 있는 작업"은 도구 설명에 숨긴 지시로 LLM을 속이는 도구 오염(Tool Poisoning, 참고자료 10-3 끝)을 가리킵니다.

### 11. AI Agent와 MCP의 관계 정리

지금까지 다음 순서로 학습했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는 다음 순서로 학습했습니다" → "지금까지 다음 순서로 학습했습니다" (목록 마지막 두 항목이 이번 강의 내용이므로)

1. AI Agent의 개념과 활용
2. Agent 구조와 업무 흐름 설계
3. Tool Calling의 동작 원리
4. Python 함수와 외부 API 연동
5. MCP의 기본 구조와 도구 제공
6. 직접 Tool Calling과 MCP의 차이

이 내용을 연결하면 다음과 같이 이해할 수 있습니다.

**AI Agent**

사용자의 목표에 따라 어떤 작업과 도구가 필요한지 판단합니다.

**Tool Calling**

LLM이 도구의 실행을 요청하고 결과를 활용하도록 연결합니다.

**MCP**

외부 도구와 데이터를 AI 애플리케이션에 표준화된 방식으로 제공합니다.

세 개념은 서로 다른 역할을 수행하며 함께 활용할 수 있습니다.

예를 들어 데이터 분석 Agent가 MCP Server를 통해 매출 데이터 조회 도구를 사용하고, 반환된 결과를 확인한 뒤 추가 분석 도구를 선택하도록 구성할 수 있습니다.

다만 Agent가 반드시 MCP를 사용해야 하는 것은 아닙니다.

직접 작성한 Python 함수와 Tool Calling만으로도 Agent를 구현할 수 있습니다.

**이번 과정의 핵심은 AI Agent가 필요한 업무를 판단하고, 적절한 도구를 연결하여 실제 데이터 분석 업무를 수행하도록 구현하는 것입니다.**

MCP는 이러한 도구 연결 방법 중 하나로 이해하면 됩니다.

---

### 연습문제 3. 직접 Tool Calling과 MCP의 차이 및 연동 방식 선택

다음 문제를 통해 직접 Tool Calling과 MCP의 차이 및 업무 특성에 따른 연동 방식 선택 기준을 확인해 보겠습니다.

#### 문제 1. Tool Calling과 MCP의 차이

다음 두 시스템이 있습니다.

**시스템 A**

Python으로 매출 분석 함수를 작성하고 Tool Schema를 직접 정의했습니다. LLM이 도구를 호출하면 애플리케이션이 해당 함수를 실행하고 결과를 다시 LLM에 전달합니다.

**시스템 B**

매출 분석 함수를 MCP Server에 등록했습니다. AI 애플리케이션은 MCP Client를 통해 도구 목록을 확인하고 실행합니다.

1. 시스템 A와 시스템 B의 주요 차이는 무엇인가요?
2. MCP Server를 사용하면 매출 증감률을 계산하는 Python 함수의 계산식이 달라져야 하나요?
3. MCP가 Tool Calling을 완전히 대체한다고 볼 수 있나요?
4. MCP Server에 도구를 등록했다는 사실만으로 LLM이 자동으로 해당 도구를 사용하나요?

#### 문제 2. 적절한 연동 방식 선택

다음과 같은 세 가지 상황이 있습니다.

**상황 A**

하나의 데이터 분석 챗봇에서 매출 증감률 계산 함수 두 개를 사용하려고 합니다.

**상황 B**

데이터 분석 챗봇, 개발용 AI 도구, 사내 업무용 AI Assistant가 동일한 매출 데이터 조회 기능을 사용해야 합니다.

**상황 C**

사용하려는 외부 시스템에서 이미 MCP Server를 제공하고 있으며, AI 애플리케이션도 MCP 연결을 지원합니다.

1. 상황 A에서 직접 Tool Calling을 우선 고려할 수 있는 이유는 무엇인가요?
2. 상황 B에서 MCP를 고려할 수 있는 이유는 무엇인가요?
3. 상황 C에서 MCP를 활용하면 어떤 장점이 있을 수 있나요?
4. MCP를 사용하더라도 추가로 확인해야 하는 사항은 무엇인가요?

#### 문제 3. MCP 활용 시 고려사항

기업에서 매출 데이터베이스에 접근하는 MCP Server를 운영하고 있습니다.

다음과 같은 상황이 발생했습니다.

**상황 A**

사용자에게 접근 권한이 없는 매출 데이터 조회를 요청했습니다.

**상황 B**

MCP Server가 정상적으로 실행되었지만 반환된 데이터에 결측치가 있습니다.

**상황 C**

MCP 도구가 정확한 매출 증감률 -30%를 반환했지만 LLM은 30% 증가했다고 답변했습니다.

1. 상황 A에서는 어떤 문제가 발생할 수 있나요?
2. 상황 B에서 MCP 도구가 정상적으로 실행되었다는 사실만으로 결과를 신뢰할 수 있나요?
3. 상황 C에서는 어떤 단계의 오류를 확인해야 하나요?
4. MCP 도입 시 기능의 재사용 외에 어떤 항목을 고려해야 하나요?

<details>
<summary><b>예시 답안 (클릭해서 펼치기)</b></summary>

> ✏️ **[보충]** 받은 교안에는 예시 답안의 내용이 들어 있지 않아, 본문 내용을 바탕으로 새로 작성했습니다.

**1. Tool Calling과 MCP의 차이**

1. 함수를 **제공하고 연결하는 방식**이 다릅니다. 시스템 A는 애플리케이션이 Tool Schema 정의와 함수 실행을 직접 관리하고, 그 애플리케이션 안에서만 도구를 쓸 수 있습니다. 시스템 B는 MCP Server가 도구 정보와 실행을 맡고, MCP를 지원하는 여러 애플리케이션이 공통 방식(`tools/list`, `tools/call`)으로 연결할 수 있습니다.
2. 아닙니다. 계산식(`(이번 주 - 지난주) / 지난주 × 100`)과 Python 함수는 그대로 재사용할 수 있습니다. 3절 6번 실습에서도 두 방식이 같은 `calculate_sales_change()`를 사용해 같은 결과(-30.0)를 냈습니다.
3. 아닙니다. Tool Calling은 LLM이 도구 사용을 요청하는 방식이고, MCP는 도구를 제공·연결하는 프로토콜입니다. MCP 도구를 LLM이 쓰게 하려면 결국 Tool Calling이 필요하므로 둘은 함께 쓰는 관계입니다.
4. 아닙니다. Host가 MCP 도구 목록을 LLM에 제공하고, LLM의 도구 호출 요청을 받아 MCP Client로 실행하고, 결과를 다시 LLM에 전달하는 연결을 별도로 구현해야 합니다.

**2. 적절한 연동 방식 선택**

1. 애플리케이션 하나에서 함수 두 개만 쓰므로 재사용할 곳이 없고, Tool Schema를 직접 써도 부담이 적습니다. MCP Server를 따로 두면 오히려 구조와 운영이 복잡해집니다.
2. 세 애플리케이션이 같은 조회 기능을 쓰므로 MCP Server 하나로 제공하면 중복 구현을 줄이고, 조회 로직이 바뀌어도 Server를 중심으로 수정할 수 있습니다.
3. 이미 만들어진 Server를 연결 설정만으로 쓸 수 있어서 도구 연결 코드를 새로 작성할 필요가 줄어듭니다.
4. Server의 제공 주체와 신뢰성, 요청하는 접근 권한, 실제 수행 가능한 작업(특히 수정·삭제·외부 전송), 인증 방식, 데이터가 어디로 전달되는지, 반환 데이터의 정확성, 운영·이용 비용을 확인해야 합니다.

**3. MCP 활용 시 고려사항**

1. 권한 검사가 없다면 허용되지 않은 데이터가 그대로 조회되어 정보가 유출될 수 있습니다. MCP Server(또는 연결된 시스템)에서 사용자 권한을 확인하고 범위 밖 요청은 거부해야 합니다.
2. 아닙니다. `is_error=False`는 도구가 오류 없이 **실행됐다**는 뜻일 뿐, 데이터가 완전하고 정확하다는 뜻이 아닙니다. 결측치를 확인해 결과에 표시하거나, 분석을 중단하거나, 사용자에게 알리는 처리가 필요합니다.
3. 도구 실행은 정상이므로 **LLM이 결과를 해석·답변하는 단계**를 확인해야 합니다. 결과가 LLM에 그대로 전달되었는지(`function_call_output` 내용), 부호를 잘못 읽었는지를 실행 기록으로 확인하고, 최종 답변의 수치를 도구 결과와 대조하는 검증을 둡니다.
4. 인증·권한 관리, Server 신뢰성, 상태를 바꾸는 도구의 실행 조건과 승인, 입력값 검증, 데이터 품질 확인, 최종 답변 검증, 서버 운영 비용, 사용하는 애플리케이션의 MCP 지원 여부를 함께 고려해야 합니다.

</details>

---

## 중요 개념 정리

| 개념 | 설명 |
| --- | --- |
| MCP | AI 애플리케이션과 외부 데이터·도구의 연결을 표준화하는 프로토콜 |
| MCP Host | 사용자·LLM과 상호작용하고 MCP Client를 관리하는 AI 애플리케이션 |
| MCP Client | MCP Server에 연결하여 요청과 응답을 주고받는 구성 요소 |
| MCP Server | Tools·Resources·Prompts 등의 기능을 제공하는 프로그램 |
| Tools | 외부 기능의 실행을 위해 제공되는 도구 |
| Resources | AI 애플리케이션이 읽거나 참고할 수 있는 데이터 |
| Prompts | 재사용할 수 있도록 정의된 프롬프트 템플릿 |
| Tool Calling | LLM이 도구 실행을 요청하고 결과를 활용하도록 연결하는 방식 |
| Tool Schema | 도구의 이름·설명·입력 매개변수 등을 정의하는 명세 |
| 도구 탐색(Tool Discovery) | Server가 제공하는 도구 목록과 입력 구조를 확인하는 과정 |
| 도구 호출(Tool Invocation) | 특정 도구의 실행을 요청하는 과정 |
| 도구 재사용 | 동일한 도구를 여러 프로그램이나 업무에서 활용하는 것 |
| STDIO | 표준 입력·출력을 이용하는 MCP 통신 방식 |
| Streamable HTTP | HTTP를 이용하여 MCP 메시지를 주고받는 통신 방식 |
| 도구 실행 검증 | 도구 호출·입력·실행 결과의 적절성을 확인하는 과정 |

## 이번 강의 핵심 정리

1. MCP는 AI 애플리케이션과 외부 데이터·도구 사이의 연결을 표준화하는 프로토콜입니다.
2. MCP Host는 사용자 및 LLM과 상호작용하고 MCP Client 등의 연결을 관리합니다.
3. MCP Client는 MCP Server가 제공하는 기능을 확인하고 요청과 결과를 주고받습니다.
4. MCP Server는 Python 함수와 외부 시스템 등을 이용하여 Tools·Resources·Prompts를 제공할 수 있습니다.
5. MCP에서는 도구 목록 확인과 실제 도구 실행을 구분하여 수행할 수 있습니다.
6. 직접 Tool Calling은 애플리케이션에서 Tool Schema와 Python 함수의 실행을 연결하는 방식입니다.
7. MCP는 외부 도구를 표준화된 방식으로 제공하여 여러 MCP 지원 애플리케이션에서 활용할 수 있도록 돕습니다.
8. Tool Calling과 MCP는 서로 대체하는 기술이 아니며, LLM의 도구 선택과 MCP 기반 도구 연결을 함께 활용할 수 있습니다.
9. MCP를 사용하더라도 인증·권한 관리, 입력값 검증, 데이터 품질 확인, 최종 답변 검증은 별도로 필요합니다.
10. MCP의 도입 여부는 **필요한 외부 기능 → 기존 연동 방식 → 도구 재사용 요구 → MCP 지원 여부 → 구현·운영 비용**을 고려하여 결정해야 합니다.

---

## 질문 · 더 알아볼 것



---

## ✏️ 수정 내역

원문 내용에서 개념상 오류나 실행되지 않는 코드는 발견되지 않았습니다. 고친 것은 "앞선 강의"·"다음 섹션" 같은 **지칭 표현**, 1절의 **번호 누락**(8 → 10), 3절 코드의 **중복 주석**입니다. 가장 중요한 보충은 반환 타입 `-> dict`에서는 `structured_content`가 `None`이 된다는 점(2절 7번 ⑧)입니다. 연습문제 예시 답안은 원문에 내용이 없어 새로 작성했습니다.

전체 코드 3개(1절 6번, 2절 7번, 3절 6번)는 `mcp` 2.3.0·`openai` 3.69.1(Python 3.14) 환경에서 실행했습니다. MCP 쪽은 그대로 실행했고, 3절 6번 방법 A는 실제 API를 호출하지 않고(API 키·비용) **LLM 응답만 흉내 내는 가짜 클라이언트**로 Python 쪽 흐름만 확인했습니다.

| # | 위치 | 종류 | 원문 | 수정 / 추가 내용 |
| --- | --- | --- | --- | --- |
| 1 | 전체 | 형식 | Notion 빈 박스(PDF·목차·사용 프로그램·실습 파일) | 빈 박스 삭제, 학습 목표는 섹션으로 유지 |
| 2 | 연습문제 1~3 | 형식 | Notion 토글 "예시 답안" | `<details>` 접기 블록으로 변환 (GitHub에서 클릭해 펼침) |
| 3 | 연습문제 1~3 | 작성 | 예시 답안 토글 제목만 있고 내용 없음 | 본문 내용을 바탕으로 예시 답안 새로 작성 |
| 4 | 전체 | 형식 | 언어 표시 없는 코드 블록, 표 형태가 풀린 목록 | `python` / `bash` / `text` 표시 추가, 표로 복원 |
| 5 | 이번에 배울 것 | 보충 | (없음) | 참고자료와의 관계, STDIO 연결 vs 한 파일 안 연결 |
| 6 | 1절 도입 | 표현 수정 | "앞선 강의에서는" | "앞선 2장에서는" |
| 7 | 1절 1번 | 표현 수정 | "앞선 강의에서는" | "앞선 2장에서는" |
| 8 | 1절 3번 | 표현 수정 | "다음 섹션에서" | "2절에서" |
| 9 | 1절 4번 | 보충 | (없음) | Tools·Resources·Prompts의 사용 결정 주체 |
| 10 | 1절 5번 | 표현 수정 | "앞선 Tool Calling 강의에서는", "앞선 강의에서는" | "2장의 Tool Calling 강의에서는", "2장에서는" |
| 11 | 1절 5번 | 실행 확인 | (없음) | SDK가 실제로 생성한 `input_schema` |
| 12 | 1절 5번 | 보충 | (없음) | 1.x/2.x 이름 차이는 참고자료 7-2, 설치 버전 2.3.0 |
| 13 | 1절 6번 | 보충 | (없음) | `mcp`는 이미 설치됨, `[cli]` 옵션의 뜻 |
| 14 | 1절 6번 | 실행 확인 | (없음) | 실제 출력, `content.text`는 JSON 문자열 |
| 15 | 1절 6번 ④ | 보충 | (없음) | 메모리 내 연결과 참고자료 STDIO 연결의 차이, `mcp.run()` |
| 16 | 1절 6번 ⑦ | 실행 확인 | (없음) | 없는 상품군(`is_error=False`) vs 매개변수 누락(`is_error=True`) |
| 17 | 1절 8번 | 보충 | (없음) | 참고자료 9절 `host.py`가 이 그림의 구현 |
| 18 | 1절 9번 | 번호 수정 | "10. MCP 활용 시 고려할 사항" (9번 누락) | "9."로 수정 |
| 19 | 1절 9번 | 표현 수정 | "다음 섹션에서는" | "2절에서는" |
| 20 | 2절 2번 | 보충 | (없음) | 기능 확인은 `initialize` 단계 |
| 21 | 2절 4번 | 보충 | (없음) | STDIO는 Host마다 프로세스, 공유는 주로 Streamable HTTP |
| 22 | 2절 5번 | 보충 | (없음) | Python SDK 메서드 ↔ MCP 메서드 대응표 |
| 23 | 2절 6번 | 보충 | (없음) | 이번 실습은 메모리 내 연결, 코드는 동일 |
| 24 | 2절 7번 | 표현 수정 | "앞선 섹션에서는" | "앞선 1절에서는" |
| 25 | 2절 7번 | 실행 확인 | (없음) | 실제 출력과 계산 근거 |
| 26 | 2절 7번 ⑤ | 보충 | (없음) | 매개변수 없는 도구도 `{}` 전달 |
| 27 | 2절 7번 ⑧ | 실행 확인 · 주의 | (없음) | `-> dict`면 `structured_content`가 `None`, 반환 타입별 비교표, `dict[str, Any]` 대안 |
| 28 | 2절 8번 | 보충 | (없음) | 모델 이름 주의 |
| 29 | 2절 8번 | 보충 | (없음) | 여러 Server 도구를 합칠 때 "도구 이름 → Client" 표 |
| 30 | 2절 9번 | 보충 | (없음) | 이름 중복 시 Server 이름 접두어로 구분 |
| 31 | 3절 도입 | 표현 수정 | "앞선 강의에서는 … MCP Server를 구현하고 …" | "앞선 2장에서는 …", "1~2절에서는 …" |
| 32 | 3절 3번 | 보충 | (없음) | MCP 도구 명세 → Tool Schema 변환 대응 |
| 33 | 3절 6번 | 보충 | (없음) | 패키지 이미 설치됨, `.env`는 `.gitignore`에 등록 |
| 34 | 3절 6번 | 오타 | `# 6. MCP Client에서 도구 조회 및 실행` 주석 두 줄 중복 | 한 줄 삭제 |
| 35 | 3절 6번 | 실행 확인 | (없음) | MCP 쪽 실제 실행·방법 A 가짜 클라이언트 실행 결과 |
| 36 | 3절 6번 ④ | 보충 | (없음) | 공통 함수를 `get_sales_change()`로 감싼 이유 |
| 37 | 3절 6번 끝 | 보충 | (없음) | 방법 A의 `enum`이 방법 B에는 없음, `Literal`로 해결 (실행 확인) |
| 38 | 3절 7번 | 보충 | (없음) | Schema 항목별 SDK 지정 방법, 매개변수 설명은 `Annotated`·`Field` |
| 39 | 3절 10번 | 보충 | (없음) | 프롬프트 인젝션·도구 오염과 연결 |
| 40 | 3절 11번 | 표현 수정 | "앞선 강의에서는 다음 순서로 학습했습니다" | "지금까지 다음 순서로 학습했습니다" |
