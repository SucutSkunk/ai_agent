# LLM 오케스트레이션과 단일 Agent

> 구분: 복습자료
>
> ✏️ 표시는 원문을 수정하거나 보충한 부분입니다. 전체 수정 내역은 문서 끝에 있습니다.

앞선 2~4장에서는 단일 LLM 호출, RAG, Tool Calling, MCP, Agentic Workflow를 각각 살펴봤습니다.

또한 하나의 Agent가 여러 Python 분석 도구를 활용하여 데이터 조회·검증·분석·결과 요약을 수행하는 단일 Agent를 학습했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는 … 각각 구현했습니다" → "앞선 2~4장에서는 … 각각 살펴봤습니다". RAG는 앞선 자료에서 개념만 다뤘고, 코드로 구현하는 것은 이번이 처음입니다. 각 워크플로우의 개념은 [참고자료: LLM 오케스트레이션](01_ref_llm_orchestration.md)에 있습니다.

이번에는 지금까지 학습한 내용을 하나의 프로그램으로 연결하겠습니다.

전체 구성은 다음과 같습니다.

```text
사용자 요청
    ↓
라우터
    │
    │ 필요한 워크플로우 판단
    ▼
워크플로우 선택
(하나 또는 여러 개)
    │
    ├── 단일 LLM 호출
    ├── RAG
    ├── Tool Calling
    ├── MCP
    └── Agentic Workflow
             ↓
          단일 Agent
             ↓
          필요한 분석 도구 선택
             ↓
          후속 작업 판단
    ↓
실행 결과 수집 및 검증
    ↓
최종 답변
```

이번 복습에서는 먼저 MCP Server를 구성한 뒤, 이를 포함한 전체 LLM 오케스트레이션 프로그램을 작성하겠습니다.

이후 각 워크플로우의 실행 과정과 주요 함수를 살펴보겠습니다.

---

## 1. MCP Server 구성하기

### 1-1. MCP Server의 역할

이번 실습에서는 이커머스 기업의 주문 관리 시스템을 가정하겠습니다.

사용자가 다음과 같이 요청할 수 있습니다.

"주문번호 A100의 배송 상태를 알려주세요."

이 요청을 처리하려면 실제 주문 정보를 조회해야 합니다.

이번에는 주문 데이터를 제공하는 MCP Server를 직접 구성하겠습니다.

```text
LLM 오케스트레이션 프로그램
          ↓
      MCP Client
          ↓
      MCP Server
          ↓
   주문 정보 조회 함수
          ↓
      주문 데이터
          ↓
      결과 반환
```

MCP Server는 외부 기능을 제공하고, MCP Client는 Server가 제공하는 기능을 조회하거나 실행하도록 요청합니다.

### 1-2. 샘플 주문 데이터

이번 실습에서는 두 개의 주문 데이터를 사용합니다.

| 주문번호 | 배송 상태 | 결제 금액 |
| --- | --- | --- |
| A100 | 배송 완료 | 45,000원 |
| A200 | 배송 중 | 31,000원 |

실제 데이터베이스를 연결하는 대신 Python 딕셔너리로 데이터를 준비하겠습니다.

### 1-3. MCP Server 전체 코드

다음 코드를 **`mcp_server.py`** 파일로 저장합니다.

```python
from mcp.server import MCPServer

# 1. MCP Server 생성
mcp = MCPServer("retail-orders")

# 2. 가상 주문 데이터
ORDERS = {
    "A100": {
        "delivery_status": "배송 완료",
        "paid_amount": 45000
    },
    "A200": {
        "delivery_status": "배송 중",
        "paid_amount": 31000
    }
}

# 3. MCP 도구 등록
@mcp.tool()
def lookup_order(order_id: str) -> dict:
    """주문번호를 이용하여 배송 상태와 결제 금액을 조회합니다."""

    order = ORDERS.get(order_id)

    if order is None:
        return {
            "status": "error",
            "message": "주문 정보가 없습니다."
        }

    return {
        "status": "success",
        "order_id": order_id,
        **order
    }

# 4. MCP Server 실행
if __name__ == "__main__":
    mcp.run()
```

> ✏️ **[실행 확인]** 이 Server에 MCP Client로 연결해 `lookup_order`를 호출한 결과입니다(`mcp` 2.3.0, Python 3.14).
>
> | 입력 | `is_error` | `structured_content` | 반환 텍스트 |
> | --- | --- | --- | --- |
> | `A100` | `False` | `None` | `{"status": "success", "order_id": "A100", "delivery_status": "배송 완료", "paid_amount": 45000}` |
> | `Z9` (없는 주문) | `False` | `None` | `{"status": "error", "message": "주문 정보가 없습니다."}` |
>
> 없는 주문이어도 `is_error`는 `False`입니다. 도구는 정상 실행되었고 오류는 반환값 안에 들어 있기 때문입니다. 그래서 3-2 코드의 `execute_tool()`은 `is_error`와 `status`를 모두 확인합니다. ([3장 복습자료](../03_mcp/04_review_mcp_tools.md) 9-1)

### 1-4. MCP Server 코드 이해하기

**① MCP Server 생성**

```python
mcp = MCPServer("retail-orders")
```

`MCPServer()`를 이용하여 외부 기능을 제공할 Server 객체를 생성합니다.

**② 도구 등록**

```python
@mcp.tool()
def lookup_order(order_id: str) -> dict:
```

`@mcp.tool()`은 Python 함수를 MCP 도구로 등록합니다.

`lookup_order()`는 주문번호를 입력받아 주문 정보를 반환하는 함수입니다.

**③ 주문 데이터 조회**

```python
order = ORDERS.get(order_id)
```

주문번호를 이용하여 딕셔너리에서 데이터를 조회합니다.

주문이 존재하지 않으면 오류 정보를 반환합니다.

**④ MCP Server 실행**

```python
if __name__ == "__main__":
    mcp.run()
```

이 코드는 MCP Server를 실행합니다.

기본 STDIO 방식에서는 MCP Client의 요청을 기다립니다.

따라서 **MCP Server를 실행했다고 주문 데이터가 바로 출력되는 것은 아닙니다.**

실제 주문 정보를 확인하려면 MCP Client에서 `lookup_order` 도구를 호출해야 합니다.

### 1-5. MCP Server와 Client의 연결

이번 실습에서는 MCP Server와 LLM 오케스트레이션 프로그램을 별도의 Python 파일로 작성합니다.

```text
프로젝트 폴더/
    ├── .env
    ├── mcp_server.py
    └── llm_orchestration.py
```

메인 프로그램인 `llm_orchestration.py`가 MCP Client를 이용하여 `mcp_server.py`를 실행하고 연결합니다.

따라서 별도의 터미널에서 MCP Server를 먼저 실행해 둘 필요는 없습니다.

> ✏️ **[보충]** 프로젝트 루트에는 3장에서 만든 `server.py`·`client.py`·`host.py`와 `order_server.py`가 이미 있습니다. 이번 파일은 `mcp_server.py`·`llm_orchestration.py`라서 이름이 겹치지 않습니다. 두 파일은 **같은 폴더**에 두어야 합니다. `main()`이 자기 파일 옆에서 `mcp_server.py`를 찾습니다.

---

## 2. LLM 오케스트레이션 프로그램 구성

### 2-1. 전체 구조

이번에는 다음 다섯 가지 워크플로우를 구현하겠습니다.

| 워크플로우 | 역할 | 실습 내용 |
| --- | --- | --- |
| 단일 LLM 호출 | 자연어 분류·요약 | 고객 문의 요약 |
| RAG | 관련 문서 검색 및 답변 생성 | 반품 규정 안내 |
| Tool Calling | Python 도구 실행 | 구매 금액 계산 |
| MCP | 외부 기능 조회 | 주문 정보 조회 |
| Agentic Workflow | 동적인 후속 작업 선택 | 다단계 매출 분석 |

이번 프로그램에서는 라우터가 사용자 요청에 따라 하나 또는 여러 워크플로우를 선택합니다.

Agentic Workflow가 선택되었다면 내부에서 하나의 Agent가 여러 분석 도구를 사용하도록 구성합니다.

### 2-2. 전체 실행 흐름

