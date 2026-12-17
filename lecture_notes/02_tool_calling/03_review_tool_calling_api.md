# Tool Calling과 외부 API 연동

> 구분: 복습자료
>
> ✏️ 표시는 원문을 수정하거나 보충한 부분입니다. 전체 수정 내역은 문서 끝에 있습니다.

## 1. Tool Calling의 개념과 동작 원리

### 1-1. Tool Calling이란?

앞선 1장(AI Agent)에서는 LLM이 사용자의 요청에 따라 필요한 작업과 도구를 선택하도록 구성할 수 있다는 점을 학습했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 AI Agent 강의에서는" → "앞선 1장(AI Agent)에서는"

예를 들어 사용자가 다음과 같이 질문했다고 가정하겠습니다.

**"지난주 대비 이번 주 의류 매출은 얼마나 변했나요?"**

기업에서 관리하는 매출 데이터는 다음과 같습니다.

| 상품군 | 지난주 매출 | 이번 주 매출 |
| --- | --- | --- |
| 의류 | 1,000만 원 | 700만 원 |
| 전자제품 | 800만 원 | 850만 원 |
| 생활용품 | 500만 원 | 450만 원 |

의류 매출의 증감률은 다음과 같이 계산할 수 있습니다.

`(700 - 1,000) / 1,000 × 100 = -30%`

즉, 의류 매출은 지난주 대비 30% 감소했습니다.

이러한 계산은 Python 함수로 정확하게 수행할 수 있습니다.

LLM이 사용자 질문에 적절한 계산 함수를 선택하고 그 결과를 활용하도록 연결하는 방법이 Tool Calling입니다.

**Tool Calling은 LLM이 사용 가능한 도구의 실행을 요청하고, 실제 실행 결과를 LLM이 활용할 수 있도록 연결하는 방식입니다. 도구로는 Python 함수, 데이터베이스 조회 기능, 외부 API 등을 활용할 수 있습니다.**

### 1-2. Tool Calling의 전체 처리 과정

일반적인 Tool Calling은 다음과 같은 과정으로 수행됩니다.

```text
사용자 질문
    ↓
LLM에 질문과 도구 정보 전달
    ↓
LLM이 도구 이름과 매개변수 선택
    ↓
Python 프로그램이 요청 확인
    ↓
실제 Python 함수 실행
    ↓
도구 실행 결과를 LLM에 전달
    ↓
LLM이 최종 답변 생성
```

여기서 가장 중요한 점은 **LLM이 도구 사용을 요청하는 것과 Python 함수가 실제로 실행되는 것은 서로 다른 단계**라는 것입니다.

예를 들어 LLM이 요청한 도구 이름과 매개변수 정보를 이해하기 쉽게 표현하면 다음과 같습니다.

```json
{
  "name": "get_sales_change",
  "arguments": {
    "category": "의류"
  }
}
```

실제 API에서 반환하는 도구 호출 요청의 구조는 사용하는 API에 따라 다를 수 있습니다.

> ✏️ **[보충]** OpenAI Responses API에서는 `arguments`가 위처럼 객체가 아니라 **JSON 문자열**(`"{\"category\": \"의류\"}"`)로 옵니다. 그래서 6절 코드에서 `json.loads(call.arguments)`로 한 번 풀어서 사용합니다. (2강 2절 1번 보충과 같은 내용)

이는 `get_sales_change`라는 도구를 `category="의류"`라는 매개변수로 실행해 달라는 요청입니다.

아직 실제 매출 증감률이 계산된 것은 아닙니다.

Python 프로그램은 이 요청을 확인한 뒤 실제 함수를 실행합니다.

**Python 함수 실행 결과 예시**

```json
{
  "category": "의류",
  "previous_sales": 10000000,
  "current_sales": 7000000,
  "growth_rate": -30.0
}
```

이 결과를 다시 LLM에 전달하면 다음과 같은 답변을 생성할 수 있습니다.

"이번 주 의류 매출은 700만 원으로, 지난주 1,000만 원 대비 30% 감소했습니다."

### 1-3. LLM과 Python 프로그램의 역할

| 구성 요소 | 역할 | 예시 |
| --- | --- | --- |
| LLM | 사용자 요청 이해 | 의류 매출 변화를 질문했다고 판단 |
| LLM | 필요한 도구와 매개변수 선택 | `get_sales_change(category="의류")` |
| Python 프로그램 | 도구 요청 확인 및 실행 | 허용된 함수 실행 |
| Python 함수 | 실제 데이터 조회·계산 | 매출 증감률 -30% 계산 |
| LLM | 실행 결과 해석 | 매출 감소 내용을 자연어로 설명 |

실제 데이터 조회나 정확한 계산은 Python 등의 도구에 맡기고, LLM은 요청 이해와 작업 판단 및 결과 해석에 활용할 수 있습니다.

---

## 2. Tool Schema와 매개변수 정의

### 2-1. Tool Schema란?

LLM이 도구를 올바르게 사용하려면 어떤 도구가 존재하고, 각 도구에 어떤 값을 전달해야 하는지 알아야 합니다.

이러한 정보를 정의한 것이 **Tool Schema**입니다.

예를 들어 다음 Python 함수가 있다고 가정하겠습니다.

```python
def get_sales_change(category: str) -> dict:
    # 상품군의 매출 변화를 계산하는 함수
    ...
```

이 함수는 상품군 이름을 문자열로 전달받습니다.

하지만 Python 함수를 작성했다고 해서 LLM이 자동으로 해당 함수의 이름과 기능을 이해하는 것은 아닙니다.

따라서 LLM에 다음과 같은 도구 정보를 별도로 제공할 수 있습니다.

