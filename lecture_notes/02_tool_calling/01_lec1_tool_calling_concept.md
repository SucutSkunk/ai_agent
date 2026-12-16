# Tool Calling의 개념과 구조

> 구분: 2장 1강
>
> ✏️ 표시는 원문을 수정하거나 보충한 부분입니다. 전체 수정 내역은 문서 끝에 있습니다.

## 학습 목표

- Tool Calling의 개념과 기본 동작 원리를 설명할 수 있다.
- LLM이 도구 호출을 요청하는 과정과 실제 함수가 실행되는 과정을 구분할 수 있다.
- Tool Schema에 포함되는 주요 정보를 이해할 수 있다.
- Python 함수를 Tool Calling으로 연결하고 도구 실행 결과를 LLM에 전달할 수 있다.
- 도구 실행 결과를 활용하여 LLM이 후속 답변을 생성하는 흐름을 이해할 수 있다.

---

## 이번에 배울 것

앞선 1장에서는 AI Agent의 개념을 이해하고, 데이터 분석 업무를 세부 작업으로 나누어 필요한 도구와 실행 흐름을 설계했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는" → "앞선 1장에서는" (1장 1~2강 내용을 가리키므로)

이번 강의에서는 설계한 Python 함수를 실제 LLM과 연결하는 방법을 학습합니다.

LLM은 사용자의 요청을 이해하고 필요한 도구를 선택할 수 있지만, 일반적인 Function Calling에서는 Python 함수를 직접 실행하지 않습니다.

따라서 LLM이 요청한 도구를 애플리케이션에서 실행하고, 그 결과를 LLM에 다시 전달하는 과정이 필요합니다.

**1. Tool Calling의 동작 원리와 실행 흐름**

LLM이 도구 호출을 요청하고, Python이 실제 함수를 실행한 뒤 결과를 LLM에 전달하는 전체 과정을 학습합니다.

**2. Tool Schema와 함수·매개변수 정의**

LLM이 사용할 도구의 이름과 설명, 입력 매개변수를 정의하고 Tool Schema를 구성하는 방법을 학습합니다.

**3. 도구 호출 결과를 활용한 LLM의 후속 처리**

여러 도구 호출 결과를 연결하고, LLM이 추가 도구 사용이나 최종 답변 생성을 결정하는 과정을 학습합니다.

---

## 1. Tool Calling의 동작 원리와 실행 흐름

이커머스 기업에서 매출 데이터를 분석하는 AI Agent를 구현하려고 합니다.

사용자가 다음과 같이 질문했습니다.

**사용자 질문**

> 지난주 대비 이번 주 의류 매출이 얼마나 변했나요?

기업에서 관리하는 매출 데이터는 다음과 같습니다.

| 상품군 | 지난주 매출 | 이번 주 매출 |
| --- | --- | --- |
| 의류 | 1,000만 원 | 700만 원 |
| 전자제품 | 800만 원 | 850만 원 |
| 생활용품 | 500만 원 | 450만 원 |

*위 데이터는 실습을 위한 가상의 매출 데이터입니다.*

사용자가 의류 매출의 변화를 질문했으므로 다음과 같은 계산이 필요합니다.

**매출 증감률(%) = (이번 주 매출 - 지난주 매출) / 지난주 매출 × 100**

의류 상품군의 매출 증감률은 다음과 같습니다.

(700 - 1,000) / 1,000 × 100 = -30%

따라서 의류 매출은 지난주 대비 30% 감소했습니다.

이 작업을 LLM과 연결하려면 어떻게 해야 할까요?

앞선 1장 2강에서는 Python으로 매출 증감률을 계산하는 함수를 구현했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는" → "앞선 1장 2강에서는"

이번에는 LLM이 사용자의 질문을 확인하고 해당 함수를 사용하도록 구성하겠습니다.

**Tool Calling을 활용한 처리 과정**

1. 사용자 질문을 LLM에 전달합니다.
2. LLM은 매출 분석 도구가 필요하다고 판단합니다.
3. LLM이 도구 이름과 필요한 매개변수를 반환합니다.
4. Python 프로그램이 해당 도구를 실제로 실행합니다.
5. Python 프로그램이 계산 결과를 LLM에 전달합니다.
6. LLM은 계산 결과를 바탕으로 최종 답변을 생성합니다.

예를 들어 LLM이 다음과 같은 도구 호출을 요청할 수 있습니다.

```json
{
  "name": "get_sales_change",
  "arguments": {
    "category": "의류"
  }
}
```

이 정보는 LLM이 `get_sales_change` 도구를 사용하고 싶다는 요청입니다.

**아직 Python 함수가 실행된 것은 아닙니다.**

Python 프로그램은 해당 요청을 확인하여 실제 함수를 실행하고 결과를 반환합니다.

**함수 실행 결과 예시**

```json
{
  "category": "의류",
  "previous_sales": 10000000,
  "current_sales": 7000000,
  "growth_rate": -30.0
}
```

이 결과를 다시 LLM에 전달하면 다음과 같은 답변을 생성할 수 있습니다.

> 이번 주 의류 매출은 700만 원으로 지난주 1,000만 원 대비 30% 감소했습니다.

이처럼 **LLM이 도구 실행을 요청하고, 애플리케이션이 실제 함수를 실행한 뒤 결과를 다시 LLM에 전달하는 방식이 Tool Calling**입니다.

**핵심 개념**

- **Tool Calling:** LLM이 외부 도구의 실행을 요청하고, 그 결과를 활용할 수 있도록 연결하는 방식
- **Function Call:** LLM이 함수 이름과 입력 매개변수를 지정하여 반환하는 도구 호출 요청
- **Tool Schema:** LLM에 도구의 기능과 입력값 구조를 알려주는 명세
- **Arguments:** 도구 실행에 필요한 매개변수 값
- **Tool Result:** 실제 도구 실행 후 애플리케이션이 반환한 결과
- **Call ID:** 도구 호출 요청과 실행 결과를 연결하기 위한 식별자

### 1. Tool Calling이 필요한 이유

LLM은 자연어로 질문에 답하거나 분석 결과를 설명하는 데 활용할 수 있습니다.

하지만 외부 데이터베이스에 저장된 정보를 확인하거나 실제 Python 함수를 실행하는 작업은 별도의 기능이 필요합니다.

예를 들어 다음과 같은 질문을 생각해 보겠습니다.

> 이번 주 의류 매출이 얼마나 감소했나요?

LLM에 매출 데이터를 제공하지 않았다면 실제 매출 변화에 대해 정확하게 답변할 수 없습니다.

반면 매출 데이터를 조회하고 계산하는 Python 함수를 도구로 제공하면 LLM이 해당 기능을 사용하도록 구성할 수 있습니다.

Tool Calling을 통해 다음과 같은 작업을 연결할 수 있습니다.

| 작업 | Python 또는 외부 도구 | LLM의 역할 |
| --- | --- | --- |
| 데이터 조회 | 데이터베이스·API 호출 | 필요한 데이터 판단 |
| 통계 계산 | Pandas·Python 함수 | 필요한 계산 도구 선택 |
| 데이터 검증 | 검증 함수 | 오류 결과 확인 |
| 추가 분석 | 분석 함수 | 후속 작업 필요 여부 판단 |
| 결과 요약 | 도구에서 반환한 결과 | 사용자 질문에 맞는 답변 생성 |

중요한 점은 **LLM에 모든 작업을 직접 수행하도록 맡기는 것이 아니라, 필요한 작업을 실제 도구에 위임할 수 있다는 것**입니다.

예를 들어 매출 합계는 Python으로 계산하고, LLM은 어떤 상품군을 분석해야 하는지 판단하도록 구성할 수 있습니다.

### 2. Tool Calling의 전체 실행 흐름

일반적인 Function Calling은 다음과 같은 과정으로 동작합니다.

**전체 처리 흐름**

```text
사용자 질문
    ↓
LLM API 요청
(질문 + 사용 가능한 도구 정보)
    ↓
LLM 응답
(도구 이름 + 매개변수)
    ↓
Python 프로그램
(요청한 도구 확인)
    ↓
실제 Python 함수 실행
    ↓
도구 실행 결과
    ↓
LLM API에 결과 전달
    ↓
LLM 최종 답변 생성
```

이 과정을 크게 다섯 단계로 구분할 수 있습니다.

**① LLM에 도구 정보 전달**

어떤 도구를 사용할 수 있는지 LLM에 알려줍니다.

예를 들어 `get_sales_change`라는 도구가 있으며 상품군을 입력받아 매출 증감률을 계산한다는 정보를 제공합니다.

**② LLM의 도구 호출 요청**

LLM은 사용자 질문을 확인하고 도구 사용이 필요한지 판단합니다.

필요한 경우 도구 이름과 매개변수를 반환합니다.

**③ 애플리케이션의 도구 실행**

Python 프로그램이 LLM의 요청을 확인하고 실제 함수를 실행합니다.

**④ 도구 실행 결과 전달**

함수에서 계산된 결과를 다시 LLM에 전달합니다.

**⑤ 최종 답변 생성**

LLM은 도구 실행 결과를 이용하여 사용자 질문에 답변합니다.

이때 LLM이 추가 도구 호출을 요청할 수도 있습니다.

따라서 실제 AI Agent에서는 도구 실행과 후속 판단을 반복할 수 있도록 구성할 수 있습니다.

다만 이번 절에서는 가장 기본적인 **도구 호출 1회 → 함수 실행 → 최종 답변 생성**의 흐름을 중심으로 살펴보겠습니다.

> ✏️ **[표현 수정]** 원문 "이번 섹션에서는" → "이번 절에서는" (노트 전체에서 "절"로 통일)

> 🖼️ (원본 교안 이미지: Tool Calling 전체 실행 흐름도. 노트에는 포함되지 않음)

### 3. LLM의 도구 호출 요청과 실제 실행의 차이

Tool Calling에서 특히 중요한 점은 다음 두 가지를 구분하는 것입니다.

**① LLM의 도구 호출 요청**

LLM이 어떤 도구를 사용하고 어떤 값을 전달할지 지정하는 단계입니다.

예를 들어 다음과 같은 응답을 반환할 수 있습니다.

```json
{
  "name": "get_sales_change",
  "arguments": {
    "category": "의류"
  }
}
```

이는 도구 실행을 요청하는 정보입니다.

**② Python 함수 실행**

애플리케이션이 LLM이 반환한 정보를 확인하고 실제 함수를 실행하는 단계입니다.

예를 들어 다음과 같습니다.

```python
def get_sales_change(category):
    sales = {
        "의류": {
            "previous": 10000000,
            "current": 7000000
        }
    }

    values = sales[category]

    growth = (
        (values["current"] - values["previous"])
        / values["previous"]
        * 100
    )

    return {
        "category": category,
        "growth_rate": round(growth, 2)
    }

result = get_sales_change("의류")

print(result)
```

**실행 결과**

```
{'category': '의류', 'growth_rate': -30.0}
```

여기서는 Python이 실제로 계산을 수행합니다.

따라서 LLM의 도구 호출 요청만으로는 계산이 완료되지 않습니다.

**LLM은 도구를 호출할지 판단하고, 애플리케이션은 허용된 도구를 실제로 실행합니다.**

일부 Agent 프레임워크에서는 이러한 실행 과정을 내부적으로 처리해 주기도 합니다.

하지만 기본 원리는 동일하며, 도구 호출과 실제 실행이 구분된다는 점을 이해하는 것이 중요합니다.

> ✏️ **[보충]** 1장 2강 1절 7번에서 쓴 **OpenAI Agents SDK**가 바로 이런 프레임워크입니다. 그때는 `@tool`을 붙인 함수를 Agent의 `tools`에 넣고 `Runner.run()`을 호출하기만 했는데, SDK가 안에서 "도구 호출 요청 확인 → 함수 실행 → 결과 전달 → 다시 LLM 호출"을 대신 반복해 준 것입니다. 이번 강의는 그 안쪽 과정을 직접 코드로 짜 보는 것입니다.

### 4. Tool Schema의 역할

LLM이 도구를 사용하려면 어떤 도구가 있고 어떤 값을 입력해야 하는지 알아야 합니다.

이러한 정보를 정의한 것이 Tool Schema입니다.

예를 들어 다음과 같은 도구를 정의할 수 있습니다.

**도구 이름**

`get_sales_change`

**기능**

상품군을 입력받아 지난주 대비 이번 주 매출 증감률을 계산합니다.

**입력값**

`category`: 분석할 상품군 이름

이러한 정보를 JSON Schema 형식으로 정의하여 LLM에 전달할 수 있습니다.

예를 들어 다음과 같습니다.

```json
{
  "type": "function",
  "name": "get_sales_change",
  "description": "상품군별 지난주 대비 이번 주 매출 증감률을 계산합니다.",
  "parameters": {
    "type": "object",
    "properties": {
      "category": {
        "type": "string",
        "description": "분석할 상품군 이름"
      }
    },
    "required": ["category"],
    "additionalProperties": false
  },
  "strict": true
}
```

이 정보의 주요 역할은 다음과 같습니다.

| 항목 | 의미 |
| --- | --- |
| `type` | 도구의 유형 |
| `name` | 도구 이름 |
| `description` | 도구가 수행하는 작업 |
| `parameters` | 입력 매개변수 구조 |
| `properties` | 매개변수별 타입과 설명 |
| `required` | 반드시 전달해야 하는 매개변수 |
| `strict` | 정의한 스키마를 엄격하게 따르도록 요청하는 설정 |

Tool Schema의 자세한 작성 방법은 2절에서 학습합니다.

> ✏️ **[표현 수정]** 원문 "다음 섹션에서" → "2절에서"

이번에는 **LLM이 도구의 이름과 기능, 필요한 입력값을 이해하기 위해 Tool Schema가 필요하다**는 점에 집중하겠습니다.

### 5. 도구 실행 결과를 다시 전달해야 하는 이유

LLM이 도구 호출을 요청하고 Python이 함수를 실행했다고 가정하겠습니다.

Python에서는 다음과 같은 결과가 생성되었습니다.

```json
{
  "category": "의류",
  "previous_sales": 10000000,
  "current_sales": 7000000,
  "growth_rate": -30.0
}
```

하지만 이 결과를 LLM에 다시 전달하지 않으면 LLM은 실제 함수의 반환값을 확인할 수 없습니다.

따라서 애플리케이션은 실행 결과를 LLM에 전달해야 합니다.

OpenAI Responses API에서는 이러한 결과를 `function_call_output` 항목으로 전달할 수 있습니다.

예를 들어 다음과 같은 구조입니다.

```json
{
  "type": "function_call_output",
  "call_id": "call_example_123",
  "output": "{\"category\":\"의류\",\"growth_rate\":-30.0}"
}
```

여기서 `call_id`는 어떤 도구 호출 요청에 대한 실행 결과인지 연결하는 역할을 합니다.

> 🖼️ (원본 교안 이미지: `call_id`로 도구 호출 요청과 실행 결과를 연결하는 구조. 노트에는 포함되지 않음)