```text
사용자 질문
    ↓
main()
    ↓
run_orchestration()
    ↓
route_workflows()
    │
    │ LLM이 필요한 워크플로우 선택
    ▼
    ├── single_llm
    │       ↓
    │   single_llm_workflow()
    │
    ├── rag
    │       ↓
    │   rag_workflow()
    │       ↓
    │   PolicyRetriever.search()
    │
    ├── tool_calling
    │       ↓
    │   run_tool_loop()
    │       ↓
    │   calculate_total_price()
    │
    ├── mcp
    │       ↓
    │   run_tool_loop()
    │       ↓
    │   MCP Client → MCP Server
    │       ↓
    │   lookup_order()
    │
    └── agentic_workflow
            ↓
        단일 Agent
            ↓
        run_tool_loop()
            ├── calculate_sales_growth()
            └── analyze_category_sales()
            ↓
        결과 확인 및 후속 판단
    ↓
결과 수집 및 통합
    ↓
최종 답변
```

전체 코드에서 각 함수의 역할은 다음과 같습니다.

| 함수 | 역할 |
| --- | --- |
| `main()` | 프로그램 시작 및 실행 환경 구성 |
| `route_workflows()` | 사용자 요청에 필요한 워크플로우 선택 |
| `run_orchestration()` | 선택된 워크플로우 실행 및 결과 통합 |
| `single_llm_workflow()` | LLM을 이용한 고객 문의 요약 |
| `rag_workflow()` | 관련 규정 검색 및 답변 생성 |
| `calculate_total_price()` | 구매 금액 계산 |
| `execute_tool()` | Python 또는 MCP 도구 실행 |
| `run_tool_loop()` | 도구 선택·실행·후속 판단 반복 |
| `calculate_sales_growth()` | 전체 매출 분석 |
| `analyze_category_sales()` | 상품군별 매출 변화 분석 |

---

## 3. LLM 오케스트레이션 전체 코드

### 3-1. 실행 환경 준비

다음 라이브러리를 설치합니다.

```bash
uv add openai python-dotenv sentence-transformers "mcp[cli]>=2,<3"
```

> ✏️ **[보충]** 이 프로젝트에는 `openai`·`python-dotenv`·`mcp`가 이미 있고 `sentence-transformers`만 없습니다. 따라서 `uv add sentence-transformers`만 실행해도 됩니다. 함께 설치되는 `torch`의 용량이 크고, 처음 실행할 때 임베딩 모델도 내려받으므로 시간이 걸릴 수 있습니다.

프로젝트 폴더에 `.env` 파일을 생성합니다.

```text
OPENAI_API_KEY=발급받은_API_KEY
```

> ✏️ **[보충]** `.env`는 이 프로젝트의 `.gitignore`에 이미 등록되어 있습니다. API 키를 코드나 노트에 직접 적지 않도록 주의하세요.

이번 실습에서는 `gpt-5.6-luna` 모델을 사용합니다.

RAG 임베딩에는 Hugging Face의 `intfloat/multilingual-e5-small` 모델을 사용합니다.

### 3-2. 전체 실행 코드

다음 코드를 **`llm_orchestration.py`** 파일로 저장합니다.