아래는 OpenAI Responses API에서 사용하는 Tool Schema의 예시입니다. 사용하는 LLM API나 프레임워크에 따라 도구 정보를 정의하는 형식은 달라질 수 있습니다.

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
                "enum": ["의류", "전자제품", "생활용품"],
                "description": "분석할 상품군"
            }
        },
        "required": ["category"],
        "additionalProperties": False
    },
    "strict": True
}
```

### 2-2. Tool Schema의 주요 구성 요소

| 항목 | 의미 |
| --- | --- |
| `type` | 도구의 유형 |
| `name` | LLM이 선택할 도구의 이름 |
| `description` | 도구의 기능과 사용 목적 |
| `parameters` | 도구의 입력 매개변수 구조 |
| `properties` | 매개변수별 이름·자료형·설명 |
| `required` | 필수로 전달해야 하는 매개변수 |
| `enum` | 허용되는 입력값 목록 |
| `additionalProperties` | 정의되지 않은 추가 속성의 허용 여부 |
| `strict` | 지원되는 Schema 조건에 맞춰 도구 호출 인수를 생성하도록 제한하는 설정 |

여기서 `strict=True`는 도구 호출 인수가 정의된 Schema를 따르도록 제한하는 설정입니다.

OpenAI API에서 `strict=True`를 사용하려면 각 객체의 `additionalProperties`를 `False`로 설정하고, 정의된 모든 속성을 `required`에 포함해야 합니다.

> ✏️ **[보충]** "모든 속성을 `required`에 넣어야 한다"면 선택 매개변수는 어떻게 만들까요? strict 모드에서는 `"type": ["string", "null"]`처럼 `null`을 허용하고 `required`에는 그대로 두는 방식을 씁니다. LLM은 값이 필요 없을 때 `null`을 보내고, Python 함수가 `None`을 기본값처럼 처리합니다.

하지만 **입력 구조가 올바르다는 사실이 사용자 요청에 적절한 매개변수가 선택되었거나 실제 데이터 조회 및 계산 결과가 정확하다는 것을 보장하지는 않습니다.**

### 2-3. Schema와 Python 함수의 관계

Tool Schema는 LLM에 도구 사용 방법을 알려줍니다.

Python 함수는 실제 작업을 수행합니다.

| 구분 | Tool Schema | Python 함수 |
| --- | --- | --- |
| 역할 | 도구 인터페이스 설명 | 실제 작업 수행 |
| 입력 이름 | `category` | `category` |
| 자료형 | `string` | `str` |
| 허용값 | `enum` | 함수 내부에서도 검증 |
| 실행 | 도구 호출 요청에 활용 | Python 프로그램에서 실행 |

Tool Schema에서 정의한 매개변수를 Python 함수에 직접 전달하는 경우, Schema의 매개변수 이름과 Python 함수의 매개변수 이름이 일치해야 합니다.

예를 들어 Schema에는 `product`라고 작성하고 Python 함수에는 `category`라고 정의한 상태에서 매개변수를 그대로 전달하면 오류가 발생할 수 있습니다.

> ✏️ **[보충]** "그대로 전달"은 6절 코드의 `allowed_tools[name](**arguments)`처럼 딕셔너리를 키워드 인수로 풀어 넣는 방식을 말합니다. 이름이 다르면 `get_sales_change(product="의류")`가 되어 `TypeError: get_sales_change() got an unexpected keyword argument 'product'`가 납니다.

### 2-4. Schema 검증과 실제 실행 검증

| 검증 항목 | 확인할 내용 |
| --- | --- |
| 구조 검증 | 필요한 매개변수가 포함되었는가? |
| 자료형 검증 | 문자열·정수 등의 자료형이 올바른가? |
| 허용값 검증 | 실제로 사용할 수 있는 값인가? |
| 권한 검증 | 해당 사용자에게 도구 실행 권한이 있는가? |
| 데이터 검증 | 필요한 데이터가 정상적으로 존재하는가? |
| 결과 검증 | 반환된 값이 올바르게 계산되었는가? |

**Tool Schema는 도구의 입력 구조를 정의하는 것이며, 실제 실행의 안전성과 결과의 정확성은 Python 프로그램에서도 확인해야 합니다.**

---

## 3. 도구 실행 결과 전달과 Agent Loop

### 3-1. 도구 실행 결과를 다시 전달해야 하는 이유

LLM이 도구 호출을 요청하고 Python이 함수를 실행했다고 가정하겠습니다.

Python에서 다음 결과를 얻었습니다.

```json
{
  "category": "의류",
  "growth_rate": -30.0
}
```

이 결과를 LLM에 전달하지 않으면 LLM은 실제 함수가 어떤 값을 반환했는지 확인할 수 없습니다.

OpenAI Responses API에서는 도구 실행 결과를 다음과 같은 형태로 전달할 수 있습니다.

```json
{
  "type": "function_call_output",
  "call_id": "call_example_123",
  "output": "{\"category\":\"의류\",\"growth_rate\":-30.0}"
}
```

여기서 `call_id`는 LLM이 요청한 도구 호출과 실제 도구 실행 결과를 연결하는 식별자입니다.

실제 코드에서는 API가 반환한 `call_id`를 그대로 사용합니다.

또한 `previous_response_id`를 이용하여 이전 LLM 응답의 문맥을 이어갈 수 있습니다.

다만 OpenAI Responses API에서는 이전 요청의 `instructions`가 자동으로 전달되지 않으므로 동일한 지시사항을 유지하려면 이후 요청에도 `instructions`를 전달해야 합니다.

| 항목 | 역할 |
| --- | --- |
| `function_call` | LLM이 반환한 도구 호출 요청 |
| `arguments` | 도구에 전달할 매개변수 |
| `call_id` | 도구 호출 요청과 실행 결과를 연결 |
| `function_call_output` | 실제 함수 실행 결과를 LLM에 전달 |
| `previous_response_id` | 이전 LLM 응답의 문맥 연결 |

> ✏️ **[보충]** `output`이 객체가 아니라 **문자열**이라는 점에 주의하세요. 그래서 6절 코드에서 `json.dumps(result, ensure_ascii=False)`로 바꿔서 넣습니다. `ensure_ascii=False`를 빼면 "의류"가 `의류`처럼 들어가 토큰을 더 쓰고, 출력을 눈으로 확인하기도 어려워집니다.

### 3-2. 단일 Tool Calling과 반복 Tool Calling

하나의 도구만 실행하여 답변할 수도 있지만, 여러 도구를 순차적으로 실행해야 할 수도 있습니다.

**① 단일 Tool Calling**

사용자 질문:

"의류 매출은 지난주보다 얼마나 감소했나요?"

처리 흐름:

`LLM → 매출 계산 도구 → 계산 결과 → LLM 답변`

**② 반복 Tool Calling**

사용자 질문:

"매출 감소액이 가장 큰 상품군을 찾고, 해당 상품군의 재고가 부족한지도 알려주세요."

이 경우 다음 두 도구가 필요합니다.

| 도구 | 수행 작업 |
| --- | --- |
| `get_largest_decrease()` | 매출 감소액이 가장 큰 상품군 확인 |
| `get_inventory_status(category)` | 특정 상품군의 재고 확인 |

처리 흐름은 다음과 같습니다.

```text
사용자 질문
    ↓
LLM이 매출 분석 도구 선택
    ↓
Python: 매출 감소가 가장 큰 상품군 계산
    ↓
결과: 의류, -300만 원
    ↓
LLM이 의류 재고 조회 도구 선택
    ↓
Python: 의류 재고 조회
    ↓
결과: 현재 12개, 관리 기준 20개
    ↓