*위 call_id는 구조 설명을 위한 가상의 값입니다. 실제 실행에서는 API 응답에 포함된 call_id를 그대로 사용해야 합니다.*

이 결과를 전달하면 LLM은 도구의 반환값을 활용하여 최종 답변을 생성할 수 있습니다.

**도구를 실행하는 것과 실행 결과를 LLM이 활용하도록 전달하는 것은 서로 다른 단계입니다.**

> ✏️ **[보충]** `output` 값이 딕셔너리가 아니라 **문자열**(`"{\"category\": ...}"`)인 점에 주의하세요. 그래서 6번 코드에서 함수 결과를 `json.dumps()`로 문자열로 바꿔서 넣습니다. `ensure_ascii=False`를 주면 한글이 `의류`처럼 바뀌지 않고 그대로 들어갑니다.

### 6. Python으로 Tool Calling 구현하기

이번에는 OpenAI Responses API를 이용하여 실제 Tool Calling을 구현하겠습니다.

사용자가 상품군별 매출 변화를 질문하면 LLM이 도구 호출을 요청하고, Python이 매출 증감률을 계산한 뒤 결과를 다시 LLM에 전달하도록 구성합니다.

**실습 목표**

1. Python 분석 함수를 작성합니다.
2. Tool Schema를 정의합니다.
3. 사용자 질문과 도구 정보를 LLM에 전달합니다.
4. LLM이 요청한 도구를 실행합니다.
5. 실행 결과를 다시 LLM에 전달합니다.
6. 최종 답변을 확인합니다.

**실행 환경 준비**

```bash
uv add openai python-dotenv
```

프로젝트 폴더의 `.env` 파일에 API 키를 설정합니다.

```
OPENAI_API_KEY=발급받은_API_키
```

> ✏️ **[보충]** 이 프로젝트는 `openai`(3.69.1)와 `python-dotenv`(1.2.4)가 이미 `pyproject.toml`에 들어 있어서 `uv add`를 다시 하지 않아도 됩니다. `.env`도 이미 `.gitignore`에 등록되어 있습니다.

**전체 실행 코드**

```python
import json

from dotenv import load_dotenv
from openai import OpenAI

# 1. API 키 불러오기
load_dotenv()

client = OpenAI()

# 2. 매출 데이터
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

# 3. Python 분석 함수
def get_sales_change(category: str) -> dict:
    if category not in sales_data:
        return {
            "error": "존재하지 않는 상품군입니다."
        }

    values = sales_data[category]

    previous = values["previous"]
    current = values["current"]

    growth = (
        (current - previous) / previous * 100
    )

    return {
        "category": category,
        "previous_sales": previous,
        "current_sales": current,
        "growth_rate": round(growth, 2)
    }

# 4. LLM에 제공할 Tool Schema
tools = [
    {
        "type": "function",
        "name": "get_sales_change",
        "description": (
            "상품군별 지난주 대비 "
            "이번 주 매출 변화를 조회합니다."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "enum": [
                        "의류",
                        "전자제품",
                        "생활용품"
                    ],
                    "description": "분석할 상품군"
                }
            },
            "required": ["category"],
            "additionalProperties": False
        },
        "strict": True
    }
]

# 5. 사용자 질문
question = (
    "지난주 대비 이번 주 의류 매출은 "
    "얼마나 변했나요?"
)

# 6. 첫 번째 LLM 요청
first_response = client.responses.create(
    model="gpt-5.6-luna",
    instructions=(
        "매출 정보가 필요하면 제공된 도구를 사용하세요. "
        "도구 결과에 없는 수치를 생성하지 마세요."
    ),
    input=question,
    tools=tools,
    tool_choice="required",
    parallel_tool_calls=False
)

# 7. 도구 호출 요청 확인
tool_calls = [
    item
    for item in first_response.output
    if item.type == "function_call"
]

if not tool_calls:
    raise RuntimeError("도구 호출 요청이 없습니다.")

tool_outputs = []

for call in tool_calls:
    print("=== LLM의 도구 호출 요청 ===")
    print("도구 이름:", call.name)
    print("매개변수:", call.arguments)

    # 8. 허용된 도구인지 확인
    if call.name != "get_sales_change":
        result = {
            "error": "허용되지 않은 도구입니다."
        }
    else:
        # 매개변수 확인
        arguments = json.loads(call.arguments)
        category = arguments["category"]

        # 실제 Python 함수 실행
        result = get_sales_change(category)

    print("\n=== Python 함수 실행 결과 ===")
    print(result)

    # 9. 도구 실행 결과 구성
    tool_outputs.append({
        "type": "function_call_output",
        "call_id": call.call_id,
        "output": json.dumps(
            result,
            ensure_ascii=False
        )
    })

# 10. 도구 실행 결과를 LLM에 전달
final_response = client.responses.create(
    model="gpt-5.6-luna",
    previous_response_id=first_response.id,
    instructions=(
        "도구 실행 결과에 근거하여 답변하세요. "
        "도구 결과에 없는 수치를 생성하지 마세요. "
        "오류가 반환되면 결과를 추측하지 마세요."
    ),
    input=tool_outputs
)

# 11. 최종 답변 확인
print("\n=== LLM 최종 답변 ===")
print(final_response.output_text)
```

> 🖼️ (원본 교안 이미지: 위 코드의 실행 결과 화면. 노트에는 포함되지 않음)

> ✏️ **[실행 확인]** `openai` 3.69.1(Python 3.14)에서 `responses.create()`가 `previous_response_id`, `tool_choice`, `parallel_tool_calls`를 모두 받는 것을 확인했습니다. 실제 API 호출은 하지 않고(API 키·비용), LLM 응답만 흉내 내는 가짜 클라이언트로 코드 흐름을 끝까지 실행했습니다. Python 쪽 출력은 아래와 같습니다. 최종 답변 문장은 모델이 만들기 때문에 실행할 때마다 다를 수 있습니다.
> ```
> === LLM의 도구 호출 요청 ===
> 도구 이름: get_sales_change
> 매개변수: {"category": "의류"}
>
> === Python 함수 실행 결과 ===
> {'category': '의류', 'previous_sales': 10000000, 'current_sales': 7000000, 'growth_rate': -30.0}
> ```
> - `model="gpt-5.6-luna"`는 강의 자료에 적힌 이름입니다. 모델 이름은 자주 바뀌므로, 오류가 나면 OpenAI 문서에서 현재 사용할 수 있는 이름을 확인하세요.

### 7. 코드 실행 과정 이해하기

앞선 코드의 핵심 과정을 단계별로 살펴보겠습니다.

**① Python 분석 함수 정의**

```python
def get_sales_change(category: str) -> dict:
    ...
```

상품군을 입력받아 실제 매출 데이터를 확인하고 증감률을 계산합니다.

이 함수 자체는 일반적인 Python 함수입니다.

**② Tool Schema 정의**

```python
tools = [
    {
        "type": "function",
        "name": "get_sales_change",
        ...
    }
]
```

LLM에 어떤 도구가 있고 어떤 매개변수를 전달해야 하는지 알려줍니다.

**③ 첫 번째 LLM 요청**

```python
first_response = client.responses.create(
    model="gpt-5.6-luna",
    input=question,
    tools=tools,
    tool_choice="required",
    parallel_tool_calls=False
)
```

질문과 사용 가능한 도구 정보를 전달합니다.

`tool_choice="required"`는 LLM이 하나 이상의 도구 호출을 요청하도록 하는 설정입니다.

`parallel_tool_calls=False`는 한 번의 LLM 응답에서 도구 호출 요청이 최대 하나만 생성되도록 제한하는 설정입니다.

따라서 두 설정을 함께 사용하면 정상적인 응답에서 하나의 도구 호출 요청이 생성되도록 구성할 수 있습니다.

다만 이는 LLM 응답 한 번에 대한 제한이며, 후속 LLM 요청에서 다른 도구를 추가로 호출하는 것은 가능합니다.

실제 서비스에서는 모델이 도구 사용 여부를 판단하도록 기본값인 `auto` 방식을 사용할 수도 있습니다.

**④ 도구 호출 요청 확인**

```python
tool_calls = [
    item
    for item in first_response.output
    if item.type == "function_call"
]
```

LLM 응답에서 실제 도구 호출 요청을 찾습니다.

도구 호출 요청이 없는 경우에는 Python 함수를 실행하지 않습니다.

> ✏️ **[보충]** `first_response.output`은 리스트이고, 안에는 `function_call` 말고도 일반 메시지(`message`)나 추론 과정 항목(`reasoning`) 같은 다른 종류가 섞여 있을 수 있습니다. 그래서 `item.type == "function_call"`로 걸러 내는 것입니다.

**⑤ 실제 함수 실행**

```python
arguments = json.loads(call.arguments)
category = arguments["category"]

result = get_sales_change(category)
```

LLM이 반환한 매개변수를 확인하여 Python 함수를 실행합니다.

이 부분에서 실제 매출 데이터 조회와 계산이 수행됩니다.

> ✏️ **[보충]** `call.arguments`는 딕셔너리가 아니라 `'{"category": "의류"}'` 같은 **JSON 문자열**입니다. 그래서 `json.loads()`로 딕셔너리로 바꾼 뒤에 값을 꺼냅니다. (5번에서 결과를 `json.dumps()`로 문자열로 만든 것과 반대 방향)

**⑥ 도구 결과 전달**

```python
tool_outputs.append({
    "type": "function_call_output",
    "call_id": call.call_id,
    "output": json.dumps(result, ensure_ascii=False)
})
```

도구 실행 결과를 LLM에 전달할 수 있는 형태로 구성합니다.

`call_id`는 LLM이 요청한 도구 호출과 실제 실행 결과를 연결합니다.

**⑦ 두 번째 LLM 요청**

```python
final_response = client.responses.create(
    model="gpt-5.6-luna",
    previous_response_id=first_response.id,
    instructions=(
        "도구 실행 결과에 근거하여 답변하세요. "
        "도구 결과에 없는 수치를 생성하지 마세요. "
        "오류가 반환되면 결과를 추측하지 마세요."
    ),
    input=tool_outputs
)
```

`previous_response_id`를 이용하여 첫 번째 LLM 응답의 문맥을 이어가고, 도구 실행 결과를 전달합니다.

다만 이전 요청의 `instructions`는 자동으로 유지되지 않으므로 후속 요청에도 필요한 지시사항을 전달해야 합니다.

이후 LLM은 전달받은 지시사항과 도구 실행 결과를 바탕으로 최종 답변을 생성합니다.

이번 예제에서는 도구 호출 한 번으로 필요한 정보를 모두 확보했으므로 최종 답변을 생성합니다.

실제 Agent에서는 결과를 확인한 뒤 추가 도구 호출이 발생할 수도 있습니다.

> ✏️ **[보충]** 두 번째 요청에는 `tools`를 넘기지 않았습니다. 이 예제는 두 번째 요청에서 답변만 받으면 되기 때문입니다. 3절 6번처럼 결과를 보고 **도구를 또 부를 수 있어야 하는** 경우에는 요청할 때마다 `tools`를 다시 넘깁니다.

### 8. Tool Calling과 AI Agent의 관계

Tool Calling은 AI Agent를 구현하는 데 활용할 수 있는 중요한 기술입니다.

하지만 **Tool Calling을 한 번 수행했다고 해서 반드시 AI Agent가 되는 것은 아닙니다.**

예를 들어 다음과 같은 프로그램을 생각해 보겠습니다.

**프로그램 A**

사용자의 질문을 확인하고 매출 계산 함수를 한 번 호출한 뒤 결과를 답변합니다.

**프로그램 B**

사용자의 질문을 확인하고 필요한 데이터를 조회합니다. 도구 실행 결과를 확인한 뒤 추가 분석 도구를 호출할지 판단하고, 필요한 경우 여러 작업을 반복합니다.

두 프로그램 모두 Tool Calling을 사용할 수 있습니다.

하지만 프로그램 B는 중간 결과를 바탕으로 후속 작업을 결정하도록 구성되어 있으므로 Agent의 동작 방식에 더 가깝습니다.

| 구분 | Tool Calling | AI Agent |
| --- | --- | --- |
| 개념 | 외부 도구를 호출하기 위한 기능 | 목표를 달성하기 위한 작업 수행 시스템 |
| 주요 역할 | 도구 이름과 매개변수 요청 및 결과 연결 | 작업 판단·도구 활용·후속 작업 수행 |
| 반복 실행 | 반드시 필요하지 않음 | 필요에 따라 반복 가능 |
| 관계 | Agent 구현에 활용 가능한 기술 | Tool Calling 등을 활용하여 구성 가능 |

따라서 Tool Calling은 Agent와 동일한 개념이 아니라, **Agent가 외부 환경과 상호작용하도록 구현할 때 사용할 수 있는 수단**입니다.

### 9. Tool Calling에서 발생할 수 있는 오류

LLM이 도구 호출을 요청할 때도 오류가 발생할 수 있습니다.

예를 들어 다음과 같은 상황이 있습니다.

| 오류 유형 | 발생 상황 | 확인할 사항 |
| --- | --- | --- |
| 잘못된 도구 선택 | 매출 분석 대신 다른 도구 요청 | 도구 설명·선택 조건 |
| 잘못된 매개변수 | 존재하지 않는 상품군 전달 | 입력값 검증 |
| 함수 실행 오류 | Python 함수에서 예외 발생 | 오류 메시지 및 처리 로직 |
| 데이터 조회 실패 | 필요한 데이터 확보 실패 | 데이터 소스 상태 |
| 결과 해석 오류 | 매출 감소를 증가로 설명 | 도구 반환값과 답변 비교 |
| 후속 처리 누락 | 실행 결과를 LLM에 전달하지 않음 | `function_call_output` 확인 |

특히 LLM이 반환한 매개변수는 실제 함수에 전달하기 전에 검증해야 합니다.

예를 들어 허용된 상품군이 아닌 값을 전달했다면 무조건 실행하기보다 오류를 반환하거나 사용자에게 확인할 수 있습니다.

또한 LLM이 반환한 함수 이름을 그대로 사용하여 임의의 Python 함수를 실행하도록 구성해서는 안 됩니다.

**애플리케이션에서 실행을 허용한 도구만 호출할 수 있도록 제한해야 합니다.**

앞선 코드에서는 도구 이름을 확인한 뒤 `get_sales_change()` 함수만 실행하도록 구성했습니다.

실제 시스템에서는 입력값 검증과 예외 처리, 도구별 권한 확인 등을 추가할 수 있습니다.

> ✏️ **[보충]** "함수 이름을 그대로 실행"하는 나쁜 예는 `globals()[call.name](**arguments)`나 `eval(call.name)` 같은 코드입니다. 이렇게 하면 LLM이 어떤 이름을 돌려주든 그 이름의 함수가 실행됩니다. 도구가 많아지면 아래처럼 **허용한 도구만 담은 딕셔너리**를 만들어 두고 그 안에서만 찾는 방식을 많이 씁니다.
> ```python
> ALLOWED_TOOLS = {"get_sales_change": get_sales_change}
>
> func = ALLOWED_TOOLS.get(call.name)
> if func is None:
>     result = {"error": "허용되지 않은 도구입니다."}
> ```