```python
import argparse
import asyncio
import json
import os
import sys

from pathlib import Path

from dotenv import load_dotenv
from mcp import Client, StdioServerParameters
from openai import AsyncOpenAI
from sentence_transformers import SentenceTransformer

# ============================================================
# 1. LLM 설정
# ============================================================

load_dotenv()

MODEL = "gpt-5.6-luna"

# ============================================================
# 2. 실습 데이터
# ============================================================

# RAG에서 사용할 업무 규정
POLICIES = [
    {
        "id": "P1",
        "text": (
            "미사용 상품은 수령일로부터 7일 이내에 "
            "반품을 신청할 수 있습니다."
        )
    },
    {
        "id": "P2",
        "text": (
            "상품이 발송되기 전에는 "
            "주문 취소를 신청할 수 있습니다."
        )
    }
]

# Agentic Workflow에서 사용할 매출 데이터
SALES = {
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

# 테스트할 사용자 질문
CASES = {
    "summary": (
        "다음 문의를 한 문장으로 요약해 주세요: "
        "지난주 산 운동화를 반품하고 싶어요."
    ),
    "rag": (
        "회사 규정상 미사용 상품의 "
        "반품 신청 기한은 며칠인가요?"
    ),
    "price": (
        "25,000원짜리 상품 2개에 5,000원 할인을 적용한 "
        "구매 금액을 계산해 주세요."
    ),
    "order": (
        "주문번호 A100의 배송 상태를 "
        "주문 관리 시스템에서 조회해 주세요."
    ),
    "agent": (
        "지난주 대비 이번 주 전체 매출을 확인하고 "
        "감소했다면 가장 크게 감소한 상품군도 알려주세요."
    ),
    "multi": (
        "다음 고객 문의를 요약하고 "
        "회사의 반품 규정도 안내해 주세요: "
        "지난주 산 운동화를 반품하고 싶어요."
    )
}

# 라우터가 선택할 수 있는 워크플로우
ROUTES = {
    "single_llm",
    "rag",
    "tool_calling",
    "mcp",
    "agentic_workflow"
}

# ============================================================
# 3. 공통 LLM 함수
# ============================================================

def parse_json(text: str) -> dict:
    """LLM의 JSON 응답을 Python 딕셔너리로 변환합니다."""

    raw = text.strip()

    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    result = json.loads(raw)

    if not isinstance(result, dict):
        raise ValueError("JSON 객체가 필요합니다.")

    return result

async def llm_text(
    llm: AsyncOpenAI,
    instructions: str,
    content: str
) -> str:
    """LLM을 호출하고 텍스트 결과를 반환합니다."""

    response = await llm.responses.create(
        model=MODEL,
        instructions=instructions,
        input=content
    )

    if response.status != "completed" or not response.output_text:
        raise RuntimeError(
            "LLM의 텍스트 응답을 확인할 수 없습니다."
        )

    return response.output_text

# ============================================================
# 4. 라우터
# ============================================================

async def route_workflows(
    llm: AsyncOpenAI,
    question: str
) -> list[str]:
    """사용자 요청에 필요한 워크플로우를 선택합니다."""

    instructions = """
    사용자의 요청에 필요한 워크플로우를 고르세요.

    - single_llm: 고객 문의 분류·요약
    - rag: 회사 규정·문서 질의응답
    - tool_calling: 가격·금액 계산
    - mcp: 주문 관리 시스템의 주문·배송 조회
    - agentic_workflow: 중간 매출 분석 결과를 확인한 후
      추가 분석을 결정하는 작업

    독립적인 작업이 여러 개면 필요한 워크플로우를
    모두 선택하세요.

    전체 매출을 확인하고 그 결과에 따라 상품군별 추가 분석을
    결정하는 요청에는 agentic_workflow를 선택하세요.

    agentic_workflow가 내부에서 사용할 기능을
    별도로 중복 선택하지 마세요.

    설명 없이 JSON 객체만 반환하세요.

    예:
    {"workflows": ["single_llm", "rag"]}
    """

    response = await llm_text(
        llm,
        instructions,
        question
    )

    data = parse_json(response)

    selected = data.get("workflows")

    if not isinstance(selected, list) or not selected:
        raise ValueError(
            "라우팅 결과에 워크플로우 목록이 없습니다."
        )

    if any(
        not isinstance(name, str) or name not in ROUTES
        for name in selected
    ):
        raise ValueError(
            f"허용되지 않은 라우팅 결과: {selected}"
        )

    # 중복된 워크플로우 제거
    return list(dict.fromkeys(selected))

# ============================================================
# 5. 단일 LLM 호출 워크플로우
# ============================================================

async def single_llm_workflow(
    llm: AsyncOpenAI,
    question: str
) -> dict:
    """고객 문의 내용을 요약합니다."""

    answer = await llm_text(
        llm,
        (
            "고객 문의만 한 문장으로 요약하세요. "
            "주문 조회나 규정 안내는 하지 마세요."
        ),
        question
    )

    return {
        "answer": answer
    }

# ============================================================
# 6. RAG 워크플로우
# ============================================================

class PolicyRetriever:
    """Hugging Face 임베딩을 이용한 간단한 문서 검색기."""

    def __init__(self):

        # 임베딩 모델 준비
        self.model = SentenceTransformer(
            "intfloat/multilingual-e5-small"
        )

        # 업무 규정 임베딩
        self.vectors = self.model.encode(
            [
                "passage: " + item["text"]
                for item in POLICIES
            ],
            normalize_embeddings=True
        )

    def search(self, question: str) -> dict:
        """질문과 가장 유사한 규정을 검색합니다."""

        # 질문 임베딩
        vector = self.model.encode(
            "query: " + question,
            normalize_embeddings=True
        )

        # 코사인 유사도 계산
        scores = self.vectors @ vector

        best_index = int(scores.argmax())

        return {
            **POLICIES[best_index],
            "similarity": round(
                float(scores[best_index]), 4
            )
        }

async def rag_workflow(
    llm: AsyncOpenAI,
    retriever: PolicyRetriever,
    question: str
) -> dict:
    """관련 업무 규정을 검색하고 답변을 생성합니다."""

    # 1. 관련 규정 검색
    document = retriever.search(question)

    # 2. 검색된 규정을 이용한 답변 생성
    answer = await llm_text(
        llm,
        (
            "제공된 업무 규정에 근거하여 답변하세요. "
            "규정에 없는 내용은 추측하지 마세요."
        ),
        (
            f"[업무 규정]\n{document['text']}\n\n"
            f"[사용자 요청]\n{question}"
        )
    )

    return {
        "answer": answer,
        "document_id": document["id"],
        "similarity": document["similarity"]
    }

# ============================================================
# 7. 실제 Python 도구
# ============================================================

# 구매 금액 계산
def calculate_total_price(
    price: int,
    quantity: int,
    discount: int
) -> dict:

    if any(
        type(value) is not int
        for value in (price, quantity, discount)
    ):
        raise ValueError(
            "금액과 수량은 정수여야 합니다."
        )

    total = price * quantity

    if price < 0 or quantity <= 0:
        raise ValueError(
            "상품 가격과 수량이 올바르지 않습니다."
        )

    if not (0 <= discount <= total):
        raise ValueError(
            "할인 금액이 올바르지 않습니다."
        )

    return {
        "total_price": total - discount
    }

# 매출 데이터 검증
def validate_sales_data() -> None:

    if not SALES:
        raise ValueError(
            "매출 데이터가 없습니다."
        )

    for category, values in SALES.items():
        previous = values.get("previous")
        current = values.get("current")

        if (
            type(previous) is not int
            or type(current) is not int
            or previous <= 0
            or current < 0
        ):
            raise ValueError(
                f"{category}: 매출 데이터가 올바르지 않습니다."
            )

# 전체 매출 분석
def calculate_sales_growth() -> dict:

    validate_sales_data()

    previous = sum(
        values["previous"]
        for values in SALES.values()
    )

    current = sum(
        values["current"]
        for values in SALES.values()
    )

    change = current - previous

    return {
        "previous_sales": previous,
        "current_sales": current,
        "change": change,
        "growth_rate": round(
            change / previous * 100,
            2
        )
    }

# 상품군별 매출 분석
def analyze_category_sales() -> dict:

    validate_sales_data()

    changes = {
        category: values["current"] - values["previous"]
        for category, values in SALES.items()
    }

    largest_category = min(
        changes,
        key=changes.get
    )

    largest_change = changes[largest_category]

    return {
        "changes": changes,
        "largest_decrease_category": (
            largest_category
            if largest_change < 0
            else None
        ),
        "largest_decrease_amount": (
            largest_change
            if largest_change < 0
            else 0
        )
    }

# ============================================================
# 8. Tool Schema
# ============================================================

def make_tool(
    name: str,
    description: str,
    properties: dict | None = None
) -> dict:
    """LLM에 제공할 Tool Schema를 생성합니다."""

    properties = properties or {}

    return {
        "type": "function",
        "name": name,
        "description": description,
        "parameters": {
            "type": "object",
            "properties": properties,
            "required": list(properties),
            "additionalProperties": False
        },
        "strict": True
    }

# Tool Calling에서 사용할 도구
PRICE_TOOLS = [
    make_tool(
        "calculate_total_price",
        "상품의 최종 구매 금액을 계산합니다.",
        {
            "price": {"type": "integer"},
            "quantity": {"type": "integer"},
            "discount": {"type": "integer"}
        }
    )
]

# MCP에서 사용할 도구
ORDER_TOOLS = [
    make_tool(
        "lookup_order",
        "주문번호로 주문·배송 상태를 조회합니다.",
        {
            "order_id": {"type": "string"}
        }
    )
]

# 단일 Agent에서 사용할 분석 도구
AGENT_TOOLS = [
    make_tool(
        "calculate_sales_growth",
        "전체 매출 합계와 증감률을 계산합니다."
    ),
    make_tool(
        "analyze_category_sales",
        "상품군별 매출 변화와 최대 감소 상품군을 계산합니다."
    )
]

# ============================================================
# 9. 실제 도구 실행 함수
# ============================================================

async def execute_tool(
    name: str,
    args: dict,
    mcp_client: Client
) -> dict:
    """LLM이 선택한 실제 도구를 실행합니다."""

    # 1. 구매 금액 계산
    if name == "calculate_total_price":

        if set(args) != {
            "price",
            "quantity",
            "discount"
        }:
            raise ValueError(
                "구매 금액 도구의 매개변수가 올바르지 않습니다."
            )

        return calculate_total_price(**args)

    # 2. MCP 주문 조회
    if name == "lookup_order":

        if (
            set(args) != {"order_id"}
            or not isinstance(args["order_id"], str)
        ):
            raise ValueError(
                "주문 조회 매개변수가 올바르지 않습니다."
            )

        # MCP Client를 통해 실제 Server 호출
        result = await mcp_client.call_tool(
            "lookup_order",
            args
        )

        if result.is_error:
            raise RuntimeError(
                "MCP 주문 조회에 실패했습니다."
            )

        # 구조화된 반환값 확인
        data = result.structured_content

        if isinstance(data, dict):
            data = data.get("result", data)

        else:
            # 텍스트 반환값 처리
            texts = [
                item.text
                for item in result.content
                if getattr(item, "type", "") == "text"
            ]

            if not texts:
                raise RuntimeError(
                    "MCP 도구의 반환값이 없습니다."
                )

            data = json.loads(texts[0])

        if (
            not isinstance(data, dict)
            or data.get("status") == "error"
        ):
            raise ValueError(
                "주문 정보를 조회하지 못했습니다."
            )

        return data

    # 3. 매출 분석 도구 입력 검증
    if args != {}:
        raise ValueError(
            "매출 분석 도구에는 매개변수가 없습니다."
        )

    # 4. 전체 매출 분석
    if name == "calculate_sales_growth":
        return calculate_sales_growth()

    # 5. 상품군별 분석
    if name == "analyze_category_sales":
        return analyze_category_sales()

    raise ValueError(
        "허용되지 않은 도구입니다."
    )

# ============================================================
# 10. Tool Calling / MCP / Agent Loop
# ============================================================

async def run_tool_loop(
    llm: AsyncOpenAI,
    mcp_client: Client,
    question: str,
    task: str
) -> dict:
    """도구 선택·실행·결과 확인을 반복합니다."""

    # 1. 워크플로우별 사용할 도구 지정
    if task == "tool_calling":

        tools = PRICE_TOOLS

        expected = {
            "calculate_total_price"
        }

        extra = (
            "계산 도구를 사용한 뒤 "
            "결과에 근거하여 답변하세요."
        )

    elif task == "mcp":

        tools = ORDER_TOOLS

        expected = {
            "lookup_order"
        }

        extra = (
            "주문 상태는 MCP 주문 조회 도구로 확인하세요."
        )

    elif task == "agentic_workflow":

        # 데이터 검증은 반드시 수행
        validate_sales_data()

        tools = AGENT_TOOLS

        # 전체 매출 분석은 반드시 수행
        expected = {
            "calculate_sales_growth"
        }

        extra = (
            "먼저 전체 매출 분석 결과를 확인하세요. "
            "전체 매출이 감소했고 사용자가 상품군 분석을 "
            "요청했다면 상품군별 분석 도구를 추가 호출하세요. "
            "매출 감소의 원인은 추측하지 마세요."
        )

    else:
        raise ValueError(
            "알 수 없는 실행 경로입니다."
        )

    # 2. Agent 및 도구 사용 지침
    instructions = (
        "당신은 데이터 분석 보조자입니다. "
        "도구 결과에 없는 정보를 만들지 마세요. "
        + extra
    )

    next_input = question
    previous_id = None

    history = []
    succeeded = set()

    allowed_names = {
        tool["name"]
        for tool in tools
    }

    # 3. 최대 6회의 LLM 호출
    for step in range(1, 7):

        # Agentic Workflow에서는
        # 첫 번째 호출에 전체 매출 도구만 제공
        available = (
            tools[:1]
            if task == "agentic_workflow"
            and previous_id is None
            else tools
        )

        # 4. LLM 요청 구성
        request = {
            "model": MODEL,
            "instructions": instructions,
            "input": next_input,
            "tools": available,
            "tool_choice": (
                "required"
                if previous_id is None
                else "auto"
            ),
            "parallel_tool_calls": False,
            "store": True
        }

        if previous_id is not None:
            request["previous_response_id"] = previous_id

        # 5. LLM이 다음 작업 판단
        response = await llm.responses.create(
            **request
        )

        if response.status != "completed":
            raise RuntimeError(
                "도구 선택을 위한 LLM 요청이 완료되지 않았습니다."
            )

        # 6. 도구 호출 요청 확인
        calls = [
            item
            for item in response.output
            if item.type == "function_call"
        ]

        # 7. 도구 호출이 없으면 최종 답변 반환
        if not calls:

            if not response.output_text:
                raise RuntimeError(
                    "최종 답변이 비어 있습니다."
                )

            missing = sorted(
                expected - succeeded
            )

            return {
                "answer": response.output_text,
                "history": history,
                "completed": len(missing) == 0,
                "missing_tools": missing
            }

        # 8. 도구 호출이 있으면 실제 실행
        outputs = []

        for call in calls:

            try:
                args = json.loads(
                    call.arguments
                )

                if not isinstance(args, dict):
                    raise ValueError(
                        "매개변수는 JSON 객체여야 합니다."
                    )

                if call.name not in allowed_names:
                    raise ValueError(
                        "허용되지 않은 도구입니다."
                    )

                if call.name in succeeded:
                    raise ValueError(
                        "이미 실행된 도구입니다."
                    )

                # 실제 Python / MCP 도구 실행
                data = await execute_tool(
                    call.name,
                    args,
                    mcp_client
                )

                result = {
                    "status": "success",
                    "data": data
                }

                succeeded.add(call.name)

                # 전체 매출이 감소한 경우에만 상품군별 분석 필요
                if (
                    call.name == "calculate_sales_growth"
                    and data["change"] < 0
                ):
                    expected.add("analyze_category_sales")

            except (
                ValueError,
                TypeError,
                KeyError,
                RuntimeError
            ) as error:

                result = {
                    "status": "error",
                    "message": str(error)
                }

            # 9. 실행 이력 기록
            history.append({
                "step": step,
                "tool": call.name,
                "result": result
            })

            print(
                f"    [{step}회차] "
                f"{call.name}: {result['status']}"
            )

            print(
                "    반환값:",
                json.dumps(
                    result,
                    ensure_ascii=False
                )
            )

            # 10. LLM에 전달할 도구 결과 구성
            outputs.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": json.dumps(
                    result,
                    ensure_ascii=False
                )
            })

        # 11. 다음 LLM 호출에 이전 결과 연결
        previous_id = response.id
        next_input = outputs

    raise RuntimeError(
        "최대 LLM 반복 횟수에 도달했습니다."
    )

# ============================================================
# 11. 라우팅 기반 LLM 오케스트레이션
# ============================================================

async def run_orchestration(
    llm: AsyncOpenAI,
    mcp_client: Client,
    retriever: PolicyRetriever,
    question: str
) -> dict:
    """라우팅 → 워크플로우 실행 → 결과 통합."""

    # 1. 라우팅
    selected = await route_workflows(
        llm,
        question
    )

    print("  라우팅:", selected)

    # 2. 선택된 워크플로우 실행
    results = {}

    for name in selected:

        if name == "single_llm":

            results[name] = await single_llm_workflow(
                llm,
                question
            )

        elif name == "rag":

            results[name] = await rag_workflow(
                llm,
                retriever,
                question
            )

        else:

            results[name] = await run_tool_loop(
                llm,
                mcp_client,
                question,
                name
            )

    # 3. 하나의 워크플로우만 실행한 경우
    if len(results) == 1:

        answer = next(
            iter(results.values())
        )["answer"]

    # 4. 여러 워크플로우를 실행한 경우
    else:

        partial_answers = {
            name: item["answer"]
            for name, item in results.items()
        }

        answer = await llm_text(
            llm,
            (
                "다음 워크플로우 결과를 한 답변으로 통합하세요. "
                "없는 사실은 추가하지 마세요."
            ),
            json.dumps(
                partial_answers,
                ensure_ascii=False
            )
        )

    return {
        "routes": selected,
        "results": results,
        "answer": answer
    }

# ============================================================
# 12. 전체 프로그램 실행
# ============================================================

async def main() -> None:

    # 1. 실행할 테스트 유형 선택
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--case",
        choices=["all", *CASES.keys()],
        default="all"
    )

    args = parser.parse_args()

    # 2. API 키 확인
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError(
            ".env 파일에 OPENAI_API_KEY를 설정해야 합니다."
        )

    # 3. MCP Server 파일 경로 확인
    server_path = Path(__file__).with_name(
        "mcp_server.py"
    )

    if not server_path.is_file():
        raise FileNotFoundError(
            "mcp_server.py 파일이 필요합니다."
        )

    # 4. MCP Server 실행 정보 설정
    server = StdioServerParameters(
        command=sys.executable,
        args=["-u", str(server_path)]
    )

    # 5. RAG 문서 검색기 준비
    retriever = PolicyRetriever()

    # 6. LLM 및 MCP Client 연결
    async with (
        AsyncOpenAI() as llm,
        Client(server) as mcp_client
    ):

        # 7. MCP Server의 도구 확인
        tool_list = await mcp_client.list_tools()

        names = {
            tool.name
            for tool in tool_list.tools
        }

        if "lookup_order" not in names:
            raise RuntimeError(
                "MCP Server에 lookup_order 도구가 없습니다."
            )

        # 8. 사용자 질문별 실행
        for key, question in CASES.items():

            if args.case != "all" and key != args.case:
                continue

            print(f"\n=== {key} ===")
            print("질문:", question)

            # 9. 오케스트레이션 실행
            result = await run_orchestration(
                llm,
                mcp_client,
                retriever,
                question
            )

            # 10. 실행 결과 확인
            for name, data in result["results"].items():

                if "document_id" in data:
                    print(
                        "  검색 문서:",
                        data["document_id"]
                    )

                if "history" in data:

                    print(
                        "  실행 도구:",
                        [
                            event["tool"]
                            for event in data["history"]
                        ]
                    )

                    print(
                        "  필수 도구 완료:",
                        data["completed"]
                    )

                    if data["missing_tools"]:
                        print(
                            "  누락 도구:",
                            data["missing_tools"]
                        )

            print(
                "답변:",
                result["answer"]
            )

# ============================================================
# 13. 실행 시작점
# ============================================================

if __name__ == "__main__":
    asyncio.run(main())
```