LLM이 두 결과를 종합하여 답변
```

> ✏️ **[보충]** 1-1의 표로 확인하면 감소액은 의류 -300만 원, 생활용품 -50만 원이고 전자제품은 +50만 원으로 증가했으므로 "의류, -300만 원"이 맞습니다. 재고 수치(12개 / 20개)는 설명용 가상 값입니다.

첫 번째 도구 실행 결과에서 확인한 `의류`가 두 번째 도구의 입력으로 사용되었습니다.

이처럼 **이전 실행 결과를 확인하고 후속 도구를 선택하는 과정**을 구성할 수 있습니다.

### 3-3. Agent Loop란?

Agent Loop는 LLM이 도구 선택·실행 결과 확인·후속 판단을 반복하는 구조입니다.

기본 흐름은 다음과 같습니다.

`LLM 판단 → 도구 호출 → Python 실행 → 결과 전달 → LLM 후속 판단 → 필요 시 반복`

OpenAI Responses API에서는 다음과 같은 설정을 이용하여 LLM의 도구 호출 방식을 제어할 수 있습니다.

| 설정 | 의미 |
| --- | --- |
| `tool_choice="required"` | 하나 이상의 도구를 반드시 호출하도록 지정 |
| `tool_choice="auto"` | LLM이 도구 호출 여부와 사용할 도구를 결정 |
| `tool_choice="none"` | 도구를 호출하지 않도록 지정 |
| `parallel_tool_calls=False` | 한 번의 LLM 응답에서 최대 하나의 함수 호출만 요청하도록 제한 |

반복적인 작업에서는 `tool_choice="auto"`를 사용하여 추가 도구 호출이나 최종 답변 생성을 LLM이 선택하도록 구성할 수 있습니다.

다만 도구 호출이 불필요하게 반복될 수 있으므로 최대 반복 횟수나 실행 시간 등의 제한이 필요합니다.

또한 **Agent Loop의 핵심은 반복문 자체가 아니라, LLM이 도구 실행 결과를 바탕으로 다음 작업을 판단한다는 점**입니다.

> ✏️ **[보충]** 3-2의 반복 Tool Calling처럼 두 번째 도구의 입력이 첫 번째 결과에 달려 있을 때 `parallel_tool_calls=False`가 의미가 있습니다. 병렬 호출을 허용하면 모델이 첫 결과를 보기 전에 두 도구를 한꺼번에 요청하면서 `category`를 짐작으로 채울 수 있기 때문입니다. Agent Loop의 실제 구현은 1강 3절 6번 코드를 참고하세요.

---

## 4. Python 함수와 외부 API 연동

### 4-1. 외부 API가 필요한 이유

앞선 1~3절의 Tool Calling 예시에서는 미리 준비된 매출 데이터를 이용하여 필요한 정보를 계산하는 상황을 살펴보았습니다.

> ✏️ **[표현 수정]** 원문 "앞선 Tool Calling 예시에서는" → "앞선 1~3절의 Tool Calling 예시에서는"

하지만 실제 업무에서는 데이터베이스나 외부 API에서 필요한 데이터를 조회한 뒤 분석해야 하는 경우도 있습니다.

예를 들어 사용자가 다음과 같이 요청했다고 가정하겠습니다.

**"2026년 10월 1일부터 7일까지 서울의 일최고기온 평균과 총강수량을 알려주세요."**

이 정보를 분석하려면 해당 기간의 기상 데이터를 확보해야 합니다.

이번에는 과거 기상 데이터를 제공하는 Open-Meteo Historical Weather API를 사용하겠습니다.

Open-Meteo Historical Weather API는 기상 관측 자료와 기상 모델 등을 활용한 과거 기상 재분석 데이터를 제공합니다.

따라서 반환되는 기상 데이터는 특정 기상 관측소에서 직접 측정한 관측값과 차이가 있을 수 있습니다.

> ✏️ **[보충]** 실제로 서울 시청 좌표(37.5665, 126.9780)로 요청해도 응답은 가장 가까운 격자점(37.57469, 126.96) 기준으로 옵니다. 관측소 값이 아니라 격자 값이라는 뜻입니다. (2강 1절 3번 실행 확인 참고)

일반적인 처리 흐름은 다음과 같습니다.

`Python → 외부 API 요청 → JSON 응답 수신 → 데이터 검증 → Python 분석 → 결과 반환`

여기서 외부 API를 호출하는 작업 자체에는 LLM이 필요하지 않습니다.

다만 해당 함수를 Tool Calling으로 연결하면 LLM이 사용자 질문에 따라 외부 API 조회를 요청하도록 구성할 수 있습니다.

### 4-2. API 요청과 응답의 주요 개념

| 개념 | 정의 |
| --- | --- |
| API | 프로그램이 다른 시스템의 기능이나 데이터에 접근하기 위한 인터페이스 |
| Endpoint | 특정 API 기능에 접근하기 위한 URL |
| HTTP GET | 서버에서 데이터를 조회하기 위한 HTTP 요청 방식 |
| Query Parameter | API에 전달하는 조회 조건 |
| JSON | 프로그램 사이에서 구조화된 데이터를 교환하기 위한 형식 |
| API Response | 서버가 요청에 대해 반환한 응답 |
| HTTP Status Code | HTTP 요청의 처리 상태를 나타내는 코드 |

예를 들어 다음은 Open-Meteo의 과거 기상 데이터 조회 주소입니다.

```text
https://archive-api.open-meteo.com/v1/archive
```

서울의 기상 데이터를 조회하기 위해 다음과 같은 매개변수를 전달할 수 있습니다.

| 매개변수 | 예시 | 의미 |
| --- | --- | --- |
| `latitude` | 37.5665 | 조회 위치의 위도 |
| `longitude` | 126.9780 | 조회 위치의 경도 |
| `start_date` | 2026-10-01 | 시작일 |
| `end_date` | 2026-10-07 | 종료일 |
| `daily` | `temperature_2m_max,precipitation_sum` | 조회할 일별 기상 변수 |
| `timezone` | Asia/Seoul | 날짜와 시간 기준 |

### 4-3. 외부 API와 LLM API의 역할 구분

이번 실습에서는 두 종류의 API를 사용하게 됩니다.

| 구분 | 외부 기상 API | LLM API | Python 프로그램 |
| --- | --- | --- | --- |
| 주요 역할 | 기상 데이터 제공 | 도구 선택·결과 해석 | 도구 실행·데이터 처리 |
| 주요 입력 | 위치·기간·기상 변수 | 사용자 질문·Tool Schema·도구 결과 | 도구 이름·매개변수·API 응답 데이터 |
| 주요 출력 | 기상 데이터 JSON | 도구 호출 요청 또는 자연어 답변 | 조회·검증·계산 결과 |
| 이번 실습에서의 역할 | 날짜별 기상 데이터 제공 | 필요한 도구 판단 및 답변 생성 | API 호출 및 평균·합계 계산 |

따라서 이번 실습의 전체 구조는 다음과 같습니다.

```text
사용자 질문
    ↓
LLM API: 필요한 도구와 매개변수 선택
    ↓
Python 프로그램
    ↓
외부 기상 API 호출
    ↓
실제 기상 데이터 수신
    ↓
Python에서 데이터 검증 및 계산
    ↓
계산 결과를 LLM API에 전달
    ↓