### 10. Tool Calling 구현 시 확인할 사항

Tool Calling을 구현한 뒤에는 다음 사항을 확인하는 것이 좋습니다.

| 확인 항목 | 주요 질문 |
| --- | --- |
| 도구 정의 | LLM에 도구의 기능과 입력값을 올바르게 전달했는가? |
| 도구 호출 요청 | LLM이 적절한 도구를 요청했는가? |
| 매개변수 | 요청한 값이 실제 사용자 질문과 일치하는가? |
| 함수 실행 | Python 함수가 실제로 실행되었는가? |
| 실행 결과 | 반환된 수치와 데이터가 올바른가? |
| 결과 전달 | 함수 결과를 LLM에 다시 전달했는가? |
| 최종 답변 | LLM이 실행 결과를 정확하게 설명했는가? |

이러한 확인 과정을 통해 도구 호출 요청, 실제 함수 실행, 최종 답변 생성 중 어느 부분에서 문제가 발생했는지 구분할 수 있습니다.

이번 예제에서는 매출 분석 도구 하나를 사용했습니다.

이어지는 2절에서는 여러 도구를 정의하고 필요한 도구를 선택하도록 구성하며, 2강에서는 API나 외부 데이터 소스를 연결하는 방법을 학습합니다.

> ✏️ **[표현 수정]** 원문 "이후 강의에서는 여러 도구를 정의하고 … API나 외부 데이터 소스를 연결하는 방법을 학습합니다" → 여러 도구 정의는 이 강의 2절, API 연결은 2강에서 다루므로 나눠서 적음

**Tool Calling의 핵심은 LLM이 실제 함수를 직접 실행하는 것이 아니라, 실행할 도구와 매개변수를 요청하고 애플리케이션이 해당 도구를 실행한 뒤 결과를 LLM에 다시 전달한다는 점입니다.**

---

### 연습문제 1. Tool Calling의 기본 실행 흐름

다음 문제를 통해 Tool Calling의 기본 실행 흐름과 LLM·Python 함수의 역할을 확인해 보겠습니다.

#### 문제 1. Tool Calling의 실행 과정

이커머스 기업에서 다음과 같은 질문을 받았습니다.

> 지난주 대비 이번 주 의류 매출이 얼마나 변했나요?

다음과 같은 매출 데이터가 있습니다.

| 상품군 | 지난주 매출 | 이번 주 매출 |
| --- | --- | --- |
| 의류 | 1,000만 원 | 700만 원 |

LLM이 다음과 같은 도구 호출을 요청했습니다.

```json
{
  "name": "get_sales_change",
  "arguments": {
    "category": "의류"
  }
}
```

1. 위 JSON은 실제 Python 함수의 실행 결과인가요?
2. `name`과 `arguments`는 각각 어떤 역할을 하나요?
3. 실제 매출 증감률 계산은 어떤 구성 요소에서 수행하나요?
4. Python 함수 실행 이후 LLM이 최종 답변을 생성하려면 어떤 과정이 필요한가요?

#### 문제 2. Tool Calling과 AI Agent 구분

다음 두 프로그램을 생각해 보겠습니다.

**프로그램 A**

LLM이 상품군별 매출 분석 도구를 한 번 호출하고 그 결과를 요약합니다.

**프로그램 B**

LLM이 매출 데이터를 조회하고, 매출 감소 여부에 따라 상품군별 분석이나 재고 조회 도구를 추가로 호출합니다. 필요한 정보를 확보하면 최종 결과를 요약합니다.

1. 프로그램 A와 B 모두 Tool Calling을 사용한다고 볼 수 있나요?
2. 프로그램 B가 AI Agent의 동작 방식에 더 가까운 이유는 무엇인가요?
3. Tool Calling과 AI Agent는 동일한 개념인가요?

#### 문제 3. Tool Calling 결과 검증

다음과 같은 상황이 발생했습니다.

**상황 A**

LLM이 존재하지 않는 상품군을 매개변수로 전달했습니다.

**상황 B**

Python 함수는 `growth_rate = -30.0`을 반환했지만 LLM은 매출이 30% 증가했다고 답변했습니다.

**상황 C**

Python 함수가 정상적으로 실행되었지만 결과를 LLM에 다시 전달하지 않았습니다.

1. 상황 A에서는 어떤 검증이 필요한가요?
2. 상황 B에서는 어떤 문제가 발생했나요?
3. 상황 C에서는 어떤 처리 단계가 누락되었나요?
4. Tool Calling을 구현할 때 도구 호출 기록과 결과를 확인해야 하는 이유는 무엇인가요?

<details>
<summary><b>예시 답안 (클릭해서 펼치기)</b></summary>

**1. Tool Calling의 실행 과정**

1. 아닙니다. LLM이 도구 이름과 매개변수를 지정하여 반환한 도구 호출 요청입니다.
2. `name`은 사용할 도구의 이름을 나타내고, `arguments`는 도구에 전달할 매개변수를 나타냅니다.
3. 애플리케이션에서 호출한 Python 함수가 실제 데이터를 확인하고 계산을 수행합니다.
4. Python 함수의 실행 결과를 `function_call_output` 형태로 LLM에 전달하고, LLM의 후속 응답을 받아야 합니다.

**2. Tool Calling과 AI Agent 구분**

1. 두 프로그램 모두 Tool Calling을 사용한다고 볼 수 있습니다.
2. 프로그램 B에서는 중간 실행 결과에 따라 후속 작업이 필요한지 판단하고 추가 도구를 선택하기 때문입니다.
3. 아닙니다. Tool Calling은 도구 실행을 연결하는 기능이고, AI Agent는 목표를 달성하기 위해 작업을 판단하고 도구를 사용하는 시스템입니다.

**3. Tool Calling 결과 검증**

1. 매개변수가 허용된 값인지 확인하고, 잘못된 값이라면 도구 실행을 거부하거나 오류를 반환해야 합니다.
2. LLM이 실제 계산 결과를 잘못 해석하여 증가와 감소 방향을 반대로 설명한 오류입니다.
3. 도구 실행 결과를 LLM에 전달하는 단계가 누락되었습니다.
4. 어떤 도구가 어떤 매개변수로 실행되었는지 확인하고, 도구 실행 오류와 LLM의 결과 해석 오류를 구분하기 위해서입니다.

</details>

---

## 2. Tool Schema와 함수·매개변수 정의

이커머스 기업에서 데이터 분석 Agent를 개발하고 있습니다.

앞선 1절에서는 LLM이 매출 분석 도구를 호출하고, Python이 실제 함수를 실행한 뒤 결과를 LLM에 다시 전달하는 과정을 학습했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는" → "앞선 1절에서는" (같은 강의의 1절 내용이므로)

이번에는 Agent가 여러 도구 중 적절한 도구를 선택하고, 필요한 매개변수를 정확하게 전달하도록 구성하려고 합니다.

예를 들어 다음 두 가지 도구가 있다고 가정하겠습니다.

| 도구 | 기능 | 필요한 입력 |
| --- | --- | --- |
| `get_sales_change()` | 상품군별 매출 증감률 계산 | 상품군 |
| `get_top_decrease_categories()` | 매출 감소가 큰 상품군 조회 | 조회할 상품군 수 |

사용자는 다음과 같이 서로 다른 질문을 할 수 있습니다.

**질문 A**

> 지난주 대비 이번 주 의류 매출이 얼마나 변했나요?

**질문 B**

> 매출 감소액이 가장 큰 상품군 2개를 알려주세요.

질문 A에서는 `get_sales_change()` 도구를 사용하고, `category` 매개변수에 `의류`를 전달해야 합니다.

질문 B에서는 `get_top_decrease_categories()` 도구를 사용하고, `limit` 매개변수에 `2`를 전달해야 합니다.

예상되는 도구 호출 요청은 다음과 같습니다.

**질문 A의 도구 호출 요청**

```json
{
  "name": "get_sales_change",
  "arguments": {
    "category": "의류"
  }
}
```

**질문 B의 도구 호출 요청**

```json
{
  "name": "get_top_decrease_categories",
  "arguments": {
    "limit": 2
  }
}
```

이때 LLM이 도구를 올바르게 사용하려면 다음 정보를 알아야 합니다.

1. 어떤 도구를 사용할 수 있는가?
2. 각 도구가 어떤 작업을 수행하는가?
3. 도구에 어떤 매개변수를 전달해야 하는가?
4. 매개변수의 데이터 타입은 무엇인가?
5. 어떤 값이 허용되는가?

이러한 정보를 정의한 것이 **Tool Schema**입니다.

Tool Schema를 명확하게 작성하면 LLM이 적절한 도구와 매개변수를 선택하도록 유도할 수 있습니다.

다만 Schema를 정의했다고 해서 실제 함수 실행의 안전성과 결과의 정확성이 자동으로 보장되지는 않습니다.

따라서 Python 함수에서도 매개변수와 실행 조건을 확인해야 합니다.

**핵심 개념**

- **Tool Schema:** LLM에 제공하는 도구의 이름·기능·입력 매개변수 등의 명세
- **JSON Schema:** JSON 데이터의 구조와 타입, 허용 조건 등을 정의하는 형식
- **Parameter:** 함수나 도구가 실행될 때 입력받는 매개변수
- **Required Parameter:** 도구를 호출할 때 반드시 제공해야 하는 매개변수
- **Enum:** 매개변수가 가질 수 있는 값을 지정한 목록
- **Strict Mode:** LLM이 반환하는 도구 호출 인수가 정의된 Schema를 따르도록 제한하는 설정

### 1. Tool Schema의 기본 구조

Tool Schema는 LLM이 사용할 수 있는 도구의 기능과 입력 매개변수를 정의한 정보입니다.

예를 들어 상품군별 매출 증감률을 계산하는 Python 함수가 있다고 가정하겠습니다.

```python
def get_sales_change(category: str) -> dict:
    # 상품군별 매출 변화를 계산하는 함수
    ...
```

이 함수는 `category`라는 문자열을 입력받습니다.

하지만 Python 함수만 정의했다고 해서 LLM이 자동으로 함수의 역할과 사용 방법을 알 수 있는 것은 아닙니다.

따라서 Tool Schema를 이용하여 다음 정보를 전달할 수 있습니다.

- 도구 이름
- 도구가 수행하는 작업
- 입력 매개변수 이름
- 매개변수의 데이터 타입
- 허용되는 입력값

OpenAI Responses API에서는 다음과 같이 정의할 수 있습니다.

```python
tool_schema = {
    "type": "function",
    "name": "get_sales_change",
    "description": "상품군의 지난주 대비 이번 주 매출 증감률을 계산합니다.",
    "parameters": {
        "type": "object",
        "properties": {
            "category": {
                "type": "string",
                "description": "분석할 상품군 이름"
            }
        },
        "required": ["category"],
        "additionalProperties": False
    },
    "strict": True
}
```

주요 항목의 의미는 다음과 같습니다.

| 항목 | 역할 |
| --- | --- |
| `type` | LLM에 제공하는 도구 유형 |
| `name` | 도구를 식별하는 이름 |
| `description` | 도구의 기능과 사용 목적 |
| `parameters` | 입력 매개변수 전체 구조 |
| `properties` | 매개변수별 이름과 설정 |
| `required` | 필수로 전달해야 하는 매개변수 |
| `additionalProperties` | 정의하지 않은 추가 매개변수 허용 여부 |
| `strict` | Schema를 엄격히 따르도록 제한하는 설정 |

Python에서 작성한 딕셔너리를 API에 전달하면 SDK가 JSON 형식으로 처리합니다.

따라서 Python 코드에서는 `False`, `True`를 사용하지만 실제 JSON에서는 `false`, `true`로 표현됩니다.

> ✏️ **[보충]** 이 형식은 **Responses API** 기준입니다. 예전 **Chat Completions API**나 다른 자료에서는 `name`·`parameters`가 `"function": {...}` 안에 한 겹 더 들어가 있는 형식을 볼 수 있습니다.
> ```python
> # Chat Completions API 형식 (참고)
> {"type": "function", "function": {"name": "get_sales_change", "parameters": {...}}}
> ```
> 다른 자료의 코드를 가져올 때 형식이 맞지 않으면 오류가 나니 어느 API 기준인지 먼저 확인하세요.

### 2. 도구 이름과 설명 정의

Tool Schema에서 `name`과 `description`은 LLM이 적절한 도구를 선택하는 데 중요한 정보입니다.

예를 들어 다음 두 도구를 생각해 보겠습니다.

| 도구 이름 | 기능 |
| --- | --- |
| `get_sales_change` | 특정 상품군의 매출 증감률 계산 |
| `get_top_decrease_categories` | 매출 감소액이 큰 상품군 조회 |

사용자가 다음과 같이 질문했다면 어떨까요?

> 의류 매출은 얼마나 변했나요?

이 경우 특정 상품군의 매출 변화를 확인해야 하므로 `get_sales_change`가 적절할 수 있습니다.

반면 다음 질문에서는 다른 도구가 필요합니다.

> 매출 감소액이 가장 큰 상품군 2개를 알려주세요.

이 경우 감소액 순위가 필요하므로 `get_top_decrease_categories`가 적절할 수 있습니다.

따라서 도구 설명에는 단순한 기능명뿐 아니라 실제로 수행하는 작업을 명확하게 작성하는 것이 좋습니다.

**모호한 설명**

```python
"description": "매출을 분석합니다."
```

**구체적인 설명**

```python
"description": (
    "지정한 상품군의 지난주와 이번 주 매출을 비교하여 "
    "매출 증감액과 증감률을 계산합니다."
)
```

두 설명 모두 매출 관련 도구를 나타내지만, 두 번째 설명은 어떤 분석을 수행하는지 더 명확하게 전달합니다.

다만 설명이 길수록 항상 좋은 것은 아닙니다.

도구의 기능과 사용 조건을 정확하고 간결하게 표현하는 것이 중요합니다.

### 3. 매개변수의 이름과 데이터 타입

도구에는 하나 이상의 매개변수를 정의할 수 있습니다.

예를 들어 다음 함수를 생각해 보겠습니다.

```python
def get_sales_data(category: str, limit: int) -> dict:
    ...
```

이 함수에는 다음 두 매개변수가 존재합니다.

- `category`: 분석할 상품군
- `limit`: 조회할 결과 개수

Tool Schema에서는 매개변수마다 데이터 타입을 정의할 수 있습니다.

대표적인 타입은 다음과 같습니다.

| 타입 | 의미 | 값 예시 |
| --- | --- | --- |
| `string` | 문자열 | `"의류"` |
| `integer` | 정수 | `3` |
| `number` | 숫자 | `13.5` |
| `boolean` | 참·거짓 | `true` |
| `array` | 여러 값을 담는 배열 | `["의류", "전자제품"]` |
| `object` | 이름과 값으로 구성된 객체 | `{"category": "의류"}` |

예를 들어 다음과 같이 정의할 수 있습니다.