> ✏️ **[코드 수정]** 원문은 `run_tool_loop()`의 `# 전체 매출이 감소한 경우에만 상품군별 분석 필요` 부분(`if`문 5줄과 주석)이 **탭**으로 들여써져 있어, 실행하면 바로 다음 오류가 납니다.
> ```text
> TabError: inconsistent use of tabs and spaces in indentation
> ```
> 바로 위의 `succeeded.add(call.name)`과 같은 깊이의 **공백 16칸**으로 맞췄습니다. 라우터 프롬프트 안의 탭도 공백으로 바꿨습니다. 그 밖의 코드는 원문과 같습니다.

---

## 4. 전체 프로그램 실행 및 결과 확인

### 4-1. 전체 실행

두 Python 파일을 저장한 뒤 다음 명령어를 실행합니다.

```bash
uv run python llm_orchestration.py
```

> 🖼️ (원본 교안 이미지. 노트에는 포함되지 않음)

> 🖼️ (원본 교안 이미지. 노트에는 포함되지 않음)

> 🖼️ (원본 교안 이미지. 노트에는 포함되지 않음)

전체 실행 시 다음 순서로 테스트합니다.

1. `summary` — 단일 LLM 호출
2. `rag` — RAG
3. `price` — Tool Calling
4. `order` — MCP
5. `agent` — Agentic Workflow
6. `multi` — 여러 워크플로우 선택

> ✏️ **[보충]** 예상대로 라우팅되고 도구가 한 번씩만 호출되면 OpenAI 요청은 **모두 18번**입니다. `summary`·`rag` 2번, `price`·`order` 3번, `agent`·`multi` 4번씩입니다. 라우팅에만 질문마다 1번이 쓰입니다. 비용을 줄이려면 4-2처럼 하나씩 실행하세요.

### 4-2. 특정 테스트 질문만 실행