최종 답변 생성
```

**LLM API는 작업 판단과 답변 생성에, 외부 데이터 API는 실제 정보 확보에 활용한다는 점을 구분해야 합니다.**

---

## 5. 외부 API 연동에서 발생하는 오류와 검증

### 5-1. 오류는 발생한 단계에 따라 구분해야 한다

Tool Calling에서 외부 API를 사용하면 여러 단계에서 오류가 발생할 수 있습니다.

| 오류 단계 | 예시 | 확인할 내용 |
| --- | --- | --- |
| 도구 선택 | 날짜별 데이터가 필요한데 요약 도구 선택 | 사용자 요청과 도구 기능 |
| 매개변수 | 10월 7일까지 요청했는데 10월 3일까지 조회 | 질문과 매개변수 일치 여부 |
| 입력 검증 | 시작일이 종료일보다 늦음 | 날짜 형식과 기간 |
| 외부 API 통신 | 타임아웃·HTTP 오류 | 네트워크 및 서버 상태 |
| 응답 데이터 | 일부 날짜의 기온 누락 | 필수 필드·결측치·범위 |
| Python 계산 | 잘못된 집계 기준 | 계산식과 데이터 |
| 최종 답변 | 감소를 증가로 설명 | 도구 반환값과 답변 비교 |

이처럼 오류가 발생한 위치와 원인에 따라 처리 방법을 다르게 선택해야 합니다.

### 5-2. HTTP 상태 코드

| 상태 코드 | 의미 | 처리 방법 예시 |
| --- | --- | --- |
| 200 | HTTP 요청 성공 | 데이터 내용 검증 |
| 400 | 잘못된 요청 | 매개변수 수정 |
| 401 | 인증 실패 | 인증 정보 확인 |
| 403 | 접근 권한 없음 | 권한 확인 |
| 404 | 요청한 리소스 없음 | 주소·조회 대상 확인 |
| 429 | 요청 제한 초과 | 제한 정책에 따른 재시도 |
| 500 | 서버 오류 | 제한된 재시도 검토 |
| 503 | 서비스 이용 불가 | 서버 상태 확인 |

특히 HTTP 상태 코드가 200이어도 필요한 데이터가 누락되어 있을 수 있습니다.

따라서 **API 요청이 성공했다는 것과 실제 분석에 필요한 데이터가 정상적으로 확보되었다는 것은 서로 다른 의미**입니다.

> ✏️ **[보충]** Open-Meteo는 아직 없는 미래 날짜(예: 2027-01-01)를 요청하면 **400**을 돌려줍니다. 반대로 200이면서 값이 `null`인 날이 섞여 오는 경우가 "200인데 데이터가 없는" 경우입니다. 6절 코드는 앞의 경우를 `raise_for_status()`로, 뒤의 경우를 `temp is None` 검사로 잡습니다.

### 5-3. 재시도와 실행 중단

오류가 발생했다고 해서 모든 요청을 반복하는 것이 적절한 것은 아닙니다.

**재시도를 고려할 수 있는 상황**

- 일시적인 네트워크 연결 실패
- 타임아웃
- 일시적인 서버 오류
- 요청 제한 해제 후 재시도

**입력 수정 또는 중단이 필요한 상황**

- 잘못된 날짜 형식
- 허용되지 않은 도구 또는 매개변수
- 접근 권한 없음
- 필요한 데이터의 누락
- 잘못된 데이터 구조

또한 외부 시스템의 데이터를 수정하거나 이메일을 발송하는 작업은 재시도에 의해 중복 실행될 수 있으므로 별도의 중복 방지 처리가 필요할 수 있습니다.

> ✏️ **[보충]** 6절 코드에는 재시도 로직이 없습니다. 타임아웃이나 5xx가 나면 바로 오류 결과를 반환합니다. 재시도(지수 백오프, `Retry-After`)를 넣은 버전은 2강 3절 7번 코드에 있습니다.

### 5-4. Tool Result 구조화

Python 함수의 정상 결과와 오류 결과를 구분하여 반환하면 후속 처리가 쉬워집니다.

**정상 결과 예시**

```json
{
  "status": "success",
  "source": "Open-Meteo Historical Weather API",
  "location": "서울",
  "average_daily_max_temp_c": 20.5,
  "total_precipitation_mm": 12.0
}
```

*위 기상 수치는 반환 형식을 설명하기 위한 가상의 값입니다.*

> ✏️ **[실행 확인]** 같은 기간(2026-10-01 ~ 10-07)을 실제로 조회하면 `average_daily_max_temp_c`는 **22.26**, `total_precipitation_mm`는 **5.2**입니다. (6-2 실행 확인 참고)

**오류 결과 예시**

```json
{
  "status": "error",
  "message": "시작일이 종료일보다 늦습니다."
}
```

이러한 구조를 이용하면 LLM이 정상적인 계산 결과와 실행 오류를 구분하도록 구성할 수 있습니다.

다만 중요한 업무에서는 오류 상태를 LLM에 전달하는 것뿐 아니라 Python 프로그램에서 후속 실행을 중단하도록 제한할 수도 있습니다.

---

## 6. Python 실습 — 외부 API와 Tool Calling 연결하기

이번에는 Open-Meteo API에서 실제 기상 데이터를 조회하는 Python 함수를 작성하고, 루나 모델(`gpt-5.6-luna`)이 사용자 질문에 따라 적절한 도구를 선택하도록 구성하겠습니다.

실습에서는 두 도구를 사용합니다.

| 도구 | 역할 |
| --- | --- |
| `get_daily_weather()` | 지정한 기간의 날짜별 기상 정보 조회 |
| `get_weather_summary()` | 지정한 기간의 평균 일최고기온과 총강수량 계산 |

**전체 과정**

`사용자 질문 → LLM 도구 선택 → Python에서 API 호출 → 데이터 검증·분석 → Tool Result 전달 → LLM 답변`

### 6-1. 실행 환경

```bash
uv add openai requests python-dotenv
```

프로젝트의 `.env` 파일에 API 키를 설정합니다.

```text
OPENAI_API_KEY=발급받은_API_키
```

> ✏️ **[보충]** 이 프로젝트에는 세 패키지가 이미 `pyproject.toml`에 있고 `.env`도 `.gitignore`에 등록되어 있어서 `uv add`를 다시 하지 않아도 됩니다. 2강 코드와 달리 이번 코드는 `pandas`를 쓰지 않고 `sum() / len()`으로 직접 계산합니다.

### 6-2. 전체 실행 코드

```python
import json
from datetime import date, timedelta

import requests
from dotenv import load_dotenv
from openai import OpenAI

# 1. 기본 설정
load_dotenv()

client = OpenAI()
MODEL = "gpt-5.6-luna"

API_URL = "https://archive-api.open-meteo.com/v1/archive"