```python
"properties": {
    "category": {
        "type": "string",
        "description": "분석할 상품군 이름"
    },
    "limit": {
        "type": "integer",
        "description": "조회할 결과 개수"
    }
}
```

이렇게 하면 LLM에 `category`는 문자열이고, `limit`는 정수라는 정보를 전달할 수 있습니다.

다만 타입을 정의하는 것만으로 실제 업무에서 허용되는 값까지 모두 검증할 수 있는 것은 아닙니다.

예를 들어 `limit`에 10,000이라는 정수를 전달할 수 있더라도 실제 시스템에서는 최대 10개까지만 조회하도록 제한해야 할 수 있습니다.

따라서 데이터 타입과 업무상 허용 조건은 구분하여 검증하는 것이 중요합니다.

> ✏️ **[보충]** JSON Schema에는 숫자 범위를 정하는 `minimum` / `maximum`도 있습니다. OpenAI Structured Outputs 문서 기준으로 Strict Mode에서도 쓸 수 있으므로 Schema에 범위를 함께 적어 둘 수 있습니다.
> ```python
> "limit": {"type": "integer", "minimum": 1, "maximum": 10, "description": "조회할 결과 개수"}
> ```
> 그래도 이것은 LLM이 **만드는 값**을 제한하는 것일 뿐이므로, 아래 7번 코드처럼 Python에서 범위를 다시 확인하는 단계는 그대로 필요합니다.

### 4. Enum을 이용한 허용값 제한

상품군별 매출을 분석할 때 실제 데이터에는 다음 세 가지 상품군만 존재한다고 가정하겠습니다.

- 의류
- 전자제품
- 생활용품

이때 `category`를 단순히 문자열로 정의하면 다양한 문자열이 전달될 수 있습니다.

예를 들어 다음과 같은 값이 입력될 수 있습니다.

```json
{
  "category": "자동차"
}
```

하지만 실제 데이터에는 자동차 상품군이 없습니다.

이러한 경우 `enum`을 이용하여 허용값을 제한할 수 있습니다.

```python
"category": {
    "type": "string",
    "enum": [
        "의류",
        "전자제품",
        "생활용품"
    ],
    "description": "분석할 상품군"
}
```

이렇게 정의하면 LLM이 도구 호출 인수를 생성할 때 지정된 상품군 중 하나를 선택하도록 제한할 수 있습니다.

| 입력값 | 허용 여부 |
| --- | --- |
| 의류 | 허용 |
| 전자제품 | 허용 |
| 생활용품 | 허용 |
| 자동차 | 허용되지 않음 |

다만 Enum이 있다고 해서 실제 Python 함수의 입력 검증을 생략해서는 안 됩니다.

실제 데이터에 상품군이 존재하는지, 해당 데이터를 조회할 권한이 있는지 등은 애플리케이션에서 확인해야 합니다.

또한 사용자가 존재하지 않는 상품군을 요청했을 때 LLM이 임의로 가장 비슷한 상품군을 선택해 버리지 않도록 주의해야 합니다.

예를 들어 자동차 매출을 질문했는데 자동차 데이터가 없다면 다른 상품군으로 대체하여 계산하기보다 해당 데이터를 확인할 수 없다고 안내하는 것이 적절합니다.

> ✏️ **[보충 · 주의]** 이 문제는 `enum`과 `tool_choice="required"`를 **함께** 쓸 때 특히 잘 생깁니다. `required`는 "반드시 도구를 하나 호출하라"는 뜻이고 `enum`은 "세 값 중 하나만 고르라"는 뜻이라, "자동차 매출은?"이라고 물어도 모델은 세 상품군 중 하나를 골라 호출할 수밖에 없습니다. 이런 질문이 들어올 수 있다면 `tool_choice="auto"`로 모델이 "데이터 없음"이라고 답할 여지를 남기거나, 질문을 먼저 확인하는 단계를 두는 것이 좋습니다.

### 5. Required와 Strict Mode

Tool Schema에서는 필수 매개변수와 엄격한 구조 제약을 정의할 수 있습니다.

**① Required**

`required`는 도구 호출에 포함되어야 하는 매개변수를 지정합니다.

```python
"required": ["category"]
```

이 설정은 `category`가 반드시 전달되어야 한다는 의미입니다.

**② Strict Mode**

`strict=True`는 LLM이 반환하는 도구 호출 인수가 정의된 Schema를 따르도록 제한하는 설정입니다.

OpenAI의 Strict Mode에서는 주요하게 다음 조건을 만족해야 합니다.

1. `parameters`의 각 객체에 `additionalProperties: false`를 설정합니다.
2. `properties`에 정의된 모든 필드를 `required`에 포함합니다.

예를 들어 다음과 같이 구성할 수 있습니다.

```python
"parameters": {
    "type": "object",
    "properties": {
        "category": {
            "type": "string",
            "enum": ["의류", "전자제품", "생활용품"]
        }
    },
    "required": ["category"],
    "additionalProperties": False
},
"strict": True
```

Strict Mode에서는 모든 필드를 `required`에 포함해야 하지만, 특정 입력값이 없을 수 있는 상황도 표현할 수 있습니다.

예를 들어 `string`과 `null`을 함께 허용하면 해당 필드가 `null` 값을 가질 수 있습니다.

```python
"period": {
    "type": ["string", "null"],
    "description": "분석 기간. 지정하지 않은 경우 null"
}
```

이 경우 필드 자체는 전달하되 값으로 `null`을 사용할 수 있습니다.

다만 이러한 값도 실제 Python 함수에서 적절하게 처리해야 합니다.

**Strict Mode는 도구 호출 인수의 구조를 제한하는 기능이지, 실제 데이터 조회나 계산 결과의 정확성을 보장하는 기능은 아닙니다.**

> ✏️ **[보충]** JSON의 `null`은 `json.loads()`를 거치면 Python의 `None`이 됩니다. 그래서 함수 쪽에서는 `if period is None:`으로 "기간을 지정하지 않은 경우"를 처리하면 됩니다.

### 6. Tool Schema와 Python 함수의 일치 여부

Tool Schema는 LLM이 호출할 도구의 인터페이스를 설명합니다.

Python 함수는 실제 작업을 수행합니다.

따라서 두 부분의 정의가 일치해야 합니다.

예를 들어 다음과 같은 Python 함수가 있다고 가정하겠습니다.

```python
def get_sales_change(category: str) -> dict:
    ...
```

그런데 Tool Schema에서는 다음과 같이 매개변수를 정의했습니다.

```python
"properties": {
    "product": {
        "type": "string"
    }
}
```

이 경우 LLM은 `product`라는 매개변수를 반환할 수 있지만 실제 Python 함수는 `category`를 입력받습니다.

따라서 그대로 연결하면 매개변수 이름이 일치하지 않아 오류가 발생할 수 있습니다.

이를 정리하면 다음과 같습니다.

| 항목 | Tool Schema | Python 함수 |
| --- | --- | --- |
| 도구 이름 | `get_sales_change` | `get_sales_change()` |
| 매개변수 | `category` | `category` |
| 데이터 타입 | `string` | `str` |
| 허용값 | Enum으로 지정 가능 | 코드에서 별도로 검증 |

Tool Schema와 Python 함수의 입력 구조가 다르면 도구 호출 오류가 발생할 수 있습니다.

따라서 도구를 수정할 때는 Schema와 실제 함수가 일치하도록 함께 관리해야 합니다.

> 🖼️ (원본 교안 이미지: Tool Schema와 Python 함수의 대응 관계. 노트에는 포함되지 않음)

> ✏️ **[보충]** 이름이 다르면 실제로 어떤 오류가 나는지 확인해 봤습니다. `get_sales_change(**{"product": "의류"})`처럼 넘기면 `TypeError: get_sales_change() got an unexpected keyword argument 'product'`가 납니다. 1장 2강에서 쓴 Agents SDK의 `@tool`처럼 **함수의 타입 힌트와 docstring을 읽어 Schema를 자동으로 만들어 주는** 도구를 쓰면 이런 불일치를 줄일 수 있습니다.

### 7. Python으로 여러 도구의 Tool Schema 정의하기

이번에는 서로 다른 매개변수를 사용하는 분석 도구 두 개를 작성하고, LLM이 질문에 따라 적절한 도구를 선택하도록 구성하겠습니다.

**실습 목표**

1. 매출 분석 Python 함수 두 개를 작성합니다.
2. 각 함수의 입력 매개변수에 맞는 Tool Schema를 정의합니다.
3. `string`, `integer`, `enum`, `required`, `strict`를 활용합니다.
4. LLM의 도구 호출 요청을 확인합니다.
5. 매개변수를 검증한 뒤 Python 함수를 실행합니다.
6. 도구 실행 결과를 LLM에 전달합니다.

**실행 환경 준비**

```bash
uv add openai python-dotenv
```

프로젝트 폴더의 `.env` 파일에 API 키를 설정합니다.

```
OPENAI_API_KEY=발급받은_API_키
```

**전체 실행 코드**

```python
import json

from dotenv import load_dotenv
from openai import OpenAI

# 1. API 키 불러오기
load_dotenv()
client = OpenAI()

# 2. 가상 매출 데이터
sales_data = {
    "의류": {"previous": 10000000, "current": 7000000},
    "전자제품": {"previous": 8000000, "current": 8500000},
    "생활용품": {"previous": 5000000, "current": 4500000}
}

# 3. 도구 A: 특정 상품군의 매출 변화
def get_sales_change(category: str) -> dict:
    values = sales_data[category]

    previous = values["previous"]
    current = values["current"]

    change = current - previous
    growth = change / previous * 100

    return {
        "category": category,
        "change": change,
        "growth_rate": round(growth, 2)
    }

# 4. 도구 B: 매출 감소 상품군 상위 N개
def get_top_decrease_categories(limit: int) -> dict:
    changes = []

    for category, values in sales_data.items():
        change = values["current"] - values["previous"]

        if change < 0:
            changes.append({
                "category": category,
                "change": change
            })

    changes.sort(key=lambda x: x["change"])

    return {"items": changes[:limit]}

# 5. Tool Schema 정의
tools = [
    {
        "type": "function",
        "name": "get_sales_change",
        "description": (
            "지정한 상품군의 지난주 대비 이번 주 "
            "매출 증감액과 증감률을 계산합니다."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "enum": list(sales_data.keys()),
                    "description": "분석할 상품군"
                }
            },
            "required": ["category"],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "get_top_decrease_categories",
        "description": (
            "매출 감소액이 큰 상품군을 "
            "지정한 개수만큼 조회합니다."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "limit": {
                    "type": "integer",
                    "description": "조회 개수. 1~3 사이의 정수"
                }
            },
            "required": ["limit"],
            "additionalProperties": False
        },
        "strict": True
    }
]

# 6. LLM이 요청한 함수의 매개변수 검증 및 실행
def execute_tool(name, arguments):
    if name == "get_sales_change":
        if set(arguments) != {"category"}:
            raise ValueError("category 매개변수가 필요합니다.")

        category = arguments["category"]

        if category not in sales_data:
            raise ValueError("존재하지 않는 상품군입니다.")

        return get_sales_change(category)

    if name == "get_top_decrease_categories":
        if set(arguments) != {"limit"}:
            raise ValueError("limit 매개변수가 필요합니다.")

        limit = arguments["limit"]

        if type(limit) is not int or not 1 <= limit <= 3:
            raise ValueError("limit는 1~3 사이의 정수여야 합니다.")

        return get_top_decrease_categories(limit)

    raise ValueError("허용되지 않은 도구입니다.")

# 7. 서로 다른 질문 준비
questions = [
    "의류 매출은 지난주보다 얼마나 변했나요?",
    "매출이 가장 많이 감소한 상품군 2개를 알려주세요."
]

# 8. 질문별 Tool Calling 수행
for question in questions:
    print("\n=== 사용자 질문 ===")
    print(question)

    first_response = client.responses.create(
        model="gpt-5.6-luna",
        instructions=(
            "질문에 필요한 분석 도구를 사용하세요. "
            "매출 수치를 추측하지 마세요."
        ),
        input=question,
        tools=tools,
        tool_choice="required",
        parallel_tool_calls=False
    )

    tool_outputs = []

    # 9. LLM의 도구 호출 요청 처리
    for call in first_response.output:
        if call.type != "function_call":
            continue

        print("\n도구 이름:", call.name)
        print("매개변수:", call.arguments)

        try:
            arguments = json.loads(call.arguments)
            result = execute_tool(call.name, arguments)

        except (ValueError, TypeError, KeyError) as e:
            result = {"error": str(e)}

        print("도구 실행 결과:", result)

        tool_outputs.append({
            "type": "function_call_output",
            "call_id": call.call_id,
            "output": json.dumps(result, ensure_ascii=False)
        })

    # 10. 도구 요청이 없는 경우 처리
    if not tool_outputs:
        print("도구 호출 요청이 없습니다.")
        continue

    # 11. 실행 결과를 LLM에 다시 전달
    final_response = client.responses.create(
        model="gpt-5.6-luna",
        previous_response_id=first_response.id,
        instructions=(
            "도구 실행 결과에 근거하여 답변하세요. "
            "오류가 반환되면 임의로 결과를 생성하지 마세요."
        ),
        input=tool_outputs
    )

    print("\n최종 답변:")
    print(final_response.output_text)
```

> 🖼️ (원본 교안 이미지: 위 코드의 실행 결과 화면. 노트에는 포함되지 않음)

> ✏️ **[실행 확인]** 1절 6번과 같은 방법(가짜 클라이언트, 실제 API 호출 없음)으로 실행했습니다. Python 쪽 출력은 아래와 같습니다.
> ```
> === 사용자 질문 ===
> 의류 매출은 지난주보다 얼마나 변했나요?
>
> 도구 이름: get_sales_change
> 매개변수: {"category": "의류"}
> 도구 실행 결과: {'category': '의류', 'change': -3000000, 'growth_rate': -30.0}
>
> === 사용자 질문 ===
> 매출이 가장 많이 감소한 상품군 2개를 알려주세요.
>
> 도구 이름: get_top_decrease_categories
> 매개변수: {"limit": 2}
> 도구 실행 결과: {'items': [{'category': '의류', 'change': -3000000}, {'category': '생활용품', 'change': -500000}]}
> ```
> `execute_tool()`에 잘못된 값을 직접 넣어 보니 `{"limit": "2"}`, `{"limit": 0}`, `{"limit": 100}`, `{"limit": True}`, `{"category": "자동차"}`, `{"product": "의류"}`가 모두 오류로 거부됐습니다. `True`가 걸러지는 이유는 `isinstance(True, int)`는 `True`이지만 `type(True) is int`는 `False`이기 때문입니다. (그래서 원문이 `isinstance` 대신 `type(...) is int`를 쓴 것)

**코드 설명**

**① 서로 다른 기능의 Python 함수 준비**

`get_sales_change()`는 상품군 이름을 입력받아 매출 변화를 계산합니다.

`get_top_decrease_categories()`는 정수를 입력받아 매출 감소액이 큰 상품군을 조회합니다.

**② 각 함수의 Tool Schema 정의**