다음과 같이 원하는 테스트 질문만 선택하여 실행할 수도 있습니다.

`--case`는 실행할 테스트 질문을 선택하는 옵션이며, 실제로 어떤 워크플로우를 실행할지는 라우터가 결정합니다.

또한 어떤 테스트 질문을 선택하더라도 프로그램 시작 시 RAG 검색기를 준비하고 MCP Server에 연결합니다.

```bash
# 단일 LLM 호출
uv run python llm_orchestration.py --case summary

# RAG
uv run python llm_orchestration.py --case rag

# Tool Calling
uv run python llm_orchestration.py --case price

# MCP
uv run python llm_orchestration.py --case order

# Agentic Workflow
uv run python llm_orchestration.py --case agent

# 여러 워크플로우
uv run python llm_orchestration.py --case multi
```

### 4-3. 실행 결과

다음은 LLM이 예상한 워크플로우와 도구를 선택했을 때의 정상 실행 예시입니다.

> 🖼️ (원본 교안 이미지. 노트에는 포함되지 않음)

> 🖼️ (원본 교안 이미지. 노트에는 포함되지 않음)

실제 LLM의 판단에 따라 라우팅 결과, 도구 호출 순서, 답변 표현이 달라질 수 있습니다.

따라서 예시 출력과 완전히 동일한지보다 **필요한 워크플로우가 선택되었는지, 실제 도구를 실행했는지, 반환 결과가 정확한지** 확인해야 합니다.

> ✏️ **[실행 확인]** 고친 코드를 실행해 전체 흐름을 확인했습니다(2026-12-24, Python 3.14). OpenAI는 호출하지 않고 **LLM의 응답만 미리 정해 두었으며**, MCP Server 연결과 Python 도구 계산은 실제로 실행했습니다. 아래는 `price`·`order`·`agent`의 출력이고, 답변은 LLM이 만드는 부분이라 생략했습니다.
> ```text
> === price ===
> 질문: 25,000원짜리 상품 2개에 5,000원 할인을 적용한 구매 금액을 계산해 주세요.
>   라우팅: ['tool_calling']
>     [1회차] calculate_total_price: success
>     반환값: {"status": "success", "data": {"total_price": 45000}}
>   실행 도구: ['calculate_total_price']
>   필수 도구 완료: True
>
> === order ===
> 질문: 주문번호 A100의 배송 상태를 주문 관리 시스템에서 조회해 주세요.
>   라우팅: ['mcp']
>     [1회차] lookup_order: success
>     반환값: {"status": "success", "data": {"status": "success", "order_id": "A100", "delivery_status": "배송 완료", "paid_amount": 45000}}
>   실행 도구: ['lookup_order']
>   필수 도구 완료: True
>
> === agent ===
> 질문: 지난주 대비 이번 주 전체 매출을 확인하고 감소했다면 가장 크게 감소한 상품군도 알려주세요.
>   라우팅: ['agentic_workflow']
>     [1회차] calculate_sales_growth: success
>     반환값: {"status": "success", "data": {"previous_sales": 23000000, "current_sales": 20000000, "change": -3000000, "growth_rate": -13.04}}
>     [2회차] analyze_category_sales: success
>     반환값: {"status": "success", "data": {"changes": {"의류": -3000000, "전자제품": 500000, "생활용품": -500000}, "largest_decrease_category": "의류", "largest_decrease_amount": -3000000}}
>   실행 도구: ['calculate_sales_growth', 'analyze_category_sales']
>   필수 도구 완료: True
> ```
> 실제 모델이 어떤 워크플로우와 도구를 고르는지, `gpt-5.6-luna`라는 모델 이름을 쓸 수 있는지는 확인하지 않았습니다.

---

## 5. 전체 실행 흐름 이해하기

### 5-1. 프로그램 시작 — `main()`

프로그램의 실행 시작점은 다음 코드입니다.

```python
if __name__ == "__main__":
    asyncio.run(main())
```

`main()`에서는 실행할 테스트 유형을 확인하고, LLM과 MCP Client, RAG 검색기를 준비합니다.

**실행 순서**

```text
Python 프로그램 실행
    ↓
main()
    ↓
실행할 테스트 유형 확인
    ↓
API 키 확인
    ↓
MCP Server 경로 확인
    ↓
RAG 검색기 준비
    ↓
LLM 및 MCP Client 연결
    ↓
사용자 질문 실행
```

### 5-2. 라우팅 — `route_workflows()`

다음 코드는 사용자 요청에 필요한 워크플로우를 선택합니다.

```python
selected = await route_workflows(
    llm,
    question
)
```

예를 들어 사용자가 다음과 같이 요청했다고 가정하겠습니다.

"고객 문의를 요약하고 반품 규정도 알려주세요."

LLM은 다음과 같은 JSON 문자열을 반환할 수 있습니다.

```json
{
  "workflows": ["single_llm", "rag"]
}
```

`route_workflows()`는 이 응답을 Python 딕셔너리로 변환하고, 워크플로우 이름의 유효성을 검증한 뒤 중복을 제거하여 다음과 같은 리스트를 반환합니다.

```python
["single_llm", "rag"]
```

라우터는 LLM을 이용하여 필요한 워크플로우를 판단합니다.

하지만 이 단계에서 실제 요약이나 규정 검색이 수행된 것은 아닙니다.

**라우팅은 실행할 작업을 선택하는 과정이며, 실제 작업 실행과 구분해야 합니다.**

> ✏️ **[실행 확인]** 라우터의 응답이 잘못된 경우를 넣어 보면 모두 **예외로 프로그램이 멈춥니다**. `main()`에 예외 처리가 없어 뒤의 질문도 실행되지 않습니다.
>
> | 라우터 응답 | 결과 |
> | --- | --- |
> | `{"workflows": ["rag", "rag"]}` | 중복을 제거하고 `["rag"]` 실행 |
> | `{"workflows": ["weather"]}` | `ValueError` (허용되지 않은 라우팅 결과) |
> | `{"workflows": []}` | `ValueError` (워크플로우 목록 없음) |
> | JSON이 아닌 일반 문장 | `JSONDecodeError` |
>
> 이름이 목록에 있는지는 검사하지만 **그 선택이 질문에 맞는지**는 검사하지 않습니다. 또한 "안녕하세요"처럼 어디에도 맞지 않는 요청을 위한 선택지가 없으므로, 실제 서비스라면 "해당 없음" 경로를 하나 두는 것이 좋습니다.

### 5-3. 워크플로우 실행 — `run_orchestration()`

라우터가 반환한 결과를 이용하여 실제 워크플로우를 실행합니다.

```python
for name in selected:

    if name == "single_llm":
        ...

    elif name == "rag":
        ...

    else:
        ...
```

`single_llm`이면 단일 LLM 호출 함수를 실행합니다.

`rag`이면 관련 문서를 검색하고 답변을 생성합니다.

Tool Calling, MCP, Agentic Workflow는 공통된 도구 실행 구조를 활용하므로 `run_tool_loop()`에 연결합니다.

> ✏️ **[보충]** `for`문 안에서 하나씩 `await`하므로, `async`를 썼어도 워크플로우는 **순서대로** 실행됩니다. 라우터가 독립적인 작업들을 골랐다면 `asyncio.gather()`로 동시에 실행할 수도 있습니다. ([참고자료: 비동기식 프로그래밍과 데코레이터](02_ref_async_decorator.md) 3-2)

### 5-4. 여러 워크플로우 결과 통합

두 개 이상의 워크플로우를 실행한 경우 각각의 결과를 수집합니다.

```python
partial_answers = {
    name: item["answer"]
    for name, item in results.items()
}
```

예를 들어 다음과 같은 결과가 있을 수 있습니다.

```python
{
    "single_llm": "고객이 운동화 반품을 문의함",
    "rag": "미사용 상품은 수령일로부터 7일 이내 반품 신청 가능"
}
```

이후 LLM이 두 결과를 하나의 답변으로 통합합니다.

이때 실제로 확인되지 않은 정보가 추가되지 않았는지 확인해야 합니다.

> ✏️ **[보충]** 통합 단계의 LLM은 각 워크플로우의 `answer`만 받습니다. 사용자의 원래 질문과 `completed`·`missing_tools`는 전달되지 않습니다. 그래서 한 워크플로우에서 필수 도구가 빠졌어도 통합하는 LLM은 그 사실을 알 수 없습니다. 이런 경우를 알리고 싶다면 `partial_answers`에 `completed` 값도 함께 넣어야 합니다.