# 2. 외부 기상 데이터 조회 함수
def fetch_weather(start_date: str, end_date: str) -> list:
    # 날짜 입력 검증
    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    if (
        start.isoformat() != start_date
        or end.isoformat() != end_date
    ):
        raise ValueError("날짜는 YYYY-MM-DD 형식이어야 합니다.")

    if start > end:
        raise ValueError("시작일이 종료일보다 늦습니다.")

    days = (end - start).days + 1

    if days > 31:
        raise ValueError("최대 31일까지만 조회할 수 있습니다.")

    # 외부 API 요청
    response = requests.get(
        API_URL,
        params={
            "latitude": 37.5665,
            "longitude": 126.9780,
            "start_date": start_date,
            "end_date": end_date,
            "daily": "temperature_2m_max,precipitation_sum",
            "timezone": "Asia/Seoul"
        },
        timeout=15
    )

    response.raise_for_status()

    # JSON 응답
    daily = response.json()["daily"]

    dates = daily["time"]
    temps = daily["temperature_2m_max"]
    rains = daily["precipitation_sum"]

    # 요청한 날짜와 실제 응답의 일치 여부
    expected_dates = [
        (start + timedelta(days=i)).isoformat()
        for i in range(days)
    ]

    if dates != expected_dates:
        raise ValueError("조회된 날짜가 요청 기간과 다릅니다.")

    if len(temps) != days or len(rains) != days:
        raise ValueError("기상 데이터 개수가 일치하지 않습니다.")

    records = []

    for day, temp, rain in zip(dates, temps, rains):
        if temp is None or rain is None:
            raise ValueError(f"{day}의 기상 데이터가 누락되었습니다.")

        records.append({
            "date": day,
            "max_temp_c": float(temp),
            "precipitation_mm": float(rain)
        })

    return records

# 3. 날짜별 기상 데이터 도구
def get_daily_weather(start_date: str, end_date: str) -> dict:
    records = fetch_weather(start_date, end_date)

    return {
        "status": "success",
        "location": "서울",
        "source": "Open-Meteo Historical Weather API",
        "daily": records
    }

# 4. 기간별 요약 도구
def get_weather_summary(start_date: str, end_date: str) -> dict:
    records = fetch_weather(start_date, end_date)

    avg_temp = sum(
        item["max_temp_c"] for item in records
    ) / len(records)

    total_rain = sum(
        item["precipitation_mm"] for item in records
    )

    return {
        "status": "success",
        "location": "서울",
        "source": "Open-Meteo Historical Weather API",
        "start_date": start_date,
        "end_date": end_date,
        "average_daily_max_temp_c": round(avg_temp, 2),
        "total_precipitation_mm": round(total_rain, 2)
    }

# 5. Tool Schema 공통 매개변수
date_parameters = {
    "type": "object",
    "properties": {
        "start_date": {
            "type": "string",
            "description": "시작일. YYYY-MM-DD 형식"
        },
        "end_date": {
            "type": "string",
            "description": "종료일. YYYY-MM-DD 형식"
        }
    },
    "required": ["start_date", "end_date"],
    "additionalProperties": False
}

# 6. Tool Schema 정의
tools = [
    {
        "type": "function",
        "name": "get_daily_weather",
        "description": "서울의 날짜별 최고기온과 강수량을 조회합니다.",
        "parameters": date_parameters,
        "strict": True
    },
    {
        "type": "function",
        "name": "get_weather_summary",
        "description": (
            "서울의 평균 일최고기온과 "
            "기간별 총강수량을 계산합니다."
        ),
        "parameters": date_parameters,
        "strict": True
    }
]

# 7. 허용된 도구 실행
def execute_tool(name: str, arguments: dict) -> dict:
    allowed_tools = {
        "get_daily_weather": get_daily_weather,
        "get_weather_summary": get_weather_summary
    }

    try:
        if name not in allowed_tools:
            raise ValueError("허용되지 않은 도구입니다.")

        if not isinstance(arguments, dict):
            raise ValueError("매개변수 형식이 올바르지 않습니다.")

        if set(arguments) != {"start_date", "end_date"}:
            raise ValueError("시작일과 종료일이 필요합니다.")

        if not all(isinstance(v, str) for v in arguments.values()):
            raise ValueError("날짜는 문자열이어야 합니다.")

        return allowed_tools[name](**arguments)

    except (
        ValueError,
        KeyError,
        TypeError,
        requests.RequestException
    ) as error:
        return {
            "status": "error",
            "message": str(error)
        }

# 8. Tool Calling 실행 함수
def ask_weather(question: str):
    instructions = (
        "당신은 서울의 과거 기상 데이터를 안내하는 AI입니다. "
        "질문에 적절한 도구를 사용하세요. "
        "도구가 반환한 기상 수치만 이용하세요. "
        "일최고기온 평균과 일평균기온을 혼동하지 마세요. "
        "도구 실행이 실패하면 수치를 추측하지 마세요. "
        "필요한 정보를 확보하지 못했다면 그 사실을 안내하세요."
    )

    previous_response_id = None
    next_input = question

    # 최대 4회 LLM 요청
    for round_num in range(4):
        request = {
            "model": MODEL,
            "instructions": instructions,
            "input": next_input,
            "tools": tools,
            "tool_choice": (
                "required" if round_num == 0
                else "none" if round_num == 3
                else "auto"
            ),
            "parallel_tool_calls": False
        }

        if previous_response_id is not None:
            request["previous_response_id"] = previous_response_id

        # LLM 요청
        response = client.responses.create(**request)

        if response.status != "completed":
            raise RuntimeError("LLM 요청이 완료되지 않았습니다.")

        tool_calls = [
            item for item in response.output
            if item.type == "function_call"
        ]

        # 도구 요청이 없으면 최종 답변
        if not tool_calls:
            print("\n최종 답변:")
            print(response.output_text)
            return

        tool_outputs = []

        for call in tool_calls:
            print("\n도구:", call.name)
            print("매개변수:", call.arguments)

            try:
                arguments = json.loads(call.arguments)
                result = execute_tool(call.name, arguments)
            except (ValueError, TypeError):
                result = {
                    "status": "error",
                    "message": "도구 호출 인수가 올바르지 않습니다."
                }

            print("실행 결과:", result)

            # 함수 결과를 LLM 입력으로 구성
            tool_outputs.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": json.dumps(result, ensure_ascii=False)
            })

        # 다음 LLM 요청 준비
        previous_response_id = response.id
        next_input = tool_outputs

    print("최대 반복 횟수에 도달하여 종료합니다.")

# 9. 서로 다른 질문으로 테스트
questions = [
    (
        "2026년 10월 1일부터 7일까지 서울의 "
        "일최고기온 평균과 총강수량을 알려주세요."
    ),
    (
        "2026년 10월 1일부터 3일까지 서울의 "
        "날짜별 최고기온과 강수량을 보여주세요."
    )
]