두 함수는 입력 매개변수의 의미와 타입이 다르므로 각각의 Schema를 정의합니다.

**③ LLM의 도구 선택**

사용자 질문과 도구 설명을 바탕으로 LLM이 필요한 도구를 선택하도록 구성합니다.

**④ 매개변수 검증**

`execute_tool()`은 실제 함수 실행 전에 도구 이름과 입력값을 확인합니다.

예를 들어 다음과 같은 값은 거부합니다.

- 존재하지 않는 상품군
- 0이나 10처럼 허용 범위를 벗어난 조회 개수
- 문자열 `"2"`처럼 정수가 아닌 조회 개수
- 정의하지 않은 매개변수
- 허용하지 않은 도구 이름

**⑤ 실제 Python 함수 실행**

검증을 통과하면 해당 Python 함수를 실행합니다.

**⑥ 실행 결과 전달**

Python 함수의 반환값을 `function_call_output`으로 전달합니다.

**⑦ 최종 답변 생성**

LLM은 실제 계산 결과를 활용하여 사용자 질문에 답변합니다.

이번 예제에서는 `tool_choice="required"`를 사용하여 도구 호출을 요청하도록 했습니다.

또한 `parallel_tool_calls=False`를 설정하여 한 번의 LLM 응답에서 여러 도구를 병렬로 호출하지 않도록 구성했습니다.

**이번 실습에서 가장 중요한 점은 Tool Schema와 Python 함수의 입력 구조를 일치시키고, 도구를 실제로 실행하기 전에 매개변수를 검증한다는 것입니다.**

> ✏️ **[보충]** `execute_tool()`은 문제가 있으면 `raise ValueError(...)`로 예외를 던지고, 호출하는 쪽의 `try`/`except`가 이를 잡아 `{"error": ...}` 딕셔너리로 바꿔 LLM에 전달합니다. 오류를 프로그램 중단으로 끝내지 않고 **결과로 돌려주기** 때문에, LLM이 "조회할 수 없다"고 답하거나 값을 고쳐 다시 요청할 수 있습니다. 참고로 `json.loads()`가 실패할 때 나는 `json.JSONDecodeError`도 `ValueError`의 하위 클래스라 같은 `except`에서 잡힙니다.

### 8. Schema 검증과 실제 실행 검증의 차이

Tool Schema에서 `strict=True`를 사용하더라도 모든 문제가 해결되는 것은 아닙니다.

예를 들어 다음과 같은 차이가 있습니다.

| 검증 구분 | 확인 내용 | 예시 |
| --- | --- | --- |
| Schema 검증 | 데이터 구조와 타입 | `limit`가 정수인가? |
| 허용값 검증 | 업무상 허용된 값 | `limit`가 1~3인가? |
| 권한 검증 | 도구 실행이 허용되는가? | 해당 사용자가 매출 데이터에 접근 가능한가? |
| 데이터 검증 | 분석에 필요한 데이터가 정상인가? | 매출 데이터가 존재하는가? |
| 결과 검증 | 계산 결과가 올바른가? | 증감률의 계산값과 방향이 맞는가? |

Schema는 도구 호출 인수의 구조를 정의합니다.

반면 실제 Python 함수에서는 데이터 존재 여부와 업무 조건 등을 확인해야 합니다.

특히 사용자 권한이나 외부 데이터 접근 여부는 Schema만으로 검증할 수 없습니다.

또한 `strict=True`는 LLM의 도구 호출 인수가 지원되는 Schema를 따르도록 하는 기능이지, 실제 Python 함수를 자동으로 실행하는 기능은 아닙니다.

따라서 **Tool Schema와 실제 도구 실행의 검증은 서로 보완적인 역할**을 합니다.

> 🖼️ (원본 교안 이미지: Schema 검증과 실제 실행 검증의 범위 비교. 노트에는 포함되지 않음)

### 9. 여러 도구를 정의할 때 고려할 사항

AI Agent에서는 여러 도구를 제공할 수 있습니다.

예를 들어 데이터 분석 Agent에 다음과 같은 도구를 제공할 수 있습니다.

| 도구 | 기능 |
| --- | --- |
| `get_sales_data()` | 매출 데이터 조회 |
| `get_inventory_data()` | 재고 데이터 조회 |
| `calculate_growth()` | 매출 증감률 계산 |
| `analyze_categories()` | 상품군별 변화 분석 |
| `check_missing_values()` | 결측치 확인 |

도구를 설계할 때는 다음 사항을 확인하는 것이 좋습니다.

**① 도구별 역할 구분**

서로 다른 도구가 동일한 작업을 중복해서 수행하지 않는지 확인합니다.

**② 입력 매개변수 최소화**

도구 실행에 필요하지 않은 매개변수를 LLM에 요구하지 않습니다.

예를 들어 전체 매출을 계산하는 도구라면 상품군 입력이 필요하지 않을 수 있습니다.

**③ 매개변수의 의미 명확화**

`value`, `data`처럼 의미가 모호한 이름보다 `category`, `limit`, `period`처럼 역할이 명확한 이름을 사용하는 것이 좋습니다.

**④ 실행 가능한 도구 제한**

LLM이 요청한 이름을 그대로 실행하는 것이 아니라 애플리케이션에서 허용한 함수만 실행하도록 제한합니다.

**⑤ 오류 결과의 의미 구분**

존재하지 않는 데이터, 잘못된 매개변수, 일시적인 API 오류 등을 구분하여 처리합니다.

실제 도구가 많아질수록 이름과 설명이 비슷한 함수 사이에서 잘못된 선택이 발생할 수도 있습니다.

따라서 처음부터 많은 도구를 제공하기보다 **업무에 필요한 도구를 명확하게 정의하고 단계적으로 확장하는 것**이 적절합니다.

### 10. Tool Schema 설계 결과 확인

Tool Schema를 정의한 뒤에는 다음 사항을 확인할 수 있습니다.

| 확인 항목 | 주요 질문 |
| --- | --- |
| 이름 | 도구의 기능을 이해할 수 있는 이름인가? |
| 설명 | 어떤 상황에서 사용할 도구인지 명확한가? |
| 매개변수 | 필요한 입력값만 포함되어 있는가? |
| 데이터 타입 | 문자열·정수 등의 타입이 올바른가? |
| 허용값 | Enum 등으로 제한할 수 있는가? |
| Strict Mode | 정의한 Schema가 엄격한 구조 제약을 충족하는가? |
| 함수 일치 | Python 함수의 매개변수와 일치하는가? |
| 실행 검증 | 잘못된 입력이나 권한 없는 호출을 거부하는가? |

특히 Tool Schema는 LLM에 도구의 사용 방법을 전달하는 역할을 합니다.

반면 Python 함수는 실제 작업을 수행하고 결과를 반환합니다.

따라서 두 부분을 구분하여 설계해야 합니다.

**Tool Schema 설계의 핵심은 LLM이 도구의 역할과 필요한 입력값을 정확하게 이해하도록 정의하고, 실제 실행 단계에서는 허용된 매개변수와 업무 조건을 별도로 검증하는 것입니다.**

---

### 연습문제 2. Tool Schema의 구성 요소와 매개변수 정의

다음 문제를 통해 Tool Schema의 구성 요소와 매개변수 정의 방법을 확인해 보겠습니다.

#### 문제 1. Tool Schema 구성 요소

다음과 같은 Tool Schema가 있습니다.

```python
tool_schema = {
    "type": "function",
    "name": "get_sales_change",
    "description": "상품군별 매출 증감률을 계산합니다.",
    "parameters": {
        "type": "object",
        "properties": {
            "category": {
                "type": "string",
                "enum": ["의류", "전자제품", "생활용품"]
            }
        },
        "required": ["category"],
        "additionalProperties": False
    },
    "strict": True
}
```

1. `name`과 `description`은 각각 어떤 역할을 하나요?
2. `properties`와 `required`는 각각 어떤 정보를 정의하나요?
3. `enum`을 사용하면 어떤 장점이 있나요?
4. `strict=True`를 설정하면 실제 Python 함수가 자동으로 실행되나요?

#### 문제 2. 매개변수 정의와 오류 확인

매출 감소가 큰 상품군을 조회하는 다음 함수가 있습니다.

```python
def get_top_decrease_categories(limit: int):
    ...
```

LLM은 다음과 같은 도구 호출을 요청했습니다.

**호출 A**

```json
{"limit": 2}
```

**호출 B**

```json
{"limit": "2"}
```

**호출 C**

```json
{"limit": 100}
```

실제 시스템에서는 1~3개의 상품군만 조회하도록 설정했습니다.

1. 세 요청 중 데이터 타입이 올바른 요청은 무엇인가요?
2. 업무상 허용 범위를 벗어난 요청은 무엇인가요?
3. Tool Schema에서 `limit`의 데이터 타입을 어떻게 정의해야 하나요?
4. Python 함수에서도 매개변수를 검증해야 하는 이유는 무엇인가요?

#### 문제 3. 도구 설계와 선택

데이터 분석 Agent에 다음 도구를 제공하려고 합니다.

| 도구 | 기능 |
| --- | --- |
| `get_sales_change` | 특정 상품군의 매출 변화 계산 |
| `get_top_decrease_categories` | 매출 감소가 큰 상품군 조회 |
| `get_inventory_status` | 상품군의 재고 현황 조회 |

다음 사용자 요청을 확인해 보겠습니다.

**요청 A**

> 의류 매출이 지난주보다 얼마나 감소했나요?

**요청 B**

> 매출 감소액이 가장 큰 상품군 3개를 알려주세요.

**요청 C**

> 의류 상품군의 재고 현황을 알려주세요.

1. 요청 A에 적절한 도구는 무엇인가요?
2. 요청 B에 적절한 도구는 무엇인가요?
3. 요청 C에 적절한 도구는 무엇인가요?
4. 각 도구의 `description`을 구체적으로 작성해야 하는 이유는 무엇인가요?
5. LLM이 존재하지 않는 도구 이름을 반환했다면 어떻게 처리해야 하나요?

<details>
<summary><b>예시 답안 (클릭해서 펼치기)</b></summary>

**1. Tool Schema 구성 요소**

1. `name`은 도구를 식별하는 이름이고, `description`은 도구가 수행하는 작업과 사용 목적을 설명합니다.
2. `properties`는 입력 매개변수의 이름과 타입 등을 정의하고, `required`는 반드시 전달해야 하는 매개변수를 지정합니다.
3. 매개변수가 가질 수 있는 값을 제한하여 허용되지 않은 값이 생성되는 것을 줄일 수 있습니다.
4. 아닙니다. Strict Mode는 도구 호출 인수의 구조를 제한하는 기능이며, 실제 Python 함수는 애플리케이션에서 실행해야 합니다.

**2. 매개변수 정의와 오류 확인**

1. 호출 A와 C의 `limit`는 정수이므로 데이터 타입이 올바릅니다.
2. 호출 C는 100개를 요청했으므로 허용 범위인 1~3을 벗어납니다. 호출 B는 문자열이므로 타입이 올바르지 않습니다.
3. `{"type": "integer"}`로 정의할 수 있습니다.
4. 데이터 타입이 올바르더라도 허용 범위를 벗어날 수 있고, 실제 업무 조건이나 권한을 별도로 확인해야 하기 때문입니다.

> ✏️ **[보충]** Schema에 `"type": "integer"`와 `strict: True`를 설정했다면 호출 B 같은 문자열은 모델이 만들지 않도록 제한됩니다. 그래도 Python 쪽 `type(limit) is not int` 검사는 그대로 두는 것이 좋습니다. Schema를 바꾸다 실수하거나 다른 경로로 값이 들어와도 걸러 낼 수 있기 때문입니다.

**3. 도구 설계와 선택**

1. `get_sales_change`가 적절합니다.
2. `get_top_decrease_categories`가 적절합니다.
3. `get_inventory_status`가 적절합니다.
4. LLM이 사용자 요청과 도구 기능을 비교하여 적절한 도구를 선택하는 데 도움이 되기 때문입니다.
5. 애플리케이션에서 허용된 도구인지 확인하고, 존재하지 않는 도구라면 실제 함수를 실행하지 않고 오류로 처리해야 합니다.

> ✏️ **[보충]** 요청 B는 "3개"를 물었지만, 실습 데이터에서 매출이 줄어든 상품군은 의류(-300만 원)와 생활용품(-50만 원) **2개뿐**입니다. 2절 7번의 `get_top_decrease_categories(3)`을 실행해 보면 실제로 2개만 돌아옵니다. 이럴 때 최종 답변에서 "감소한 상품군은 2개뿐"이라고 알려 주어야 하고, 증가한 전자제품을 끼워 넣어 3개를 채우면 안 됩니다.

</details>

---

## 3. 도구 호출 결과를 활용한 LLM의 후속 처리

이커머스 기업에서 매출 분석 업무를 자동화하는 AI Agent를 개발하고 있습니다.

앞선 1~2절에서는 LLM이 Python 함수의 실행을 요청하고, 함수 실행 결과를 다시 LLM에 전달하는 Tool Calling 과정을 구현했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는" → "앞선 1~2절에서는" (같은 강의의 1~2절 내용이므로)

이번에는 **하나의 도구를 실행한 뒤 그 결과를 바탕으로 다른 도구를 추가로 호출하는 과정**을 살펴보겠습니다.

사용자가 다음과 같이 질문했다고 가정하겠습니다.

**사용자 질문**

> 매출 감소액이 가장 큰 상품군을 찾고, 해당 상품군의 재고가 부족한지도 확인해 주세요.

매출 데이터는 다음과 같습니다.

| 상품군 | 지난주 매출 | 이번 주 매출 | 증감액 |
| --- | --- | --- | --- |
| 의류 | 1,000만 원 | 700만 원 | -300만 원 |
| 전자제품 | 800만 원 | 850만 원 | +50만 원 |
| 생활용품 | 500만 원 | 450만 원 | -50만 원 |

재고 데이터는 다음과 같습니다.

| 상품군 | 현재 재고 수량 | 관리 기준 수량 |
| --- | --- | --- |
| 의류 | 12개 | 20개 |
| 전자제품 | 110개 | 50개 |
| 생활용품 | 35개 | 30개 |

*위 데이터는 실습을 위한 가상의 값입니다. 관리 기준 수량은 재고 상태를 판단하기 위해 임의로 설정한 값입니다.*

이 질문에 답변하려면 다음 두 작업을 순서대로 수행해야 합니다.

**1단계. 매출 분석**

상품군별 매출 증감액을 계산하여 가장 많이 감소한 상품군을 찾습니다.

분석 결과, 의류 상품군의 매출이 300만 원 감소하여 감소액이 가장 큽니다.

**2단계. 재고 확인**

1단계에서 찾은 `의류`를 입력값으로 사용하여 재고 조회 도구를 호출합니다.

의류의 현재 재고는 12개이며, 관리 기준 수량 20개보다 8개 적습니다.

**최종 답변 예시**