---

## 6. 다섯 가지 워크플로우의 주요 코드 이해하기

### 6-1. 단일 LLM 호출

`single_llm_workflow()`는 사용자의 질문을 LLM에 전달하여 요약 결과를 생성합니다.

```python
answer = await llm_text(
    llm,
    "고객 문의만 한 문장으로 요약하세요.",
    question
)
```

이 과정에서는 외부 문서 검색이나 실제 Python 도구 실행이 필요하지 않습니다.

따라서 고객 문의 분류·요약과 같은 자연어 처리 작업에 적합합니다.

### 6-2. RAG

RAG에서는 먼저 관련 업무 규정을 검색합니다.

```python
document = retriever.search(question)
```

이후 검색된 규정과 사용자 질문을 LLM에 전달합니다.

```python
answer = await llm_text(
    llm,
    "제공된 업무 규정에 근거하여 답변하세요.",
    f"[업무 규정]\n{document['text']}\n\n"
    f"[사용자 요청]\n{question}"
)
```

이번 코드에서는 Hugging Face 임베딩 모델을 이용하여 두 규정의 유사도를 비교합니다.

문서가 두 개뿐이므로 Vector DB 없이 메모리에서 유사도 검색을 수행합니다.

하지만 다음과 같은 RAG의 기본 구조는 동일합니다.

**질문 임베딩 → 관련 문서 검색 → 검색 문서와 질문을 LLM에 전달 → 답변 생성**

> ✏️ **[실행 확인]** 같은 모델의 ONNX 양자화 버전으로 유사도를 재 봤습니다. `sentence-transformers`로 실행하면 값이 조금 다를 수 있습니다.
>
> | 질문 | P1 (반품) | P2 (취소) | 선택 |
> | --- | --- | --- | --- |
> | 회사 규정상 미사용 상품의 반품 신청 기한은 며칠인가요? | 0.8890 | 0.8464 | P1 |
> | 발송 전인데 주문 취소할 수 있나요? | 0.8450 | 0.9154 | P2 |
> | 환불은 며칠 만에 입금되나요? | 0.8442 | 0.8377 | P1 |
> | 오늘 서울 날씨 어때? | 0.7938 | 0.7839 | P1 |
>
> 관련 규정이 **없는 질문에도 항상 하나를 골라 줍니다**. 날씨 질문도 약 0.79가 나오므로 유사도 숫자가 높다고 관련 문서라고 볼 수 없습니다. 이 코드에서 이를 막아 주는 것은 "규정에 없는 내용은 추측하지 마세요"라는 지침뿐입니다. 실제로는 기준 점수를 정해 그보다 낮으면 "관련 규정 없음"으로 처리하는 방법을 함께 쓸 수 있고, 기준은 실제 질문들로 확인해 정해야 합니다.

### 6-3. Tool Calling

Tool Calling에서는 LLM이 필요한 도구와 매개변수를 선택합니다.

이번 예제에서는 다음 계산 함수를 제공합니다.

```python
def calculate_total_price(
    price: int,
    quantity: int,
    discount: int
) -> dict:
```

LLM이 다음과 같은 도구 호출을 요청할 수 있습니다.

```json
{
  "name": "calculate_total_price",
  "arguments": {
    "price": 25000,
    "quantity": 2,
    "discount": 5000
  }
}
```

이 정보 자체가 계산 결과는 아닙니다.

> ✏️ **[보충]** 위 JSON은 이해하기 쉽게 정리한 모양입니다. 실제 Responses API의 `arguments`는 `"{\"price\": 25000, ...}"` 같은 **JSON 문자열**이라서, 코드에서 `json.loads(call.arguments)`로 변환합니다.

실제 계산은 Python의 `calculate_total_price()` 함수에서 수행합니다.

계산 결과는 다시 LLM에 전달하여 자연어 답변 생성에 활용합니다.

### 6-4. MCP

MCP에서는 외부 도구를 MCP Server에서 제공합니다.

이번 실습에서 제공하는 도구는 `lookup_order`입니다.

LLM이 해당 도구를 선택하면 다음 코드가 실행됩니다.

```python
result = await mcp_client.call_tool(
    "lookup_order",
    args
)
```

MCP Client는 별도 프로세스로 실행된 MCP Server에 요청을 전달합니다.

Server는 실제 주문 정보를 조회하여 반환합니다.

여기서 중요한 점은 **LLM의 Tool Calling 요청과 MCP Client·Server의 통신 과정이 연결되어 있다는 것**입니다.

> ✏️ **[실행 확인]** 없는 주문번호를 조회하면 Server는 "주문 정보가 없습니다."라고 답하지만, `execute_tool()`이 이를 "주문 정보를 조회하지 못했습니다."로 바꿔 LLM에 전달합니다. LLM은 **주문이 없는 것인지 시스템 오류인지** 구분할 수 없습니다. 이유까지 안내하려면 Server의 `message`를 그대로 넘기는 편이 좋습니다. 소문자 `a100`도 없는 주문으로 처리됩니다.

### 6-5. Agentic Workflow

이번 Agentic Workflow에서는 하나의 Agent가 다음 두 분석 도구를 사용합니다.

- `calculate_sales_growth()` — 전체 매출 분석
- `analyze_category_sales()` — 상품군별 분석

먼저 전체 매출 증감률을 확인합니다.

이후 전체 매출이 감소했고 사용자 요청에 추가 분석이 필요하다면 상품군별 분석 도구를 호출할 수 있습니다.

이처럼 후속 작업이 이전 분석 결과에 따라 달라질 수 있습니다.

> ✏️ **[보충]** "감소했으면 상품군별로 분석한다"는 `if`문으로도 적을 수 있는 분기입니다. 학습용으로 단순하게 만든 예시이고, Agentic Workflow는 경우의 수를 미리 다 적기 어려울 때 더 필요합니다. ([참고자료: LLM 오케스트레이션](01_ref_llm_orchestration.md) 6-3)

---

## 7. 단일 Agent와 Agent Loop

### 7-1. 단일 Agent란?

단일 Agent는 하나의 Agent가 여러 도구를 활용하여 업무를 수행하는 구조입니다.

이번 실습에서는 하나의 Agent에 전체 매출 분석 도구와 상품군별 분석 도구를 제공합니다.

두 개의 도구를 사용하지만 Agent는 하나이므로 단일 Agent 구조에 해당합니다.

### 7-2. Agent Loop의 실행 흐름

```text
사용자 요청
    ↓
LLM이 필요한 도구 판단
    ↓
도구 호출 요청
    ↓
Python 함수 실행
    ↓
도구 결과 반환
    ↓
LLM이 후속 작업 판단
    ├── 추가 분석 필요 → 다른 도구 호출
    └── 작업 완료 → 최종 답변
```

이번 코드에서는 `run_tool_loop()`가 이 역할을 수행합니다.

> ✏️ **[실행 확인]** LLM이 같은 도구만 계속 요청하게 해 보면, 두 번째부터는 "이미 실행된 도구입니다."라는 오류를 돌려주고 6번째 요청 뒤 `RuntimeError: 최대 LLM 반복 횟수에 도달했습니다.`로 끝납니다. 이 예외를 처리하는 코드가 없어, 여러 워크플로우 중 하나만 이렇게 되어도 **먼저 끝난 다른 결과까지 답변으로 나오지 않습니다**.

### 7-3. LLM의 도구 선택

```python
response = await llm.responses.create(
    **request
)
```

이번 Agentic Workflow에서는 첫 번째 LLM 호출 시 전체 매출 분석 도구만 제공하고, `tool_choice="required"`로 설정하여 해당 도구를 반드시 호출하도록 구성했습니다.

두 번째 LLM 호출부터는 두 분석 도구를 모두 제공하고, `tool_choice="auto"`로 설정합니다.

이후 LLM은 사용자 요청과 이전 도구 실행 결과를 확인하여 상품군별 분석을 추가로 수행할지, 최종 답변을 생성할지 판단합니다.

이후 도구 호출 여부를 확인합니다.

```python
calls = [
    item
    for item in response.output
    if item.type == "function_call"
]
```

도구 호출이 있다면 실제 함수를 실행합니다.

도구 호출이 없다면 최종 답변을 확인하고 종료합니다.

### 7-4. 실제 도구 실행

```python
data = await execute_tool(
    call.name,
    args,
    mcp_client
)
```

이 함수는 LLM이 선택한 도구 이름과 매개변수를 확인합니다.