for question in questions:
    print("\n=== 사용자 질문 ===")
    print(question)
    ask_weather(question)
```

> ✏️ **[코드 수정]** 원문 7번의 `return allowed_toolsname` → `return allowed_tools[name](**arguments)`
> 원문 그대로는 `NameError: name 'allowed_toolsname' is not defined`로 멈춥니다(이 오류는 `except` 목록에 없어서 결과로 바뀌지도 않습니다). 원래 코드의 `[name](**arguments)` 부분이 Markdown **링크 문법** `[텍스트](주소)`와 모양이 같아서, 노트 앱으로 옮기는 과정에서 링크로 바뀌며 사라진 것으로 보입니다. `allowed_tools`에서 이름으로 함수를 꺼내고(`allowed_tools[name]`), 딕셔너리를 키워드 인수로 풀어 호출하는(`**arguments`) 코드입니다.
>
> ✏️ **[형식 수정]** 8번 `"tool_choice"` 부분의 탭 들여쓰기를 공백 4칸으로 맞췄습니다. 괄호 안이라 원문도 실행은 되지만 다른 줄과 들여쓰기가 섞여 있었습니다.

> 🖼️ (원본 교안 이미지: 위 코드의 실행 결과 화면. 노트에는 포함되지 않음)

> ✏️ **[실행 확인]** Open-Meteo는 **실제로 호출**하고(2026-12-17), OpenAI는 호출하지 않았습니다(API 키·비용). LLM 응답만 흉내 내는 가짜 클라이언트(질문에 "날짜별"이 있으면 `get_daily_weather`, 아니면 `get_weather_summary`를 고르고, 도구 결과를 받으면 바로 답변)로 바꿔 끼워 Python 쪽 흐름을 끝까지 실행했습니다.
> ```text
> === 사용자 질문 ===
> 2026년 10월 1일부터 7일까지 서울의 일최고기온 평균과 총강수량을 알려주세요.
>
> 도구: get_weather_summary
> 매개변수: {"start_date": "2026-10-01", "end_date": "2026-10-07"}
> 실행 결과: {'status': 'success', 'location': '서울', 'source': 'Open-Meteo Historical Weather API', 'start_date': '2026-10-01', 'end_date': '2026-10-07', 'average_daily_max_temp_c': 22.26, 'total_precipitation_mm': 5.2}
>
> 최종 답변:
> (모델이 만드는 문장)
>
> === 사용자 질문 ===
> 2026년 10월 1일부터 3일까지 서울의 날짜별 최고기온과 강수량을 보여주세요.
>
> 도구: get_daily_weather
> 매개변수: {"start_date": "2026-10-01", "end_date": "2026-10-03"}
> 실행 결과: {'status': 'success', 'location': '서울', 'source': 'Open-Meteo Historical Weather API', 'daily': [{'date': '2026-10-01', 'max_temp_c': 21.6, 'precipitation_mm': 0.0}, {'date': '2026-10-02', 'max_temp_c': 21.4, 'precipitation_mm': 0.0}, {'date': '2026-10-03', 'max_temp_c': 23.0, 'precipitation_mm': 0.0}]}
>
> 최종 답변:
> (모델이 만드는 문장)
> ```
> - 숫자는 2강 2절 6번 실행 결과(평균 22.26°C, 합계 5.2mm, 10월 1~3일 21.6 / 21.4 / 23.0°C)와 같습니다.
> - 질문마다 LLM 요청이 2번(`tool_choice` `"required"` → `"auto"`)씩, 총 4번 일어났습니다. 두 번째 요청부터 `previous_response_id`가 붙는 것도 확인했습니다.
> - `실행 결과:`는 `print(result)`라서 JSON이 아닌 Python 딕셔너리 모양(작은따옴표)으로 출력됩니다. LLM에는 `json.dumps()`로 바꾼 문자열이 전달됩니다.
> - 최종 답변 문장과 모델이 실제로 두 질문에 다른 도구를 고르는지는 실제 API로만 확인할 수 있습니다. `gpt-5.6-luna`는 강의 자료에 적힌 이름이므로 오류가 나면 OpenAI 문서에서 현재 모델 이름을 확인하세요.

> ✏️ **[보충] 2강 코드와 달라진 점**
>
> | 항목 | 2강 2절 6번 코드 | 이번 코드 |
> | --- | --- | --- |
> | LLM 요청 | 2번 고정 (도구 선택 → 최종 답변) | 최대 4번 반복 (Agent Loop) |
> | 오류를 결과로 바꾸는 곳 | `execute_tool()`은 `raise`, 바깥 `try/except`가 변환 | `execute_tool()` 안에서 직접 `{"status": "error"}` 반환 |
> | 요약 계산 | `pandas` | `sum() / len()` |
> | 응답 검증 | 날짜 목록·개수 | 날짜 목록·개수 + 31일 제한 + 형식 재확인 |
> | 오류 `code` | 없음 | 없음 (2강 3절 코드에는 있음) |

### 6-3. 실행 과정에서 확인할 사항

**① 사용자 질문에 따른 도구 선택**

첫 번째 질문은 기간별 평균과 합계를 요청하므로 `get_weather_summary`가 적절합니다.

두 번째 질문은 날짜별 데이터를 요청하므로 `get_daily_weather`가 적절합니다.

두 도구는 동일한 외부 API를 사용하지만 반환하는 정보의 형태와 목적이 다릅니다.

**② 매개변수 추출**

LLM은 자연어 질문에서 `start_date`와 `end_date`를 결정합니다.

이후 Python 프로그램은 전달받은 값이 올바른지 검증합니다.

> ✏️ **[보충]** `fetch_weather()`가 `fromisoformat()` 뒤에 `isoformat()`과 다시 비교하는 이유: Python 3.11부터 `date.fromisoformat("20261001")`도 오류 없이 2026-10-01로 받아들입니다. 다시 문자열로 바꿔 원래 입력과 비교해야 `YYYY-MM-DD` 형식만 통과시킬 수 있습니다. (아래 6-4 실행 확인 표의 두 번째 줄)

**③ 외부 API 호출**

`fetch_weather()`가 Open-Meteo API에 요청하여 실제 기상 데이터를 수신합니다.

**④ 데이터 검증**

요청한 날짜가 모두 포함되었는지, 기상 값의 개수가 올바른지, 결측치가 없는지 확인합니다.

**⑤ Python 데이터 처리**

`get_weather_summary()`는 일최고기온 평균과 기간의 총강수량을 계산합니다.

**⑥ Tool Result 전달**

Python에서 계산한 결과를 `function_call_output`으로 구성하여 LLM에 다시 전달합니다.

**⑦ 최종 답변 생성**

LLM은 실제 조회·계산된 결과를 활용하여 사용자 질문에 답변합니다.

이때 실제 API가 반환하는 기상 수치는 실행 시점과 데이터 제공 결과에 따라 확인됩니다.

**⑧ Agent Loop와 실행 종료**

이번 실습에서는 LLM이 도구 실행 결과를 확인한 뒤 추가 도구를 호출하거나 최종 답변을 생성할 수 있도록 Agent Loop를 구성했습니다.

첫 번째 LLM 요청에서는 반드시 도구를 호출하도록 설정하고, 이후에는 LLM이 추가 도구 호출 여부를 판단하도록 구성했습니다.

다만 현재 실습의 질문은 대부분 한 번의 도구 실행만으로 답변할 수 있습니다. 따라서 Agent Loop가 구현되어 있더라도 실제로 여러 도구가 반복적으로 호출되지 않을 수 있습니다.

> ✏️ **[보충] 반복 횟수 제한의 실제 동작**
>
> | `round_num` | 0 | 1 | 2 | 3 |
> | --- | --- | --- | --- | --- |
> | `tool_choice` | `"required"` | `"auto"` | `"auto"` | `"none"` |
>
> 따라서 도구는 **최대 3번** 실행되고, 마지막 4번째 요청은 도구를 쓸 수 없어서 지금까지의 결과로 답변해야 합니다. 그래서 마지막 줄의 "최대 반복 횟수에 도달하여 종료합니다."는 정상적으로는 출력되지 않는 안전장치입니다.
>
> ✏️ **[실행 확인]** 매번 도구를 요청하는 가짜 클라이언트로 돌려 보면 도구 3번(그중 2번째는 일부러 깨진 인수 `not json`을 넣음) 실행 후 4번째 요청에서 최종 답변이 나오고 종료했습니다. 깨진 인수는 `json.loads()`의 `JSONDecodeError`(`ValueError`의 하위 클래스)로 잡혀 `"도구 호출 인수가 올바르지 않습니다."`가 LLM에 전달되었고, 프로그램은 멈추지 않았습니다.

### 6-4. 추가 실습 — 오류 상황 확인하기

정상적인 요청 외에도 입력 오류를 확인해 보겠습니다.

앞선 코드의 `execute_tool()`을 다음과 같이 직접 호출할 수 있습니다.

```python
# 시작일이 종료일보다 늦은 경우
result = execute_tool(
    "get_weather_summary",
    {
        "start_date": "2026-10-07",
        "end_date": "2026-10-01"
    }
)