> 지난주 대비 매출 감소액이 가장 큰 상품군은 의류로, 매출이 300만 원 감소했습니다.
>
> 의류의 현재 재고는 12개로 관리 기준인 20개보다 8개 적어 기준 이하 상태입니다.
>
> 다만 재고가 부족하다는 사실만으로 매출 감소의 원인이 재고 부족이라고 단정할 수는 없습니다.

이때 AI Agent는 다음과 같이 동작할 수 있습니다.

**처리 흐름**

```text
사용자 질문
    ↓
LLM: 매출 분석 도구 선택
    ↓
Python: 상품군별 매출 분석
    ↓
결과: 의류 매출 -300만 원
    ↓
LLM: 의류 재고 조회 필요 판단
    ↓
Python: 의류 재고 조회
    ↓
결과: 12개 / 관리 기준 20개
    ↓
LLM: 최종 답변 생성
```

여기서 중요한 점은 두 번째 도구 호출에 필요한 상품군이 **첫 번째 도구의 실행 결과를 통해 결정된다**는 것입니다.

이처럼 LLM이 도구 실행 결과를 확인한 뒤 추가적인 도구 호출이나 최종 답변을 결정하도록 구성할 수 있습니다.

**핵심 개념**

- **후속 도구 호출(Follow-up Tool Call):** 이전 도구 실행 결과를 바탕으로 추가 도구의 실행을 요청하는 과정
- **Agent Loop:** LLM의 도구 선택·실행·결과 확인·후속 판단을 반복하는 구조
- **도구 결과 전달(Tool Result Feedback):** 실제 함수의 반환값을 LLM에 다시 전달하는 과정
- **실행 상태(State):** 이전 도구의 결과와 현재 작업 진행 상황을 관리하는 정보
- **종료 조건(Stop Condition):** 최종 답변 생성, 오류, 최대 실행 횟수 등의 이유로 반복 작업을 종료하는 기준

### 1. Tool Calling의 단일 실행과 반복 실행

앞선 1~2절에서는 하나의 도구를 호출하고 결과를 받아 최종 답변을 생성했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 섹션에서는" → "앞선 1~2절에서는"

**단일 Tool Calling**

`사용자 질문 → LLM → 도구 호출 → 함수 실행 → 결과 전달 → 최종 답변`

예를 들어 다음 질문에서는 도구 호출 한 번으로 필요한 정보를 얻을 수 있습니다.

> 의류 매출은 지난주 대비 얼마나 변했나요?

`get_sales_change(category="의류")`를 실행한 결과를 LLM에 전달하면 답변을 생성할 수 있습니다.

하지만 다음 질문은 어떨까요?

> 매출 감소액이 가장 큰 상품군을 확인하고, 해당 상품군의 재고 상태도 알려주세요.

이 질문에서는 먼저 매출 감소가 가장 큰 상품군을 알아야 재고 조회 대상을 결정할 수 있습니다.

따라서 다음과 같이 여러 도구를 연결할 수 있습니다.

**반복 Tool Calling**

`사용자 질문 → 매출 분석 도구 호출 → 결과 확인 → 재고 조회 도구 호출 → 결과 확인 → 최종 답변`

| 구분 | 단일 Tool Calling | 반복 Tool Calling |
| --- | --- | --- |
| 도구 호출 | 한 번의 호출로 처리 가능 | 여러 차례 호출 가능 |
| 후속 작업 | 추가 도구가 불필요할 수 있음 | 이전 결과를 이용하여 결정 |
| 결과 활용 | 최종 답변 생성 | 후속 도구 선택 및 최종 답변 |
| 활용 예시 | 특정 상품군 증감률 계산 | 매출 감소 상품군 확인 후 재고 분석 |

반복 Tool Calling에서는 **도구를 몇 번 호출하는지보다, 이전 결과를 다음 작업에 어떻게 활용하는지**가 중요합니다.

### 2. Agent Loop의 기본 구조

Agent Loop는 LLM이 도구 호출과 결과 확인, 후속 판단을 반복하는 구조입니다.

일반적으로 다음과 같이 동작합니다.

1. 사용자 질문과 사용 가능한 도구를 LLM에 전달합니다.
2. LLM이 도구 호출이 필요한지 판단합니다.
3. 도구 호출 요청이 있다면 애플리케이션이 실제 함수를 실행합니다.
4. 실행 결과를 LLM에 전달합니다.
5. LLM이 추가 도구 호출 또는 최종 답변을 선택합니다.
6. 최종 답변이 생성되거나 종료 조건에 도달할 때까지 반복합니다.

**기본 흐름**

```text
사용자 질문
    ↓
LLM 응답
    ↓
도구 호출 요청이 있는가?
    ├── 아니요
    │     ↓
    │  최종 답변 확인
    │     ↓
    │    종료
    │
    └── 예
          ↓
       도구 이름·매개변수 확인
          ↓
       Python 함수 실행
          ↓
       도구 결과를 LLM에 전달
          ↓
       다음 LLM 응답 확인
```

이 과정을 Python에서는 `for`나 `while` 같은 반복문으로 구현할 수 있습니다.

다만 반복문을 사용한다고 해서 그 자체로 Agent가 되는 것은 아닙니다.

핵심은 **LLM이 도구 실행 결과를 확인하고 다음에 어떤 도구를 사용할지 또는 답변을 종료할지 결정한다는 점**입니다.

### 3. 이전 도구 실행 결과를 후속 도구에 활용하기

여러 도구를 연결하려면 앞선 도구에서 반환한 결과를 다음 도구에서 활용할 수 있어야 합니다.

예를 들어 다음 두 도구를 제공한다고 가정하겠습니다.

| 도구 | 기능 | 입력 |
| --- | --- | --- |
| `get_largest_decrease()` | 매출 감소액이 가장 큰 상품군 조회 | 없음 |
| `get_inventory_status()` | 특정 상품군의 재고 현황 조회 | 상품군 이름 |

첫 번째 도구를 호출하면 다음과 같은 결과를 받을 수 있습니다.

**매출 분석 결과**

```json
{
  "category": "의류",
  "change": -3000000
}
```

> ✏️ **[보충 · 형식 차이]** 6번 코드의 `get_largest_decrease()`는 실제로 `{"status": "success", "category": "의류", "change": -3000000}`처럼 **`status` 항목이 하나 더** 붙은 결과를 돌려줍니다. (직접 실행해 확인함) 위 예시는 설명을 위해 줄인 것입니다. `status`는 7번에서 다루는 "감소한 상품군이 없음(`no_decrease`)"과 정상 결과(`success`)를 구분하는 데 쓰입니다.

이 결과를 LLM에 전달하면 LLM은 두 번째 도구에 필요한 매개변수를 결정할 수 있습니다.

**후속 도구 호출 요청**

```json
{
  "name": "get_inventory_status",
  "arguments": {
    "category": "의류"
  }
}
```

두 번째 도구에서는 실제 재고 정보를 반환합니다.

```json
{
  "category": "의류",
  "current_stock": 12,
  "minimum_stock": 20,
  "below_minimum": true
}
```

이렇게 하면 두 도구의 결과를 바탕으로 최종 답변을 생성할 수 있습니다.

여기서 중요한 점은 `category="의류"`라는 값이 사용자 질문에 직접 포함되어 있지 않았다는 것입니다.

**첫 번째 도구 실행 결과로 확인한 상품군을 두 번째 도구의 매개변수로 활용**했습니다.

> 🖼️ (원본 교안 이미지: 첫 번째 도구 결과가 두 번째 도구의 입력이 되는 흐름. 노트에는 포함되지 않음)

이러한 작업은 여러 도구를 순차적으로 연결하는 데이터 분석 Agent의 대표적인 활용 방식입니다.

### 4. LLM이 다음 작업을 결정하는 방법

앞선 1~2절에서는 `tool_choice="required"`를 사용하여 LLM이 도구 호출을 요청하도록 구성했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는" → "앞선 1~2절에서는"

하지만 모든 응답에서 도구 호출을 강제하면 필요한 정보를 이미 확보한 뒤에도 불필요한 도구를 호출할 수 있습니다.

따라서 반복적인 작업에서는 LLM이 도구 사용 여부를 선택할 수 있도록 구성할 수 있습니다.

| 설정 | 의미 | 활용 상황 |
| --- | --- | --- |
| `tool_choice="auto"` | 모델이 도구 호출 또는 답변 생성을 선택 | 일반적인 Agent Loop |
| `tool_choice="required"` | 도구 호출을 최소 한 번 요청 | 도구를 반드시 사용해야 하는 단계 |
| 특정 도구 지정 | 지정한 도구 호출을 요청 | 실행 도구가 확정된 단계 |

> ✏️ **[보충]** "특정 도구 지정"은 Responses API에서 아래처럼 씁니다. (`openai` 3.69.1의 타입 정의로 형식 확인)
> ```python
> tool_choice={"type": "function", "name": "get_largest_decrease"}
> ```
> 이 밖에 `tool_choice="none"`을 주면 도구를 쓰지 않고 답변만 생성합니다.

예를 들어 첫 번째 요청에서는 실제 매출 데이터 조회를 반드시 수행하도록 할 수 있습니다.

이후에는 LLM이 도구 결과를 확인하고 재고 조회를 추가로 수행할지 판단하도록 구성할 수 있습니다.

다만 사용자가 반드시 확인해 달라고 요청한 사항을 누락하지 않도록 지시사항과 실행 결과 검증이 필요합니다.

또한 `tool_choice="auto"`를 사용한다고 해서 LLM이 항상 올바른 도구를 선택하거나 적절한 시점에 종료하는 것은 아닙니다.

따라서 실제 시스템에서는 최대 호출 횟수와 실행 제한 등을 함께 설정해야 합니다.

### 5. 도구 실행 결과의 상태 관리

여러 도구를 연결하면 이전 작업의 결과와 현재 진행 상황을 관리할 필요가 있습니다.

예를 들어 다음과 같은 정보를 생각해 볼 수 있습니다.

| 상태 항목 | 내용 |
| --- | --- |
| 사용자 질문 | 매출 감소 상품군과 재고 확인 |
| 첫 번째 도구 | `get_largest_decrease` |
| 첫 번째 결과 | 의류 매출 -300만 원 |
| 두 번째 도구 | `get_inventory_status` |
| 두 번째 결과 | 재고 12개, 기준 20개 |
| 작업 상태 | 두 도구 실행 완료 |

이러한 정보는 API의 대화 문맥뿐 아니라 Python 변수나 별도의 실행 기록으로 관리할 수 있습니다.

특히 OpenAI Responses API에서는 `previous_response_id`를 이용하여 이전 응답의 문맥을 이어갈 수 있습니다.

예를 들어 다음과 같은 구조입니다.

```python
response = client.responses.create(
    model="gpt-5.6-luna",
    previous_response_id=previous_response_id,
    instructions=instructions,
    input=tool_outputs,
    tools=tools,
    tool_choice="auto",
    parallel_tool_calls=False
)
```

이때 `previous_response_id`에는 이전 API 응답의 실제 ID가 들어갑니다.

`tool_outputs`에는 해당 응답에서 요청한 도구들의 실행 결과를 포함합니다.

이러한 방식으로 LLM이 앞선 도구 호출과 반환 결과를 활용하여 후속 작업을 결정하도록 구성할 수 있습니다.

다만 **대화 문맥이 연결된다고 해서 애플리케이션의 실제 실행 상태나 데이터가 자동으로 검증되는 것은 아닙니다.**

따라서 중요한 중간 결과는 Python에서도 관리하고 검증할 필요가 있습니다.

> ✏️ **[보충]** `previous_response_id`를 쓰면 이전 대화가 OpenAI 서버에 저장되어 있어야 합니다. `responses.create()`의 `store` 기본값이 `True`라서 보통은 신경 쓰지 않아도 되지만, `store=False`로 호출했다면 이 방식을 쓸 수 없습니다. 그때는 이전 응답의 `output` 항목들과 `function_call_output`을 `input` 리스트에 직접 이어 붙여 보내는 방식을 씁니다.

### 6. Python으로 여러 도구를 순차적으로 호출하는 Agent 구현하기

이번에는 사용자가 매출 감소가 가장 큰 상품군을 질문하면, LLM이 매출 분석 도구를 호출하고 결과를 확인한 뒤 해당 상품군의 재고 조회 도구를 추가로 호출하도록 구성하겠습니다.

이번 실습은 앞선 두 절을 종합하는 예제입니다.

**실습 목표**

1. 서로 다른 분석 기능을 수행하는 Python 도구 두 개를 작성합니다.
2. 각 도구의 Tool Schema를 정의합니다.
3. LLM이 도구 호출을 요청하면 Python에서 실행합니다.
4. 도구 실행 결과를 다시 LLM에 전달합니다.
5. LLM이 후속 도구 호출 또는 최종 답변을 결정하도록 구성합니다.
6. 도구 실행 과정과 결과를 확인합니다.

**실행 환경 준비**

```bash
uv add openai python-dotenv
```

프로젝트 폴더에 `.env` 파일을 생성합니다.

```
OPENAI_API_KEY=발급받은_API_키
```

**전체 실행 코드**