실제 도구가 Python 함수라면 해당 함수를 실행합니다.

MCP 도구라면 MCP Client를 이용하여 Server에 실행을 요청합니다.

> ✏️ **[실행 확인]** 이 코드는 **성공한 도구를 이름만으로** 기억해 다시 실행하지 않습니다. 그래서 "A100과 A200의 배송 상태를 알려주세요"처럼 같은 도구를 다른 값으로 두 번 써야 하는 요청은 처리하지 못합니다. A200 조회는 "이미 실행된 도구입니다."로 거절되는데 `completed`는 `True`입니다. 상품 두 종류의 금액 계산도 마찬가지입니다.
>
> 도구 이름과 매개변수를 함께 비교하면 해결됩니다. `succeeded = set()` 아래에 `executed = set()`을 추가하고 다음과 같이 바꿉니다.
> ```python
> # 기존: if call.name in succeeded:
> call_key = (
>     call.name,
>     json.dumps(args, sort_keys=True)
> )
>
> if call_key in executed:
>     raise ValueError(
>         "이미 실행된 도구입니다."
>     )
>
> # 기존: succeeded.add(call.name) 바로 아래에 추가
> executed.add(call_key)
> ```
> 이렇게 바꾸면 A100과 A200은 모두 조회되고, A200을 한 번 더 요청할 때만 거절됩니다.

### 7-5. 중간 결과 전달

도구 실행 결과는 다음과 같이 구성합니다.

```python
outputs.append({
    "type": "function_call_output",
    "call_id": call.call_id,
    "output": json.dumps(
        result,
        ensure_ascii=False
    )
})
```

이 결과를 다음 LLM 요청에 전달합니다.

```python
previous_id = response.id
next_input = outputs
```

`previous_response_id`를 이용하여 이전 LLM 응답과 새로운 도구 결과를 연결합니다.

이후 LLM은 해당 결과를 확인하여 추가 도구를 호출할지 또는 작업을 완료할지 판단합니다.

### 7-6. 일반적인 워크플로우와의 차이

다음 코드를 살펴보겠습니다.

```python
summary = calculate_sales_growth()

if summary["growth_rate"] < 0:
    categories = analyze_category_sales()
```

이 코드는 개발자가 정의한 조건에 따라 작업을 실행합니다.

반면 Agentic Workflow에서는 LLM이 실행 결과를 확인하고 후속 작업을 판단할 수 있도록 구성합니다.

| 구분 | 일반 자동화 워크플로우 | Agentic Workflow |
| --- | --- | --- |
| 후속 작업 결정 | Python 조건문 | LLM 판단 가능 |
| 실제 계산 | Python | Python |
| 실행 흐름 | 사전 정의 | 일부 흐름을 동적으로 결정 |
| 반복 제한 | Python | Python에서 관리 가능 |

이번 코드에서는 필수 분석 순서를 일부 고정하면서, 이후 분석 도구의 선택은 LLM이 판단하도록 구성했습니다.

**따라서 Agentic Workflow를 사용한다고 해서 모든 작업을 LLM이 자유롭게 결정하도록 만들 필요는 없습니다.**

> ✏️ **[보충]** `expected.add("analyze_category_sales")` 부분도 "감소했으면 상품군 분석이 필요하다"는 Python 규칙입니다. 즉 이 코드는 **다음 도구의 선택은 LLM에 맡기되, 제대로 골랐는지는 Python으로 확인**하는 구조입니다.

---

## 8. 실행 이력과 결과 검증

### 8-1. 실행 이력(Execution Trace)

Agent의 최종 답변만 확인하면 실제로 어떤 도구가 실행되었는지 파악하기 어렵습니다.

따라서 도구 실행 이력을 기록합니다.

```python
history.append({
    "step": step,
    "tool": call.name,
    "result": result
})
```

예를 들어 Agentic Workflow에서 다음 실행 이력이 생성될 수 있습니다.

```text
1회차: calculate_sales_growth → 성공
2회차: analyze_category_sales → 성공
```

이 기록을 이용하면 필요한 분석 도구가 실제로 사용되었는지 확인할 수 있습니다.

### 8-2. 필수 도구 사용 여부 검증

이번 Agentic Workflow에서는 전체 매출 분석 도구를 반드시 실행해야 합니다.

이후 전체 매출이 감소한 경우에는 상품군별 분석 도구도 필수 검증 대상에 추가합니다.

이번 실습 데이터에서는 전체 매출이 감소했으므로 두 도구가 모두 정상적으로 실행되어야 합니다.

따라서 전체 매출 분석 도구가 정상적으로 실행되고 매출 감소가 확인된 이후에는 `expected`에 다음과 같은 값이 저장됩니다.

```python
expected = {
    "calculate_sales_growth",
    "analyze_category_sales"
}
```

정상 실행된 도구를 `succeeded`에 저장하고 실제 실행 결과와 비교합니다.

```python
missing = sorted(
    expected - succeeded
)
```

`missing`이 비어 있다면 필요한 두 도구가 모두 정상적으로 실행되었다는 의미입니다.

하지만 **필요한 도구를 모두 실행했다고 최종 답변의 정확성까지 보장되는 것은 아닙니다.**

> ✏️ **[표현 수정]** 원문 "저장됩니다" 뒤에 빠진 마침표를 넣었습니다.

> ✏️ **[실행 확인]** `completed`를 볼 때 두 가지를 주의해야 합니다.
>
> 1. **기록만 하고 막지는 않습니다.** 상품군별 분석을 빼먹으면 `completed`가 `False`가 되지만 답변은 그대로 출력됩니다. 막으려면 `completed`가 `False`일 때 다시 요청하거나 사람의 검토로 넘기는 처리가 필요합니다. ([4장 2강](04_lec2_agent_result_validation.md) 3절)
> 2. **사용자의 요청은 보지 않습니다.** "전체 매출만 알려주세요"라고 해서 전체 분석만 했어도, 매출이 감소했다면 `analyze_category_sales`가 누락된 것으로 표시됩니다.

### 8-3. 계산 결과와 최종 답변의 정확성

이번 매출 데이터에서 기대하는 결과는 다음과 같습니다.

```json
{
  "growth_rate": -13.04,
  "largest_decrease_category": "의류",
  "largest_decrease_amount": -3000000
}
```

그런데 LLM이 다음과 같이 답변했다고 가정하겠습니다.

"이번 주 매출은 13.04% 증가했고, 가장 많이 감소한 상품군은 전자제품입니다."

이 경우 실제 계산 결과와 최종 답변이 일치하지 않습니다.

따라서 다음 항목을 구분하여 검증해야 합니다.

| 검증 항목 | 확인 내용 |
| --- | --- |
| 라우팅 정확성 | 적절한 워크플로우를 선택했는가? |
| 도구 선택 | 필요한 도구를 사용했는가? |
| 도구 실행 | 실제 함수가 정상 실행되었는가? |
| 계산 정확성 | 실제 계산값이 정답과 일치하는가? |
| 작업 완전성 | 사용자의 요청을 모두 처리했는가? |
| 답변 정확성 | 도구 결과를 올바르게 설명했는가? |

> ✏️ **[보충]** 이 프로그램이 자동으로 확인하는 것은 **도구 선택과 도구 실행**의 일부입니다. 위의 틀린 답변("13.04% 증가, 전자제품")을 넣어 실행해도 `필수 도구 완료: True`가 나옵니다. 답변의 증감 방향을 확인하는 예시 코드는 [4장 2강](04_lec2_agent_result_validation.md) 3절 8번에 있습니다.

### 8-4. 오류 유형에 따른 개선

| 오류 유형 | 우선 확인할 부분 |
| --- | --- |
| 라우팅 오류 | 라우터의 프롬프트·분류 기준 |
| 도구 선택 오류 | Tool Schema·Agent 지침 |
| 매개변수 오류 | 입력값 검증 |
| MCP 연결 오류 | Server 실행·연결 설정 |
| 데이터 오류 | 원본 데이터·검증 로직 |
| 계산 오류 | Python 계산 함수 |
| 반복 오류 | Agent Loop·종료 조건 |
| 답변 오류 | 도구 결과 전달·최종 답변 생성 |

오류를 발견했다면 문제가 발생한 단계에 맞춰 개선해야 합니다.

예를 들어 Python 함수의 계산식이 잘못되었다면 프롬프트를 수정하기보다 해당 함수를 수정해야 합니다.

반면 계산 결과는 정확하지만 LLM이 증가와 감소를 반대로 설명한다면 최종 답변 생성과 결과 검증 방식을 개선해야 합니다.