print(result)
```

**예상 결과**

```json
{
    "status": "error",
    "message": "시작일이 종료일보다 늦습니다."
}
```

이 요청에서는 실제 외부 API를 호출하기 전에 입력 검증 단계에서 오류가 발생합니다.

반면 네트워크 문제로 외부 API 요청이 실패한다면 `requests.RequestException`을 통해 오류를 처리합니다.

여기서 중요한 점은 **오류가 발생한 단계와 원인에 따라 처리 방법이 달라진다는 것**입니다.

> ✏️ **[실행 확인]** 위 예시를 포함해 잘못된 입력 9가지를 `execute_tool()`에 직접 넣어 봤습니다. 모두 프로그램이 멈추지 않고 `{"status": "error", ...}`로 반환되었습니다.
>
> | 입력 | 반환된 `message` | 어디서 막혔나 |
> | --- | --- | --- |
> | 시작 `2026-10-07`, 종료 `2026-10-01` | 시작일이 종료일보다 늦습니다. | 입력 검증 (API 호출 전) |
> | 시작 `20261001` | 날짜는 YYYY-MM-DD 형식이어야 합니다. | 입력 검증 (`isoformat()` 재비교) |
> | 시작 `2026-13-01` | month must be in 1..12, not 13 | 입력 검증 (`fromisoformat()`의 영어 메시지 그대로) |
> | `2026-10-01` ~ `2026-12-31` (92일) | 최대 31일까지만 조회할 수 있습니다. | 입력 검증 |
> | `2027-01-01` ~ `2027-01-03` (미래) | 400 Client Error: Bad Request for url: https://archive-api... | 외부 API (`raise_for_status()`) |
> | 도구 이름 `delete_all` | 허용되지 않은 도구입니다. | 도구 허용 목록 |
> | 매개변수가 리스트 `["2026-10-01"]` | 매개변수 형식이 올바르지 않습니다. | 구조 검증 |
> | `end_date` 없음 | 시작일과 종료일이 필요합니다. | 구조 검증 |
> | `start_date`가 숫자 `20261001` | 날짜는 문자열이어야 합니다. | 자료형 검증 |
>
> - 13월과 미래 날짜는 메시지가 영어이고, 미래 날짜는 요청 URL 전체가 LLM에 전달됩니다. 오류 메시지를 한국어로 바꾸고 `code`를 붙여 정리하는 방법은 2강 3절에서 다룹니다.
> - 미래 날짜는 Python에서 `end > date.today()`로 먼저 막으면 불필요한 API 호출을 줄일 수 있습니다(2강 3절 3번 보충).

---

## 7. Tool Calling 시스템을 평가하고 개선하기

Tool Calling이 정상적으로 실행되었다는 사실만으로 전체 작업이 정확하게 수행되었다고 판단할 수는 없습니다.

다음 상황을 생각해 보겠습니다.

**사용자 질문**

"2026년 10월 1일부터 7일까지 서울의 강수량 합계를 알려주세요."

**LLM이 선택한 도구**

`get_weather_summary`

**LLM이 전달한 매개변수**

```json
{
  "start_date": "2026-10-01",
  "end_date": "2026-10-03"
}
```

도구는 적절하게 선택했지만 종료일이 잘못되었습니다.

API 호출이 성공하고 계산 결과가 반환되더라도 사용자 요청을 올바르게 수행한 것은 아닙니다.

> ✏️ **[실행 확인]** 실제 값으로 보면 차이가 분명합니다. 10월 1~3일 강수량 합계는 **0.0mm**, 1~7일은 **5.2mm**입니다. 잘못된 매개변수로도 `status`는 `"success"`이고 형식도 완벽하므로, 형식 검사만으로는 이 오류를 잡을 수 없습니다. "비가 오지 않았습니다"라는 그럴듯한 틀린 답이 나올 수 있습니다.

따라서 Tool Calling에서는 다음 항목을 구분하여 평가해야 합니다.

| 평가 항목 | 확인할 내용 |
| --- | --- |
| 도구 선택 정확성 | 사용자 요청에 필요한 도구를 선택했는가? |
| 매개변수 정확성 | 날짜·상품군 등이 사용자 요청과 일치하는가? |
| 도구 실행 성공 여부 | Python 함수 및 외부 API가 정상 실행되었는가? |
| 데이터 정확성 | 실제로 필요한 데이터를 확보했는가? |
| 계산 정확성 | 계산식과 집계 기준이 올바른가? |
| 최종 답변 정확성 | LLM이 도구 반환값을 정확하게 설명했는가? |

Agent Loop를 활용하는 경우에는 다음 항목도 확인할 수 있습니다.

| 항목 | 확인할 내용 |
| --- | --- |
| 도구 호출 순서 | 작업 의존성에 맞게 실행했는가? |
| 후속 도구 선택 | 이전 결과를 올바르게 활용했는가? |
| 반복 횟수 | 불필요하게 도구를 반복 호출하지 않았는가? |
| 종료 조건 | 필요한 작업을 완료한 뒤 종료했는가? |

문제가 발생했다면 무조건 프롬프트를 변경하기보다 **어느 단계에서 오류가 발생했는지 먼저 확인**해야 합니다.

예를 들어 도구 선택 오류라면 Tool Schema의 설명을 검토하고, 잘못된 매개변수라면 입력값 정의와 검증 로직을 확인할 수 있습니다.

실제 API 응답이 누락되었다면 LLM 프롬프트보다 데이터 조회와 오류 처리 로직을 먼저 확인하는 것이 적절합니다.

> ✏️ **[보충]** 6절 코드가 `get_weather_summary`의 결과에 `start_date`·`end_date`를 함께 돌려주는 것이 위 매개변수 오류를 잡는 데 도움이 됩니다. 결과에 기간이 들어 있으면 LLM이 답변에 "10월 1~3일 기준"이라고 쓰게 되어 사람이 차이를 알아차릴 수 있고, 테스트 코드에서도 질문의 기간과 결과의 기간을 비교할 수 있습니다. 반면 `get_daily_weather`의 결과에는 기간 필드가 없어서 `daily` 안의 날짜를 직접 봐야 합니다.

---

## 질문 · 더 알아볼 것



---

## ✏️ 수정 내역

원문에서 개념상 오류는 발견되지 않았습니다. **실행되지 않는 코드 1곳**(`allowed_toolsname`, 노트 앱으로 옮기며 생긴 것으로 보임)을 고쳤고, 나머지는 지칭 표현·형식 정리와 보충 설명, 실행 확인입니다.

6절 전체 코드는 `requests`(Python 3.14) 환경에서 실행했습니다. **Open-Meteo API는 실제로 호출**했고(2026-12-17), OpenAI API는 호출하지 않고(API 키·비용) **LLM 응답만 흉내 내는 가짜 클라이언트**로 바꿔 끼워 Python 쪽 흐름과 숫자를 확인했습니다. 모델이 실제로 어떤 도구를 고르고 어떤 문장으로 답하는지는 확인하지 않았습니다. 검증은 프로젝트와 분리된 임시 환경(`uv run --no-project --with requests ...`)에서 했습니다.

| # | 위치 | 종류 | 원문 | 수정 / 추가 내용 |
| --- | --- | --- | --- | --- |
| 1 | 전체 | 형식 | Notion `<aside>`, 💡 태그 | 태그 제거 |
| 2 | 전체 | 형식 | 언어 표시 없는 코드 블록 | 내용에 맞게 `json` / `python` / `bash` / `text` 표시 추가 |
| 3 | 6-2 | 형식 | `image.png` (이미지 자리) | 🖼️ 표시로 원본 이미지 자리만 남김 |
| 4 | 1-1 | 표현 수정 | "앞선 AI Agent 강의에서는" | "앞선 1장(AI Agent)에서는" |
| 5 | 1-2 | 보충 | (없음) | Responses API의 `arguments`는 JSON 문자열 |
| 6 | 2-2 | 보충 | (없음) | strict 모드에서 선택 매개변수를 만드는 방법 (`["string", "null"]`) |
| 7 | 2-3 | 보충 | (없음) | 매개변수 이름이 다를 때 실제 `TypeError` 메시지, `**arguments`의 의미 |
| 8 | 3-1 | 보충 | (없음) | `output`은 문자열, `ensure_ascii=False`의 이유 |
| 9 | 3-2 | 보충 | (없음) | 1-1 표로 감소액 검산 (의류 -300만 원이 최대), 재고는 가상 값 |
| 10 | 3-3 | 보충 | (없음) | 의존 관계가 있는 호출에서 `parallel_tool_calls=False`의 의미, 1강 3절 6번 참고 |
| 11 | 4-1 | 표현 수정 | "앞선 Tool Calling 예시에서는" | "앞선 1~3절의 Tool Calling 예시에서는" |
| 12 | 4-1 | 보충 | (없음) | 응답이 격자점(37.57469, 126.96) 기준으로 옴 |
| 13 | 5-2 | 보충 | (없음) | 미래 날짜 → 400, 200인데 `null`인 경우, 코드에서 잡는 위치 |
| 14 | 5-3 | 보충 | (없음) | 6절 코드에는 재시도가 없음, 2강 3절 7번 참고 |
| 15 | 5-4 | 실행 확인 | 가상 값 (20.5 / 12.0) | 같은 기간의 실제 값 22.26 / 5.2 |
| 16 | 6 도입 | 표현 수정 | "루나 모델" | "루나 모델(`gpt-5.6-luna`)" |
| 17 | 6-1 | 보충 | (없음) | 패키지가 이미 설치되어 있음, 이번 코드는 `pandas`를 쓰지 않음 |
| 18 | 6-2 7번 | **코드 수정** | `return allowed_toolsname` | `return allowed_tools[name](**arguments)` (원문은 `NameError`로 멈춤, Markdown 링크 변환으로 사라진 것으로 추정) |
| 19 | 6-2 8번 | 형식 | `"tool_choice"` 부분 탭 들여쓰기 | 공백 4칸으로 통일 (원문도 실행은 됨) |
| 20 | 6-2 | 실행 확인 | 실행 결과 이미지 | 두 질문의 Python 쪽 출력, LLM 요청 4회, 2강 수치와 일치 |
| 21 | 6-2 | 보충 | (없음) | 2강 2절 6번 코드와 달라진 점 비교표 |
| 22 | 6-3 ② | 보충 | (없음) | `isoformat()` 재비교가 필요한 이유 (`"20261001"`도 통과) |
| 23 | 6-3 ⑧ | 보충 | (없음) | 라운드별 `tool_choice` 표, 도구 최대 3번, 마지막 `print`는 안전장치 |
| 24 | 6-3 ⑧ | 실행 확인 | (없음) | 매번 도구를 요청하는 가짜 응답으로 반복 제한·깨진 인수 처리 확인 |
| 25 | 6-4 | 실행 확인 | 예상 결과 1가지 | 잘못된 입력 9가지의 실제 결과표, 영어 메시지·URL 노출, 미래 날짜 사전 차단 |
| 26 | 7절 | 실행 확인 | (없음) | 10월 1~3일 0.0mm vs 1~7일 5.2mm, 형식 검사로 못 잡는 오류 |
| 27 | 7절 끝 | 보충 | (없음) | 결과에 기간을 포함하는 것이 매개변수 오류 발견에 도움, `get_daily_weather`에는 기간 필드 없음 |