```python
import json

from dotenv import load_dotenv
from openai import OpenAI

# 1. API 키 불러오기
load_dotenv()
client = OpenAI()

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

# 4. 도구 A: 매출 감소가 가장 큰 상품군
def get_largest_decrease():
    results = []

    for category, values in sales_data.items():
        change = (
            values["current"] - values["previous"]
        )

        if change < 0:
            results.append({
                "category": category,
                "change": change
            })

    if not results:
        return {
            "status": "no_decrease",
            "message": "매출이 감소한 상품군이 없습니다."
        }

    largest = min(
        results,
        key=lambda item: item["change"]
    )

    return {
        "status": "success",
        **largest
    }

# 5. 도구 B: 상품군별 재고 상태
def get_inventory_status(category):
    if category not in inventory_data:
        return {
            "error": "존재하지 않는 상품군입니다."
        }

    values = inventory_data[category]

    current = values["current_stock"]
    minimum = values["minimum_stock"]

    return {
        "category": category,
        "current_stock": current,
        "minimum_stock": minimum,
        "below_minimum": current < minimum
    }

# 6. Tool Schema 정의
tools = [
    {
        "type": "function",
        "name": "get_largest_decrease",
        "description": (
            "지난주 대비 매출 감소액이 가장 큰 "
            "상품군을 찾습니다. 먼저 이 도구를 사용하세요."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "get_inventory_status",
        "description": (
            "매출 분석으로 확인한 상품군의 "
            "현재 재고와 관리 기준 수량을 조회합니다."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "enum": list(inventory_data.keys()),
                    "description": "재고를 조회할 상품군"
                }
            },
            "required": ["category"],
            "additionalProperties": False
        },
        "strict": True
    }
]

# 7. Agent의 실행 규칙
instructions = """
당신은 데이터 분석 보조 Agent입니다.

1. 먼저 매출 감소가 가장 큰 상품군을 조회하세요.
2. 매출이 감소한 상품군이 있다면 해당 상품군의 재고를 조회하세요.
3. 매출이 감소한 상품군이 없다면 재고 조회를 수행하지 않고 해당 사실을 안내하세요.
4. 확인된 수치만 이용하여 답변하세요.
5. 재고 부족이 매출 감소의 원인이라고 단정하지 마세요.
6. 도구 실행에 실패하면 결과를 추측하지 마세요.
"""

question = (
    "매출 감소액이 가장 큰 상품군을 찾고, "
    "그 상품군의 재고가 부족한지도 확인해 주세요."
)

# 8. 반복 실행을 위한 설정
previous_response_id = None
selected_category = None

sales_checked = False
inventory_checked = False

max_rounds = 6

# 9. Agent Loop
for round_num in range(max_rounds):
    print(f"\n=== LLM 요청 {round_num + 1} ===")

    request = {
        "model": "gpt-5.6-luna",
        "instructions": instructions,
        "tools": tools,
        "parallel_tool_calls": False
    }

    if previous_response_id is None:
        request["input"] = question
        request["tool_choice"] = "required"
    else:
        request["input"] = tool_outputs
        request["previous_response_id"] = previous_response_id
        request["tool_choice"] = "auto"

    response = client.responses.create(**request)

    if response.status != "completed":
        raise RuntimeError(
            f"LLM 요청이 완료되지 않았습니다: {response.status}"
        )

    # 10. 도구 호출 요청 확인
    tool_calls = [
        item
        for item in response.output
        if item.type == "function_call"
    ]

    # 11. 도구 호출 요청이 없으면 최종 답변 확인
    if not tool_calls:
        if not response.output_text:
            raise RuntimeError(
                "도구 호출도 최종 답변도 없습니다."
            )

        if not sales_checked:
            raise RuntimeError(
                "매출 분석이 완료되지 않았습니다."
            )

        if selected_category is not None and not inventory_checked:
            raise RuntimeError(
                "필요한 재고 조회가 완료되지 않았습니다."
            )

        print("\n=== 최종 답변 ===")
        print(response.output_text)
        break

    # 12. 도구 실행 결과 목록
    tool_outputs = []

    for call in tool_calls:
        print("도구 이름:", call.name)
        print("매개변수:", call.arguments)

        try:
            arguments = json.loads(call.arguments)

            if call.name == "get_largest_decrease":
                if arguments != {}:
                    raise ValueError(
                        "이 도구에는 매개변수가 필요하지 않습니다."
                    )

                result = get_largest_decrease()

                sales_checked = True
                inventory_checked = False

                if result["status"] == "success":
                    selected_category = result["category"]
                else:
                    selected_category = None

            elif call.name == "get_inventory_status":
                if set(arguments) != {"category"}:
                    raise ValueError(
                        "category 매개변수가 필요합니다."
                    )

                category = arguments["category"]

                if category != selected_category:
                    raise ValueError(
                        "먼저 확인된 매출 감소 상품군만 "
                        "조회할 수 있습니다."
                    )

                result = get_inventory_status(category)

                if "error" not in result:
                    inventory_checked = True

            else:
                raise ValueError(
                    "허용되지 않은 도구입니다."
                )

        except (ValueError, TypeError, KeyError) as e:
            result = {
                "error": str(e)
            }

        print("도구 실행 결과:", result)

        # 13. 도구 결과를 API에 전달할 형식으로 구성
        tool_outputs.append({
            "type": "function_call_output",
            "call_id": call.call_id,
            "output": json.dumps(
                result,
                ensure_ascii=False
            )
        })

    # 14. 다음 요청을 위해 응답 ID 저장
    previous_response_id = response.id

else:
    print("\n최대 반복 횟수에 도달했습니다.")
    print("최종 답변을 생성하지 않고 작업을 종료합니다.")
```

> 🖼️ (원본 교안 이미지: 위 코드의 실행 결과 화면. 노트에는 포함되지 않음)

> ✏️ **[실행 확인]** 가짜 클라이언트(실제 API 호출 없음)가 "매출 분석 → 재고 조회 → 답변" 순서로 응답하도록 하고 실행했습니다. Python 쪽 출력은 아래와 같고, 3번째 요청에서 도구 호출이 없어 상태 확인(`sales_checked`, `inventory_checked`)을 통과한 뒤 최종 답변을 출력하고 반복문을 빠져나왔습니다.
> ```
> === LLM 요청 1 ===
> 도구 이름: get_largest_decrease
> 매개변수: {}
> 도구 실행 결과: {'status': 'success', 'category': '의류', 'change': -3000000}
>
> === LLM 요청 2 ===
> 도구 이름: get_inventory_status
> 매개변수: {"category": "의류"}
> 도구 실행 결과: {'category': '의류', 'current_stock': 12, 'minimum_stock': 20, 'below_minimum': True}
>
> === LLM 요청 3 ===
>
> === 최종 답변 ===
> (모델이 생성한 답변)
> ```

> ✏️ **[보충 · 문법]** 마지막의 `for ... else:`는 Python 문법으로, **`for` 반복문이 `break` 없이 끝까지 돌았을 때만** `else` 블록이 실행됩니다. 이 코드에서는 최종 답변을 받으면 `break`로 빠져나가므로 `else`가 실행되지 않고, 6번을 다 돌 때까지 답변이 없을 때만 "최대 반복 횟수에 도달했습니다."가 출력됩니다. `if ... else`와는 다른 뜻이니 헷갈리지 마세요.

**코드 설명**

**① 도구 두 개 정의**

`get_largest_decrease()`는 매출 감소액이 가장 큰 상품군을 찾습니다.

`get_inventory_status()`는 상품군 이름을 입력받아 재고 상태를 조회합니다.

**② Tool Schema 정의**

각 도구의 이름과 설명, 매개변수 구조를 정의합니다.

첫 번째 도구는 매개변수가 필요하지 않으므로 `properties`와 `required`를 비워 둡니다.

두 번째 도구는 `category` 매개변수를 필수로 받도록 설정합니다.

**③ LLM의 첫 번째 도구 호출**

첫 번째 요청에서는 `tool_choice="required"`를 사용하여 도구 호출을 요청합니다.

LLM은 지시사항에 따라 매출 분석 도구를 먼저 선택할 수 있습니다.

**④ 도구 실행 결과 확인**

Python이 실제 매출 감소액을 계산합니다.

실행 결과에서 `의류`가 확인되면 해당 정보를 `selected_category`에 저장합니다.

**⑤ 후속 도구 호출**

도구 실행 결과를 LLM에 전달합니다.

LLM은 매출 감소가 가장 큰 상품군이 의류라는 정보를 이용하여 재고 조회 도구를 요청할 수 있습니다.

**⑥ 매개변수 검증**

재고 조회 요청에 포함된 상품군이 첫 번째 도구로 확인한 상품군과 일치하는지 검증합니다.

일치하지 않으면 도구 실행을 거부합니다.

**⑦ 반복 실행**

`for` 반복문을 이용하여 LLM의 도구 호출 요청을 계속 확인합니다.

**⑧ 최종 답변 생성**

LLM이 더 이상 도구 호출을 요청하지 않고 최종 답변을 반환하면 필요한 작업이 모두 완료되었는지 확인합니다.

이를 위해 다음과 같은 실행 상태를 관리합니다.

- `sales_checked`: 매출 분석이 완료되었는지 나타냅니다.
- `selected_category`: 매출 분석을 통해 확인한 상품군을 저장합니다.
- `inventory_checked`: 해당 상품군의 재고 조회가 완료되었는지 나타냅니다.

매출이 감소한 상품군이 있다면 해당 상품군의 재고 조회까지 완료되어야 최종 답변을 출력합니다.

반면 매출이 감소한 상품군이 없다면 재고 조회 없이 최종 답변을 출력할 수 있습니다.

필요한 작업이 완료되지 않았다면 오류를 발생시키고 실행을 종료합니다.

이처럼 **LLM이 판단하는 종료 시점과 애플리케이션에서 정의한 작업 완료 조건을 함께 확인하는 것이 중요합니다.**

**⑨ 최대 반복 횟수 제한**

이번 예제에서는 `max_rounds = 6`으로 설정했습니다.

LLM이 불필요한 도구 호출을 반복하더라도 최대 요청 횟수에 도달하면 작업을 종료합니다.

이 값은 실습을 위한 임의의 제한이며, 실제 서비스에서는 업무의 복잡도와 비용을 고려하여 결정해야 합니다.

이번 코드에서는 LLM의 도구 선택과 Python의 실제 함수 실행이 분리되어 있습니다.

또한 **첫 번째 도구 실행 결과가 두 번째 도구의 입력값을 결정하는 구조**를 직접 확인할 수 있습니다.

> 🖼️ (원본 교안 이미지: Agent Loop의 요청·실행·상태 확인 흐름도. 노트에는 포함되지 않음)

### 7. 도구 실행 오류와 후속 처리

반복 Tool Calling에서는 첫 번째 도구에서 오류가 발생하면 이후 작업에도 영향을 줄 수 있습니다.

예를 들어 매출 데이터를 조회하지 못했다고 가정하겠습니다.

이때 재고를 조회할 상품군도 결정할 수 없습니다.

따라서 다음과 같은 상황을 구분해야 합니다.

| 상황 | 처리 방법 예시 |
| --- | --- |
| 매출 데이터 조회 실패 | 오류 확인 및 필요 시 제한된 재시도 |
| 매출 감소 상품군 없음 | 해당 사실을 안내하고 불필요한 재고 조회 생략 |
| 존재하지 않는 상품군 요청 | 도구 실행 거부 |
| 재고 데이터 없음 | 조회 불가 사실 안내 |
| 도구 실행 반복 | 최대 호출 횟수 도달 시 중단 |
| 계산 결과와 답변 불일치 | 최종 답변 검증 |

특히 다음 두 상황은 구분해야 합니다.

**정상적으로 데이터가 없는 경우**

> 매출이 감소한 상품군이 없습니다.

**데이터 조회 자체가 실패한 경우**

> 매출 데이터 조회에 실패하여 감소한 상품군을 확인할 수 없습니다.

두 상황은 서로 다른 의미를 가집니다.

따라서 Tool Result에서도 정상 결과와 실행 오류를 구분할 수 있도록 구성하는 것이 좋습니다.

> ✏️ **[보충]** 6번 코드가 바로 이렇게 구분합니다. "감소한 상품군 없음"은 `{"status": "no_decrease", "message": ...}`로 **정상 결과**이고, 실행 중 문제가 생기면 `{"error": ...}`로 **오류**를 돌려줍니다. 키 이름부터 다르기 때문에 LLM도, Python 코드(`"error" not in result`)도 둘을 헷갈리지 않습니다.

### 8. Tool Calling 과정에서 무엇을 검증해야 할까요?

여러 도구를 사용하는 Agent에서는 최종 답변뿐 아니라 도구 호출 과정도 확인해야 합니다.

예를 들어 다음과 같은 실행 기록을 만들 수 있습니다.

| 순서 | 도구 | 입력 | 결과 |
| --- | --- | --- | --- |
| 1 | `get_largest_decrease` | 없음 | 의류, -300만 원 |
| 2 | `get_inventory_status` | 의류 | 재고 12개, 기준 20개 |
| 3 | 최종 답변 | 도구 결과 | 매출·재고 요약 |

이 기록을 통해 다음 사항을 확인할 수 있습니다.

**① 도구 선택의 적절성**

사용자 요청에 필요한 도구를 호출했는가?

**② 호출 순서**

매출 감소 상품군을 확인한 뒤 해당 상품군의 재고를 조회했는가?

**③ 매개변수**

재고 조회 도구에 올바른 상품군을 전달했는가?

**④ 실제 실행 결과**

Python 함수가 정상적으로 실행되었고 올바른 값을 반환했는가?

**⑤ 결과 해석**

LLM이 매출 감소액과 재고 수량을 정확하게 설명했는가?

특히 **도구 호출이 정상적으로 이루어졌다는 이유만으로 최종 답변의 정확성이 보장되는 것은 아닙니다.**

예를 들어 재고가 관리 기준보다 낮다는 사실을 확인했다고 해서 재고 부족이 매출 감소의 실제 원인이라고 단정할 수는 없습니다.

따라서 계산된 사실과 추가적인 해석을 구분해야 합니다.

### 9. 반복 Tool Calling과 워크플로우의 차이

앞선 1장에서는 정해진 워크플로우와 AI Agent의 차이를 학습했습니다.

이번 예제에서도 Python 코드로 다음 작업을 고정할 수 있습니다.

```python
sales_result = get_largest_decrease()

if sales_result["status"] == "success":
    category = sales_result["category"]
    inventory_result = get_inventory_status(category)

    print(inventory_result)

else:
    print(sales_result["message"])
```

이 코드는 첫 번째 함수의 결과를 두 번째 함수에 전달하지만, 실행 순서는 개발자가 미리 지정했습니다.

따라서 **여러 도구를 순서대로 실행했다는 사실만으로 AI Agent가 되는 것은 아닙니다.**

반면 이번 실습에서는 다음과 같은 과정이 존재합니다.

1. 사용자 질문을 LLM에 전달합니다.
2. LLM이 도구 호출을 요청합니다.
3. Python이 해당 도구를 실행합니다.
4. 도구 결과를 LLM에 전달합니다.
5. LLM이 후속 도구 호출 또는 최종 답변을 결정합니다.

이처럼 LLM이 후속 작업을 결정하는 구조는 Agent의 기본적인 동작 방식에 해당합니다.

다만 이번 예제에서는 질문에 맞춰 먼저 매출 분석을 수행하도록 지시했으며, 후속 재고 조회도 첫 번째 결과에 따라 제한했습니다.

실제 Agent에서는 업무 목적에 따라 더 다양한 도구를 제공하고 후속 작업의 선택 범위를 확장할 수 있습니다.

### 10. Agent Loop 설계 시 고려할 사항

Tool Calling을 반복하는 구조를 만들 때는 다음 사항을 고려해야 합니다.

| 항목 | 확인할 내용 |
| --- | --- |
| 도구 선택 | 사용자 요청에 적절한 도구인가? |
| 매개변수 검증 | 입력값이 올바르고 허용된 값인가? |
| 도구 결과 | 정상 결과와 오류를 구분하는가? |
| 후속 작업 | 이전 결과를 올바르게 활용하는가? |
| 반복 제한 | 최대 도구 호출 횟수를 설정했는가? |
| 종료 조건 | 필요한 결과를 확보하면 종료하는가? |
| 결과 검증 | 도구 결과와 최종 답변이 일치하는가? |
| 실행 기록 | 어떤 도구를 어떤 순서로 사용했는지 확인할 수 있는가? |

Agent가 여러 도구를 사용할수록 실행 과정이 복잡해질 수 있습니다.

따라서 처음부터 많은 도구를 제공하기보다 적은 수의 도구로 기본적인 반복 실행을 구현한 뒤 확장하는 것이 좋습니다.

또한 중요한 작업에서는 LLM이 판단할 범위를 제한하고, 반드시 수행해야 하는 검증 단계는 Python이나 별도의 워크플로우에서 처리할 수 있습니다.