---

## 연습문제

다음 문제들을 통해 LLM부터 Agents 파트까지 이어지는 내용을 확인해보겠습니다.

### 문제 1. MCP Server

1. `mcp_server.py`는 어떤 역할을 수행하나요?
2. `@mcp.tool()`은 어떤 역할을 하나요?
3. MCP Server를 실행했다고 주문 조회 함수가 바로 실행되나요?
4. `llm_orchestration.py`는 MCP Server와 어떻게 연결하나요?

### 문제 2. 라우팅

1. `route_workflows()`는 어떤 역할을 수행하나요?
2. 라우터는 하나의 워크플로우만 선택해야 하나요?
3. `run_orchestration()`은 라우팅 결과를 어떻게 활용하나요?

### 문제 3. Tool Calling과 MCP

1. Tool Calling에서 LLM이 반환하는 도구 호출 요청은 실제 함수 실행 결과인가요?
2. 실제 구매 금액 계산은 어느 함수가 담당하나요?
3. MCP Client의 `call_tool()`은 어떤 작업을 수행하나요?
4. MCP를 사용하면 Tool Calling이 불필요해지나요?

### 문제 4. 단일 Agent

사용자가 다음과 같이 요청했습니다.

"전체 매출을 확인하고 감소했다면 가장 많이 감소한 상품군도 알려주세요."

1. 먼저 실행할 분석 도구는 무엇인가요?
2. 전체 매출 증감률이 -13.04%라면 어떤 추가 작업이 필요한가요?
3. Agent Loop에서 도구 실행 결과를 LLM에 다시 전달하는 이유는 무엇인가요?
4. 두 개의 도구를 사용한다면 멀티 에이전트에 해당하나요?

### 문제 5. 결과 검증

다음 실행 결과가 있습니다.

```text
calculate_sales_growth → 성공
최종 답변 생성 → 성공
```

사용자는 전체 매출 변화와 최대 감소 상품군을 모두 요청했습니다.

1. 필요한 도구가 모두 실행되었나요?
2. 어떤 분석이 누락되었나요?
3. 최종 답변이 생성되었다는 이유만으로 작업이 완료되었다고 볼 수 있나요?
4. Agent의 실행 결과를 평가하려면 어떤 정보를 추가로 확인해야 하나요?

<details>
<summary><b>예시 답안 (클릭해서 펼치기)</b></summary>

**문제 1**

1. 주문 조회 기능을 MCP 방식으로 제공합니다.
2. Python 함수를 MCP Server의 도구로 등록합니다.
3. 아닙니다. MCP Client가 해당 도구를 호출해야 실제 조회가 수행됩니다.
4. `StdioServerParameters`와 `Client`를 이용하여 별도 Python 프로세스로 실행하고 연결합니다.

**문제 2**

1. 사용자 요청에 필요한 워크플로우를 선택합니다.
2. 아닙니다. 하나 또는 여러 개를 선택할 수 있습니다.
3. 선택된 워크플로우를 실행하고 결과를 수집·통합합니다.

**문제 3**

1. 아닙니다. 도구 실행 요청입니다.
2. `calculate_total_price()`가 수행합니다.
3. MCP Server에 특정 도구 실행을 요청하고 결과를 반환받습니다.
4. 아닙니다. Tool Calling과 MCP는 함께 활용할 수 있습니다.

**문제 4**

1. `calculate_sales_growth()`입니다.
2. `analyze_category_sales()`를 이용하여 추가 분석할 수 있습니다.
3. LLM이 실제 중간 결과를 확인하고 후속 작업 또는 종료 여부를 판단하기 위해서입니다.
4. 아닙니다. 하나의 Agent가 두 도구를 사용하는 단일 Agent입니다.

**문제 5**

1. 아닙니다.
2. `analyze_category_sales()`를 이용한 상품군별 분석이 누락되었습니다.
3. 아닙니다. 필요한 분석이 모두 수행되었는지 확인해야 합니다.
4. 도구 호출 이력, 실제 계산값, 필요한 작업 완료 여부 및 최종 답변의 정확성을 함께 확인해야 합니다.

</details>

---

## 질문 · 더 알아볼 것



---

## ✏️ 수정 내역

개념 설명은 원문 그대로 두었습니다. 가장 중요한 수정은 3-2 전체 코드의 **들여쓰기 오류**입니다. 원문대로 복사하면 `TabError`로 실행되지 않습니다. 보충 중에서는 **같은 도구를 다른 값으로 두 번 쓸 수 없는 점**(7-4)과 **`completed`가 답변을 막아 주지 않는 점**(8-2)이 중요합니다.

실행 확인은 OpenAI를 호출하지 않고 LLM 응답을 미리 정해 두고 했습니다(2026-12-24, Windows, Python 3.14, `mcp` 2.3.0). MCP Server 연결과 Python 도구는 실제로 실행했습니다. 임베딩은 `sentence-transformers` 대신 같은 모델의 ONNX 양자화 버전을 썼습니다. `mcp_server.py`와 `llm_orchestration.py`는 프로젝트에 추가하지 않았고 `sentence-transformers`도 설치하지 않았습니다.

| # | 위치 | 종류 | 원문 | 수정 / 추가 내용 |
| --- | --- | --- | --- | --- |
| 1 | 전체 | 형식 | Notion `<aside>`·아이콘·토글, 언어 표시 없는 코드 블록 | 태그 제거, 예시 답안은 `<details>`, `python` / `json` / `bash` / `text` 표시 추가 |
| 2 | 4-1, 4-3 | 형식 | `image.png` 5곳 (이미지 없음) | 🖼️ 자리 표시 |
| 3 | 도입 | 표현 수정 | "앞선 강의에서는 … 각각 구현했습니다" | "앞선 2~4장에서는 … 각각 살펴봤습니다" (RAG 구현은 이번이 처음) |
| 4 | 1-3 | 실행 확인 | (없음) | `lookup_order` 실제 반환값, 없는 주문도 `is_error=False` |
| 5 | 1-5 | 보충 | (없음) | 기존 루트 파일과 이름이 겹치지 않음, 두 파일은 같은 폴더에 |
| 6 | 3-1 | 보충 | (없음) | 추가로 필요한 것은 `sentence-transformers`뿐, `.env`는 이미 `.gitignore`에 있음 |
| 7 | 3-2 | **코드 수정** | `run_tool_loop()`의 `if`문이 탭으로 들여써짐 (`TabError`) | 공백 16칸으로 수정, 프롬프트 안의 탭도 공백으로 |
| 8 | 4-1 | 보충 | (없음) | 전체 실행 시 OpenAI 요청 18번 |
| 9 | 4-3 | 실행 확인 | (없음) | `price`·`order`·`agent`의 실제 도구 출력 |
| 10 | 5-2 | 실행 확인 | (없음) | 잘못된 라우팅 응답별 결과, "해당 없음" 경로 제안 |
| 11 | 5-3 | 보충 | (없음) | 워크플로우는 순서대로 실행됨, `asyncio.gather()` |
| 12 | 5-4 | 보충 | (없음) | 통합 LLM에는 원래 질문과 `completed`가 전달되지 않음 |
| 13 | 6-2 | 실행 확인 | (없음) | 질문별 유사도, 관련 없는 질문에도 항상 문서를 선택 |
| 14 | 6-3 | 보충 | (없음) | 실제 `arguments`는 JSON 문자열 |
| 15 | 6-4 | 실행 확인 | (없음) | 없는 주문의 이유가 LLM에 전달되지 않음 |
| 16 | 6-5 | 보충 | (없음) | `if`문으로도 만들 수 있는 단순한 분기 |
| 17 | 7-2 | 실행 확인 | (없음) | 반복 제한에 걸리면 다른 워크플로우 결과도 나오지 않음 |
| 18 | 7-4 | 실행 확인 | (없음) | 같은 도구를 다른 값으로 두 번 쓸 수 없음, 이름과 매개변수를 함께 비교하는 코드 |
| 19 | 7-6 | 보충 | (없음) | 선택은 LLM, 확인은 Python |
| 20 | 8-2 | 표현 수정 | "저장됩니다" (마침표 누락) | "저장됩니다." |
| 21 | 8-2 | 실행 확인 | (없음) | `completed`는 기록용이며 사용자 요청을 반영하지 않음 |
| 22 | 8-3 | 보충 | (없음) | 이 프로그램이 자동으로 확인하는 범위, 4장 2강 예시 코드 |