**Agent Loop의 핵심은 LLM이 이전 도구 실행 결과를 바탕으로 다음 작업을 판단하도록 구성하되, 실제 도구 실행과 입력 검증, 반복 및 종료 조건은 애플리케이션에서 관리하는 것입니다.**

> ✏️ **[보충]** 1장 2강 1절 7번의 Agents SDK 코드에서 쓴 `max_turns`가 이 절의 `max_rounds`와 같은 역할입니다. SDK는 이 반복문을 대신 돌려 주고, 횟수를 넘으면 `MaxTurnsExceeded` 예외를 냅니다.

---

### 연습문제 3. 후속 처리와 Agent Loop

다음 문제를 통해 도구 실행 결과를 활용한 후속 처리와 Agent Loop의 동작 원리를 확인해 보겠습니다.

#### 문제 1. 순차적인 Tool Calling

사용자가 다음과 같이 질문했습니다.

> 매출 감소액이 가장 큰 상품군을 찾고, 해당 상품군의 재고 상태를 확인해 주세요.

Agent에 다음 두 도구를 제공했습니다.

| 도구 | 기능 |
| --- | --- |
| `get_largest_decrease()` | 매출 감소액이 가장 큰 상품군 조회 |
| `get_inventory_status(category)` | 특정 상품군의 재고 조회 |

1. 어떤 도구를 먼저 호출해야 하나요?
2. 첫 번째 도구가 `{"category": "의류", "change": -3000000}`을 반환했다면 두 번째 도구에 어떤 매개변수를 전달해야 하나요?
3. 두 번째 도구의 실행 결과를 LLM에 다시 전달해야 하는 이유는 무엇인가요?
4. 첫 번째 도구에서 데이터 조회 오류가 발생했다면 어떻게 처리해야 하나요?

#### 문제 2. Agent Loop

다음은 Tool Calling의 실행 과정을 단순화한 것입니다.

```text
사용자 질문
    ↓
LLM 도구 선택
    ↓
Python 함수 실행
    ↓
도구 결과 전달
    ↓
LLM 후속 판단
    ↓
추가 도구 호출 또는 최종 답변
```

1. Agent Loop에서 반복되는 주요 과정은 무엇인가요?
2. `previous_response_id`는 어떤 역할을 하나요?
3. `tool_choice="auto"`는 어떤 의미인가요?
4. 도구 호출이 계속 반복되는 상황을 방지하려면 어떤 장치가 필요한가요?

#### 문제 3. 결과 검증과 오류 분석

다음과 같은 실행 결과가 있습니다.

**첫 번째 도구 결과**

```json
{
  "category": "의류",
  "change": -3000000
}
```

**두 번째 도구 결과**

```json
{
  "category": "의류",
  "current_stock": 12,
  "minimum_stock": 20,
  "below_minimum": true
}
```

그런데 LLM이 다음과 같이 답변했습니다.

> 의류 매출은 300만 원 증가했으며, 재고 부족이 매출 증가의 원인입니다.

1. 매출 변화에 관한 설명에는 어떤 오류가 있나요?
2. 재고와 매출 사이의 인과관계 설명에는 어떤 문제가 있나요?
3. 도구 호출 자체가 성공했다면 최종 답변도 정확하다고 할 수 있나요?
4. 이러한 오류를 검증하려면 어떤 정보를 비교해야 하나요?

<details>
<summary><b>예시 답안 (클릭해서 펼치기)</b></summary>

**1. 순차적인 Tool Calling**

1. 먼저 `get_largest_decrease()`를 호출하여 매출 감소액이 가장 큰 상품군을 확인해야 합니다.
2. 첫 번째 결과에서 확인한 `category="의류"`를 두 번째 도구에 전달해야 합니다.
3. LLM이 재고 조회의 실제 반환값을 확인하고 최종 답변에 반영하도록 하기 위해서입니다.
4. 매출 감소 상품군을 확인하지 못했으므로 재고 조회를 임의로 수행하지 않고 오류를 확인하거나 작업을 중단해야 합니다.

**2. Agent Loop**

1. LLM의 도구 호출 요청, Python 함수 실행, 실행 결과 전달, 후속 작업 판단의 과정을 반복합니다.
2. 이전 API 응답의 문맥을 이어서 LLM이 앞선 도구 호출과 실행 결과를 활용할 수 있도록 합니다.
3. LLM이 도구 호출이 필요한지 판단하여 도구 사용 또는 답변 생성을 선택할 수 있다는 의미입니다.
4. 최대 반복 횟수, 실행 시간 제한, 도구 호출 횟수 제한, 오류 발생 시 중단 조건 등을 설정할 수 있습니다.

**3. 결과 검증과 오류 분석**

1. 실제 매출은 300만 원 감소했지만 LLM은 증가했다고 설명했습니다. 매출 변화의 방향을 잘못 해석했습니다.
2. 재고가 관리 기준보다 낮다는 사실만으로 매출 변화의 원인이라고 확정할 수 없습니다. 추가적인 분석이 필요합니다.
3. 아닙니다. 도구가 정상 실행되더라도 LLM이 반환값을 잘못 해석하거나 근거 없는 설명을 생성할 수 있습니다.
4. 각 도구의 반환값과 최종 답변을 비교하고, 계산된 사실과 추정한 원인에 대한 설명을 구분하여 검증해야 합니다.

</details>

---

## 중요 개념 정리

| 개념 | 설명 |
| --- | --- |
| Tool Calling | LLM이 외부 도구 실행을 요청하고 그 결과를 활용하도록 연결하는 방식 |
| Tool Schema | LLM에 제공하는 도구의 이름·기능·매개변수 등의 명세 |
| Function Call | LLM이 함수 이름과 매개변수를 지정하여 반환하는 도구 호출 요청 |
| Arguments | 함수 실행에 필요한 매개변수 값 |
| Strict Mode | 도구 호출 인수가 정의된 Schema를 따르도록 제한하는 설정 |
| Tool Result | 실제 도구 실행 후 반환된 결과 |
| Call ID | 도구 호출 요청과 실행 결과를 연결하는 식별자 |
| `function_call_output` | 도구 실행 결과를 Responses API에 전달하는 입력 항목 |
| `previous_response_id` | 이전 API 응답의 문맥을 이어가기 위한 응답 식별자 |
| Agent Loop | 도구 선택·실행·결과 확인·후속 판단을 반복하는 구조 |
| 후속 도구 호출 | 이전 도구의 실행 결과를 바탕으로 추가 도구를 요청하는 과정 |
| 실행 상태(State) | 작업의 중간 결과와 진행 상황을 관리하는 정보 |
| 종료 조건 | 최종 답변 생성·오류·실행 제한 등으로 반복을 종료하는 기준 |
| 실행 기록 | 도구 이름·매개변수·결과·오류·실행 순서 등을 추적하는 정보 |

## 이번 강의 핵심 정리

1. Tool Calling은 LLM이 외부 도구와 상호작용하도록 구성하는 방법입니다.
2. LLM은 도구 이름과 매개변수를 반환하지만, 일반적인 Function Calling에서는 실제 Python 함수 실행을 애플리케이션이 담당합니다.
3. Tool Schema에는 도구의 이름·설명·매개변수 타입·필수 입력값 등의 정보를 정의합니다.
4. `enum`과 Strict Mode 등을 이용하여 LLM이 반환하는 매개변수의 구조와 허용값을 제한할 수 있습니다.
5. Tool Schema를 정의하더라도 실제 실행 단계에서 입력값과 권한, 데이터 상태를 별도로 검증해야 합니다.
6. Python 함수의 실행 결과는 `function_call_output`을 이용하여 LLM에 다시 전달할 수 있습니다.
7. `call_id`는 LLM의 도구 호출 요청과 해당 도구의 실행 결과를 연결합니다.
8. 여러 도구를 사용하는 경우에는 이전 도구의 실행 결과를 활용하여 후속 도구의 매개변수를 결정할 수 있습니다.
9. Agent Loop에서는 LLM이 도구 호출과 결과 확인, 후속 작업 판단을 반복하며 필요한 경우 최종 답변을 생성합니다.
10. 반복적인 Tool Calling에서는 **도구 선택 → 실제 실행 → 결과 전달 → 후속 판단 → 종료**의 흐름을 구성하고, 오류 처리와 실행 제한을 함께 설계해야 합니다.

---

## 질문 · 더 알아볼 것



---

## ✏️ 수정 내역

원문 내용에서 개념상 오류나 실행되지 않는 코드는 발견되지 않았습니다. 고친 것은 "앞선 강의" 같은 **지칭 표현**(실제로는 같은 강의의 앞 절을 가리키는 곳이 많았음)과, 3절 3번 예시 결과가 실제 함수 반환값과 **형식이 다른 부분**입니다. 나머지는 보충 설명입니다.

전체 코드 3개(1절 6번, 2절 7번, 3절 6번)는 `openai` 3.69.1(Python 3.14) 환경에서 실행했습니다. 단, 실제 API는 호출하지 않고(API 키·비용) **LLM 응답만 흉내 내는 가짜 클라이언트**로 바꿔 끼워, Python 쪽 흐름(도구 실행, 매개변수 검증, `call_id` 연결, 반복·종료 조건)과 숫자를 확인했습니다. 모델이 실제로 어떤 도구를 고르고 어떤 문장으로 답하는지는 확인하지 않았습니다.

| # | 위치 | 종류 | 원문 | 수정 / 추가 내용 |
| --- | --- | --- | --- | --- |
| 1 | 전체 | 형식 | Notion `<aside>`, 커스텀 이모지 `<img>`, 빈 박스(PDF·목차·사용 프로그램·실습 파일) | 태그 제거, 빈 박스 삭제, 학습 목표는 섹션으로 유지 |
| 2 | 전체 | 형식 | `image.png` 9곳 (이미지 자리) | 🖼️ 표시로 원본 이미지 자리만 남김 |
| 3 | 연습문제 1~3 | 형식 | Notion 토글 "예시 답안" | `<details>` 접기 블록으로 변환 (GitHub에서 클릭해 펼침) |
| 4 | 전체 | 형식 | 언어 표시 없는 코드 블록 | 내용에 맞게 `json` / `python` / `bash` / `text` 표시 추가 |
| 5 | 이번에 배울 것 | 표현 수정 | "앞선 강의에서는" | "앞선 1장에서는" |
| 6 | 1절 도입 | 표현 수정 | "앞선 강의에서는" | "앞선 1장 2강에서는" |
| 7 | 1절 2번 | 표현 수정 | "이번 섹션에서는" | "이번 절에서는" |
| 8 | 1절 3번 | 보충 | (없음) | 1장 2강 Agents SDK의 `Runner.run()`이 이 과정을 대신 해 준 것 |
| 9 | 1절 4번 | 표현 수정 | "다음 섹션에서" | "2절에서" |
| 10 | 1절 5번 | 보충 | (없음) | `output`은 문자열이라 `json.dumps()`, `ensure_ascii=False`의 뜻 |
| 11 | 1절 6번 | 보충 | (없음) | 이 프로젝트에 `openai`·`python-dotenv`가 이미 설치됨, `.env`는 `.gitignore`에 등록됨 |
| 12 | 1절 6번 | 실행 확인 | 실행 결과 이미지 | 가짜 클라이언트로 실행한 Python 쪽 출력 추가, 모델 이름 주의 |
| 13 | 1절 7번 ④ | 보충 | (없음) | `output`에는 `function_call` 외 항목도 섞일 수 있음 |
| 14 | 1절 7번 ⑤ | 보충 | (없음) | `call.arguments`는 JSON 문자열이라 `json.loads()` 필요 |
| 15 | 1절 7번 ⑦ | 보충 | (없음) | 두 번째 요청에 `tools`가 없는 이유, 3절에서는 매번 넘김 |
| 16 | 1절 9번 | 보충 | (없음) | 함수 이름 그대로 실행하는 나쁜 예(`globals()`, `eval`)와 허용 도구 딕셔너리 방식 |
| 17 | 1절 10번 | 표현 수정 | "이후 강의에서는 여러 도구를 정의하고 … API나 외부 데이터 소스를 연결" | "이어지는 2절에서는 여러 도구를 … 2강에서는 API …" |
| 18 | 2절 도입 | 표현 수정 | "앞선 강의에서는" | "앞선 1절에서는" |
| 19 | 2절 1번 | 보충 | (없음) | Responses API와 Chat Completions API의 Tool Schema 형식 차이 |
| 20 | 2절 3번 | 보충 | (없음) | `minimum` / `maximum`으로 숫자 범위 지정, 그래도 Python 검증 필요 |
| 21 | 2절 4번 | 보충 · 주의 | (없음) | `enum` + `tool_choice="required"`를 함께 쓰면 없는 상품군 질문에도 억지로 하나를 고르게 됨 |
| 22 | 2절 5번 | 보충 | (없음) | JSON `null` → Python `None` |
| 23 | 2절 6번 | 보충 | (없음) | 매개변수 이름이 다를 때 실제 `TypeError` 메시지, Schema 자동 생성 도구 |
| 24 | 2절 7번 | 실행 확인 | 실행 결과 이미지 | Python 쪽 출력 추가, 잘못된 입력 6가지가 모두 거부되는 것 확인, `type(...) is int`를 쓴 이유 |
| 25 | 2절 7번 | 보충 | (없음) | 예외를 `{"error": ...}` 결과로 바꿔 전달하는 이유, `JSONDecodeError`도 `ValueError` |
| 26 | 연습문제 2 | 보충 | (없음) | strict 모드라면 호출 B는 만들어지지 않지만 Python 검사는 유지 |
| 27 | 연습문제 2 | 보충 | (없음) | 요청 B "3개" → 실제로 감소한 상품군은 2개뿐 (직접 실행해 확인) |
| 28 | 3절 도입 | 표현 수정 | "앞선 강의에서는" | "앞선 1~2절에서는" |
| 29 | 3절 1번 | 표현 수정 | "앞선 섹션에서는" | "앞선 1~2절에서는" |
| 30 | 3절 3번 | 보충 · 형식 차이 | `{"category": "의류", "change": -3000000}` | 실제 함수는 `"status": "success"`가 더 붙어서 반환됨 (직접 확인) |
| 31 | 3절 4번 | 표현 수정 | "앞선 강의에서는" | "앞선 1~2절에서는" |
| 32 | 3절 4번 | 보충 | (없음) | 특정 도구 지정 문법 `{"type": "function", "name": ...}`, `tool_choice="none"` |
| 33 | 3절 5번 | 보충 | (없음) | `previous_response_id`는 서버 저장(`store`)이 필요, 아니면 `input`에 직접 이어 붙임 |
| 34 | 3절 6번 | 실행 확인 | 실행 결과 이미지 | 3회 요청 흐름과 Python 쪽 출력 추가 |
| 35 | 3절 6번 | 보충 · 문법 | (없음) | `for ... else`의 뜻 |
| 36 | 3절 7번 | 보충 | (없음) | `status: no_decrease`(정상)와 `error`(오류)를 키로 구분하는 방식 |
| 37 | 3절 10번 | 보충 | (없음) | Agents SDK의 `max_turns` / `MaxTurnsExceeded` |
