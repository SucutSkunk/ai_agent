# 비동기식 프로그래밍과 데코레이터

> 구분: 참고자료
>
> ✏️ 표시는 원문을 수정하거나 보충한 부분입니다. 전체 수정 내역은 문서 끝에 있습니다.

앞선 Python 실습에서는 대부분 다음과 같이 함수를 정의하고 호출했습니다.

```python
def calculate_total(price, quantity):
    return price * quantity

result = calculate_total(10000, 2)

print(result)
```

하지만 MCP와 LLM 오케스트레이션 실습에서는 다음과 같은 코드를 사용했습니다.

```python
async def main():
    async with Client(server) as mcp_client:
        ...

asyncio.run(main())
```

또한 MCP Server에서는 다음과 같은 코드를 작성했습니다.

```python
@mcp.tool()
def lookup_order(order_id: str) -> dict:
    ...
```

기존 Python 코드와 비교하면 `async`, `await`, `async with`, `@` 등의 문법이 추가되었습니다.

이러한 문법은 각각 다음 개념과 관련이 있습니다.

| 문법 | 관련 개념 | 주요 역할 |
| --- | --- | --- |
| `async def` | 비동기 프로그래밍 | 비동기 함수 정의 |
| `await` | 비동기 프로그래밍 | 비동기 작업의 결과 기다리기 |
| `asyncio.run()` | 비동기 프로그래밍 | 비동기 프로그램 실행 |
| `asyncio.gather()` | 비동기 프로그래밍 | 여러 작업을 동시에 진행 |
| `async with` | 비동기 프로그래밍 | 비동기 연결·자원 관리 |
| `@decorator` | 데코레이터 | 함수에 공통 기능 적용 |
| `@mcp.tool()` | 데코레이터 | 함수를 MCP 도구로 등록 |

> ✏️ **[보충]** [3장 참고자료: MCP를 위한 사전지식](../03_mcp/01_ref_mcp_prerequisites.md) 7-3절에서 간단히 본 비동기 문법과 데코레이터를 자세히 다루는 자료입니다.

앞선 3장 실습에서 사용한 MCP 라이브러리의 Client는 비동기 방식으로 구현되어 있습니다.

따라서 실제 MCP 코드를 이해하기 위해서는 비동기 프로그래밍에 대한 이해가 필요합니다.

이번 자료에서는 비동기 프로그래밍과 데코레이터의 개념을 간단한 Python 예제부터 살펴보고, 앞서 작성했던 MCP 및 LLM 오케스트레이션 코드에 어떻게 활용되었는지 확인하겠습니다.

---

# Chapter 1. Python 비동기 프로그래밍

## 1. 동기와 비동기 프로그램의 이해

### 1-1. 동기 프로그램이란?

일반적인 Python 프로그램에서는 코드를 작성한 순서대로 실행합니다.

예를 들어 다음과 같은 업무를 생각해 보겠습니다.

이커머스 기업에서 고객 상담을 위해 세 가지 데이터를 조회해야 합니다.

1. 고객 정보 조회
2. 주문 정보 조회
3. 상품 정보 조회

각 조회 작업에는 1초가 걸린다고 가정하겠습니다.

동기 프로그램에서 세 작업을 순서대로 실행하면 다음과 같습니다.

```text
고객 정보 조회 ── 1초 ── 완료
                       ↓
주문 정보 조회 ── 1초 ── 완료
                       ↓
상품 정보 조회 ── 1초 ── 완료

전체 약 3초
```

첫 번째 조회가 끝난 뒤 두 번째 조회를 시작하고, 두 번째 조회가 끝난 뒤 세 번째 조회를 시작합니다.

### 1-2. 동기 프로그램 코드

```python
import time

def get_customer():
    print("고객 정보 조회 시작")

    time.sleep(1)

    print("고객 정보 조회 완료")

def get_order():
    print("주문 정보 조회 시작")

    time.sleep(1)

    print("주문 정보 조회 완료")

def get_product():
    print("상품 정보 조회 시작")

    time.sleep(1)

    print("상품 정보 조회 완료")

start = time.perf_counter()

get_customer()
get_order()
get_product()

elapsed = time.perf_counter() - start

print(f"전체 실행 시간: {elapsed:.2f}초")
```

**실행 결과 예시**

```text
고객 정보 조회 시작
고객 정보 조회 완료
주문 정보 조회 시작
주문 정보 조회 완료
상품 정보 조회 시작
상품 정보 조회 완료
전체 실행 시간: 3.00초
```

`time.sleep(1)`은 실행을 약 1초 동안 멈추는 함수입니다.

이 예제에서는 외부 시스템의 응답을 기다리는 상황을 단순하게 재현했습니다.

### 1-3. 비동기 프로그램이란?

비동기 프로그래밍은 작업의 완료를 기다리는 동안 다른 작업을 진행할 수 있도록 구성하는 방식입니다.

앞선 세 가지 조회 작업이 서로 독립적이라면 다음과 같이 실행할 수 있습니다.

```text
시간 →

고객 정보 조회  ───────────── 완료
주문 정보 조회  ───────────── 완료
상품 정보 조회  ───────────── 완료

전체 약 1초
```

세 작업이 완전히 동일한 순간에 실행된다는 의미보다는, 각 작업이 외부 응답을 기다리는 동안 다른 작업을 진행할 수 있다는 의미입니다.

비동기 프로그래밍은 특히 다음과 같은 작업에서 유용합니다.

- 외부 API 요청
- 데이터베이스 조회
- 네트워크 통신
- 파일 입출력
- LLM API 호출
- MCP Server와의 통신

이러한 작업들은 CPU에서 계산하는 시간뿐 아니라 외부 시스템의 응답을 기다리는 시간이 발생할 수 있습니다.

### 1-4. 동기와 비동기의 차이

| 구분 | 동기 방식 | 비동기 방식 |
| --- | --- | --- |
| 기본 특징 | 작업의 완료를 기다리며 순서대로 실행 | 대기하는 동안 다른 작업 진행 가능 |
| 프로그램 흐름 | 상대적으로 단순 | 실행 흐름 관리 필요 |
| 외부 요청 처리 | 요청 순서대로 처리 가능 | 독립적인 요청을 동시 진행 가능 |
| 대표적인 Python 문법 | `def` | `async def`, `await` |
| 주로 유용한 상황 | 간단한 순차 작업 | 네트워크·API 등 입출력 대기가 많은 작업 |

**비동기 프로그래밍의 핵심은 모든 코드를 더 빠르게 실행하는 것이 아니라, 기다리는 시간을 다른 작업에 활용할 수 있다는 점입니다.**

---

## 2. async def와 await 이해하기

### 2-1. 일반 함수와 비동기 함수

일반적인 Python 함수는 다음과 같이 정의합니다.

```python
def greeting():
    print("안녕하세요.")

greeting()
```

이번에는 `async def`를 사용하겠습니다.

```python
async def greeting():
    print("안녕하세요.")
```

`async def`는 코루틴 함수(Coroutine Function)를 정의하는 문법입니다.

코루틴 함수는 비동기 실행에 사용할 수 있는 함수를 의미합니다.

### 2-2. 비동기 함수는 호출만으로 실행될까?

다음 코드를 실행해 보겠습니다.

```python
import asyncio

async def greeting():
    print("안녕하세요.")
    return "완료"

coroutine = greeting()

print(type(coroutine).__name__)

result = asyncio.run(coroutine)

print(result)
```

**실행 결과**

```text
coroutine
안녕하세요.
완료
```

`greeting()`을 호출하면 함수 본문이 즉시 실행되는 대신 코루틴 객체가 생성됩니다.

코루틴 객체를 실제로 실행하려면 `await`하거나, Task로 예약하거나, `asyncio.run()` 등을 이용해야 합니다.

### 2-3. asyncio.run()이란?

`asyncio.run()`은 비동기 프로그램을 실행하기 위한 대표적인 진입점입니다.

```python
import asyncio

async def main():
    print("프로그램 실행")

asyncio.run(main())
```

**실행 결과**

```text
프로그램 실행
```

`asyncio.run()`은 이벤트 루프(Event Loop)를 준비하고 전달된 코루틴을 실행하며, 실행 종료 후 필요한 정리 작업을 수행합니다.

이벤트 루프는 비동기 작업의 실행과 대기, 재개 등을 관리하는 구성 요소입니다.

일반적인 Python Script에서는 다음 구조를 자주 사용합니다.

> ✏️ **[보충]** 노트북(`.ipynb`)은 이미 이벤트 루프가 돌고 있어 `asyncio.run()`을 쓰면 `RuntimeError`가 납니다. 이 자료의 예제를 노트북에서 실행할 때는 `asyncio.run(main())` 대신 `await main()`을 씁니다. 아래 구조는 `.py` 파일용입니다.

```python
if __name__ == "__main__":
    asyncio.run(main())
```

### 2-4. await란?

`await`는 비동기 작업의 결과를 기다릴 때 사용하는 문법입니다.

```python
import asyncio

async def get_order():
    print("주문 조회 시작")

    await asyncio.sleep(1)

    print("주문 조회 완료")

    return {
        "order_id": "A100",
        "status": "배송 완료"
    }

async def main():
    result = await get_order()

    print(result)

asyncio.run(main())
```

**실행 결과**

```text
주문 조회 시작
주문 조회 완료
{'order_id': 'A100', 'status': '배송 완료'}
```

여기서 다음 코드가 중요합니다.

```python
result = await get_order()
```

`get_order()`는 비동기 함수입니다.

`await`를 사용하여 함수의 실행 결과가 준비될 때까지 기다린 뒤 반환값을 `result`에 저장합니다. `get_order()` 에 await을 제거하면 별도로 비동기식 함수를 실행하도록 하는 부분이 없어 함수 자체를 실행하지 않습니다.

> ✏️ **[실행 확인]** `await`를 빼고 실행하면 오류로 멈추지 않습니다. 주문 데이터 대신 `<coroutine object get_order at 0x...>`가 출력되고, `RuntimeWarning: coroutine 'get_order' was never awaited` 경고가 나옵니다.

다만 **`await`를 사용했다고 해서 여러 작업이 자동으로 동시에 실행되는 것은 아닙니다.**

---

## 3. 비동기 함수의 순차 실행과 동시 실행

### 3-1. 비동기 함수를 순차 실행하는 경우

다음 코드를 살펴보겠습니다.

비동기 함수도 `await`를 사용하여 앞선 작업의 완료를 기다린 후 다음 작업을 호출하도록 작성하면 순차적으로 실행됩니다.

```python
import asyncio
import time

async def fetch_data(name):
    print(f"{name} 조회 시작")

    await asyncio.sleep(1)

    print(f"{name} 조회 완료")

    return f"{name} 데이터"

async def main():
    start = time.perf_counter()

    customer = await fetch_data("고객")
    order = await fetch_data("주문")
    product = await fetch_data("상품")

    print(customer, order, product)

    elapsed = time.perf_counter() - start

    print(f"실행 시간: {elapsed:.2f}초")

asyncio.run(main())
```

**실행 결과**

```text
고객 조회 시작
고객 조회 완료
주문 조회 시작
주문 조회 완료
상품 조회 시작
상품 조회 완료
고객 데이터 주문 데이터 상품 데이터
실행 시간: 3.02초
```

비동기 함수이지만 세 작업은 순차적으로 실행됩니다.

첫 번째 `await`의 결과가 준비된 뒤 두 번째 함수가 실행되기 때문입니다.

### 3-2. asyncio.gather()로 동시 실행하기

이번에는 세 작업을 함께 실행해 보겠습니다.

```python
import asyncio
import time

async def fetch_data(name):
    print(f"{name} 조회 시작")

    await asyncio.sleep(1)

    print(f"{name} 조회 완료")

    return f"{name} 데이터"

async def main():
    start = time.perf_counter()

    results = await asyncio.gather(
        fetch_data("고객"),
        fetch_data("주문"),
        fetch_data("상품")
    )

    print(results)

    elapsed = time.perf_counter() - start

    print(f"실행 시간: {elapsed:.2f}초")

asyncio.run(main())
```

**실행 결과**

```text
고객 조회 시작
주문 조회 시작
상품 조회 시작
고객 조회 완료
주문 조회 완료
상품 조회 완료
['고객 데이터', '주문 데이터', '상품 데이터']
실행 시간: 1.01초
```

`asyncio.gather()`는 여러 비동기 작업을 동시에 진행하고, 해당 작업들의 결과를 모아서 반환합니다.

이번 예제에서는 각 작업이 1초 동안 대기하므로 전체 실행 시간을 약 1초로 줄일 수 있습니다.

실제 실행 시간은 시스템 환경에 따라 달라질 수 있습니다.

### 3-3. 두 방식 비교

| 구분 | 순차 실행 | 동시 실행 |
| --- | --- | --- |
| 실행 코드 | `await A()` 후 `await B()` | `await asyncio.gather(A(), B())` |
| 작업 관계 | 앞선 작업이 끝난 뒤 다음 작업 실행 | 독립적인 작업을 함께 진행 |
| 세 요청의 예상 소요 시간 | 약 3초 | 약 1초 |
| 주의할 점 | 독립적인 요청도 순차 대기 | 작업 사이의 의존성 확인 필요 |

---

### 3-4. MCP 도구 동시 실행하기

앞선 3장 MCP 실습에서도 `async def`와 `await`를 사용하여 비동기 방식으로 코드를 작성했습니다.

다만 `asyncio.gather()`를 사용하지 않고 대부분의 작업을 순차적으로 실행했습니다.

그렇다면 굳이 비동기 방식으로 코드를 작성할 필요가 있었을까요?

기존 MCP 실습에서 사용한 MCP 라이브러리의 Client 자체가 비동기 방식으로 구현되어 있기 때문에, 해당 기능을 사용하기 위해 우리도 비동기 방식으로 코드를 작성한 것입니다.

또한 기존 실습에서는 LLM이 도구를 선택해야 해당 도구를 실행할 수 있고, 도구 실행 결과가 있어야 LLM이 최종 답변을 생성할 수 있었습니다.

이처럼 앞선 작업의 결과가 필요한 경우에는 순차적으로 실행하는 것이 적절합니다.

그렇다면 다음과 같은 상황에서는 어떨까요?

사용자가 서로 다른 주문 3건에 대한 정보를 요청했다고 가정하겠습니다.

각각의 주문 정보를 조회하는 과정에서 다른 주문의 조회 결과가 필요하지 않으므로 `asyncio.gather()`를 활용할 수 있습니다.

직접 코드를 작성하여 실행 시간을 비교해 보겠습니다.

#### ① 실습 환경 준비

이번 실습에서는 다음 두 개의 Python 파일을 동일한 디렉터리에 생성하겠습니다.

새로운 환경에서 진행하는 경우 다음 라이브러리를 설치합니다.

```bash
uv add "mcp>=2,<3"
```

> ✏️ **[보충]** 이 프로젝트에는 `mcp` 2.3.0이 이미 설치되어 있어 생략해도 됩니다.

#### ② MCP Server 작성하기

`order_server.py` 파일을 생성하고 다음 코드를 작성합니다.

```python
import asyncio

from mcp.server import MCPServer

mcp = MCPServer("order-server")

# 주문 데이터
ORDERS = {
    "A100": "배송 완료",
    "A101": "배송 중",
    "A102": "상품 준비 중",
}

# 주문 정보 조회 도구
@mcp.tool()
async def lookup_order(order_id: str) -> str:
    """주문번호로 배송 상태를 조회합니다."""

    await asyncio.sleep(1)

    status = ORDERS.get(order_id, "주문 정보 없음")

    return f"{order_id} - {status}"

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

기존 MCP Server 실습 코드와 비교하면 다음 부분이 변경되었습니다.

```python
@mcp.tool()
async def lookup_order(order_id: str) -> str:
```

주문 정보 조회 도구를 비동기 함수로 정의했습니다.

또한 실제 외부 시스템에서 주문 정보를 조회하는 데 1초가 소요되는 상황을 가정하여 다음 코드를 추가했습니다.

```python
await asyncio.sleep(1)
```

#### ③ MCP Client 작성하기

`order_client.py` 파일을 생성하고 다음 코드를 작성합니다.

```python
import asyncio
import sys
import time

from pathlib import Path
from mcp import Client, StdioServerParameters

# MCP Server 실행 정보
server = StdioServerParameters(
    command=sys.executable,
    args=[str(Path(__file__).with_name("order_server.py"))],
)

async def main():

    async with Client(server) as client:

        # 1. 순차 실행
        print("[순차 실행]")

        start = time.perf_counter()

        order1 = await client.call_tool(
            "lookup_order",
            {"order_id": "A100"}
        )

        order2 = await client.call_tool(
            "lookup_order",
            {"order_id": "A101"}
        )

        order3 = await client.call_tool(
            "lookup_order",
            {"order_id": "A102"}
        )

        elapsed = time.perf_counter() - start

        for order in (order1, order2, order3):
            print(order.content[0].text)

        print(f"실행 시간: {elapsed:.2f}초")

        # 2. 동시 실행
        print("\n[동시 실행]")

        start = time.perf_counter()

        orders = await asyncio.gather(
            client.call_tool("lookup_order", {"order_id": "A100"}),
            client.call_tool("lookup_order", {"order_id": "A101"}),
            client.call_tool("lookup_order", {"order_id": "A102"}),
        )

        elapsed = time.perf_counter() - start

        for order in orders:
            print(order.content[0].text)

        print(f"실행 시간: {elapsed:.2f}초")

if __name__ == "__main__":
    asyncio.run(main())
```

#### ④ 코드 실행하기

터미널에서 다음 명령어를 실행합니다.

```bash
uv run order_client.py
```

기존 MCP 실습과 동일하게 STDIO 방식으로 연결하므로 MCP Server를 별도로 실행할 필요는 없습니다.

#### ⑤ 실행 결과 비교

| 구분 | 순차 실행 | 동시 실행 |
| --- | --- | --- |
| MCP Server 수 | 1개 | 1개 |
| MCP Client 연결 수 | 1개 | 1개 |
| 주문 조회 건수 | 3건 | 3건 |
| 주문별 대기 시간 | 1초 | 1초 |
| 전체 실행 시간 | 약 3초 | 약 1초 |

동일한 MCP Server에 동일한 도구 실행 요청을 3번 전달했지만, 실행 방식에 따라 전체 소요 시간에 차이가 발생하는 것을 확인할 수 있습니다.

다만 실제 실행 시간은 MCP Server의 구현 방식과 외부 시스템의 처리 환경에 따라 달라질 수 있습니다.

> ✏️ **[실행 확인]** 도구를 일반 `def`와 `time.sleep(1)`로 바꿔도 동시 실행은 약 1초였습니다(`mcp` 2.3.0). 기존 실습의 동기 도구도 `gather()`로 함께 호출할 수 있다는 뜻입니다. 반대로 `async def` 도구 안에서 `time.sleep()` 같은 동기 대기를 쓰면 5-1에서 볼 블로킹에 해당하므로 피해야 합니다.

이처럼 LLM 오케스트레이션을 구성하는 과정에서도 **앞선 작업의 결과가 필요한지, 각각의 작업을 독립적으로 수행할 수 있는지를 고려하여 순차 실행과 동시 실행을 적절하게 활용할 수 있습니다.**

**실행 결과**

```text
[순차 실행]
A100 - 배송 완료
A101 - 배송 중
A102 - 상품 준비 중
실행 시간: 3.19초

[동시 실행]
A100 - 배송 완료
A101 - 배송 중
A102 - 상품 준비 중
실행 시간: 1.01초
```

---

## 4. 어떤 작업을 동시에 실행할 수 있을까?

### 4-1. 독립적인 작업

다음 사용자 요청을 생각해 보겠습니다.

> 주문번호 A100의 배송 상태와 회사의 반품 규정을 함께 알려주세요.

배송 상태 조회와 반품 규정 검색은 서로 독립적으로 수행할 수 있습니다.

따라서 다음과 같이 구성할 수 있습니다.

```python
import asyncio

async def get_order():
    await asyncio.sleep(1)
    return "주문 A100: 배송 완료"

async def get_policy():
    await asyncio.sleep(1)
    return "미사용 상품: 수령일로부터 7일 이내 반품 가능"

async def main():
    order, policy = await asyncio.gather(
        get_order(),
        get_policy()
    )

    print(order)
    print(policy)

asyncio.run(main())
```

**실행 결과**

```text
주문 A100: 배송 완료
미사용 상품: 수령일로부터 7일 이내 반품 가능
```

두 작업은 서로의 결과를 필요로 하지 않습니다.

따라서 동시에 진행할 수 있습니다.

### 4-2. 이전 결과가 필요한 작업

다음 요청은 어떨까요?

> 주문번호 A100의 상품 정보를 조회한 뒤, 해당 상품의 반품 규정을 확인해 주세요.

이 경우 먼저 주문 정보를 확인해야 어떤 상품의 규정을 검색할지 결정할 수 있습니다.

따라서 다음과 같은 순서가 필요할 수 있습니다.

```text
주문 정보 조회
    ↓
주문한 상품 확인
    ↓
해당 상품의 반품 규정 검색
    ↓
최종 답변
```

코드에서는 다음과 같이 작성할 수 있습니다.

```python
import asyncio

async def get_order():
    await asyncio.sleep(1)

    return {
        "order_id": "A100",
        "category": "운동화"
    }

async def get_policy(category):
    await asyncio.sleep(1)

    return f"{category}: 미사용 상품은 7일 이내 반품 가능"

async def main():
    order = await get_order()

    policy = await get_policy(
        order["category"]
    )

    print(policy)

asyncio.run(main())
```

**실행 결과**

```text
운동화: 미사용 상품은 7일 이내 반품 가능
```

이 경우 `get_policy()`는 주문 조회 결과를 입력으로 받습니다.

따라서 주문 조회가 완료된 뒤 실행해야 합니다.

**비동기 프로그래밍을 사용할 때도 어떤 작업이 독립적이고 어떤 작업이 이전 결과에 의존하는지 구분해야 합니다.**

---

## 5. 비동기 프로그램에서 주의할 점

앞서 우리는 `async def`를 사용하여 비동기 함수를 정의하고, `asyncio.gather()`를 사용하여 여러 작업을 동시에 진행하는 방법을 학습했습니다.

그렇다면 비동기 함수를 정의하고 `asyncio.gather()`를 사용하면 항상 여러 작업을 동시에 진행할 수 있을까요?

비동기 프로그램에서는 **함수 내부에서 어떤 방식으로 작업을 수행하는지도 중요합니다.**

### 5-1. time.sleep()과 asyncio.sleep()

앞선 1~4절 예제에서는 대기 시간을 표현하기 위해 다음 두 가지 코드를 사용했습니다.

```python
time.sleep(1)
```

```python
await asyncio.sleep(1)
```

두 코드 모두 약 1초 동안 대기하지만, 대기하는 동안 다른 작업을 진행할 수 있는지에 차이가 있습니다.

#### ① time.sleep()을 사용하는 경우

다음 코드를 실행해 보겠습니다.

```python
import asyncio
import time

async def fetch_data(name):
    print(f"{name} 조회 시작")

    time.sleep(1)

    print(f"{name} 조회 완료")

    return f"{name} 데이터"

async def main():
    start = time.perf_counter()

    results = await asyncio.gather(
        fetch_data("고객"),
        fetch_data("주문"),
        fetch_data("상품")
    )

    print(results)

    elapsed = time.perf_counter() - start

    print(f"실행 시간: {elapsed:.2f}초")

asyncio.run(main())
```

**실행 결과**

```text
고객 조회 시작
고객 조회 완료
주문 조회 시작
주문 조회 완료
상품 조회 시작
상품 조회 완료
['고객 데이터', '주문 데이터', '상품 데이터']
실행 시간: 3.00초
```

앞선 3-2 예제와 동일하게 `async def`를 사용하여 비동기 함수를 정의하고, `asyncio.gather()`를 사용하여 세 작업을 함께 실행하도록 구성했습니다.

그런데 전체 실행 시간은 약 3초가 걸렸습니다.

그 이유는 다음 코드에 있습니다.

```python
time.sleep(1)
```

`time.sleep()`은 동기 방식으로 대기하는 함수입니다.

현재 예제에서는 고객 조회 작업이 1초 동안 대기하는 동안 주문 조회와 상품 조회도 진행할 수 없습니다.

따라서 세 작업이 결과적으로 순차 실행됩니다.

| 시간 | 고객 조회 | 주문 조회 | 상품 조회 |
| --- | --- | --- | --- |
| 0~1초 | 조회 및 대기 | 실행 대기 | 실행 대기 |
| 1~2초 | 완료 | 조회 및 대기 | 실행 대기 |
| 2~3초 | 완료 | 완료 | 조회 및 대기 |
| 3초 | 완료 | 완료 | 완료 |

이처럼 특정 작업이 수행되는 동안 다른 작업의 진행까지 막는 동작을 블로킹(Blocking)이라고 합니다.

#### ② asyncio.sleep()을 사용하는 경우

이번에는 앞선 코드에서 한 줄만 변경해 보겠습니다.

```python
# 기존 코드
time.sleep(1)

# 변경 코드
await asyncio.sleep(1)
```

```python
import asyncio
import time

async def fetch_data(name):
    print(f"{name} 조회 시작")

    await asyncio.sleep(1)

    print(f"{name} 조회 완료")

    return f"{name} 데이터"

async def main():
    start = time.perf_counter()

    results = await asyncio.gather(
        fetch_data("고객"),
        fetch_data("주문"),
        fetch_data("상품")
    )

    print(results)

    elapsed = time.perf_counter() - start

    print(f"실행 시간: {elapsed:.2f}초")

asyncio.run(main())
```

**실행 결과**

```text
고객 조회 시작
주문 조회 시작
상품 조회 시작
고객 조회 완료
주문 조회 완료
상품 조회 완료
['고객 데이터', '주문 데이터', '상품 데이터']
실행 시간: 1.01초
```

이번에는 전체 실행 시간이 약 1초로 단축되었습니다.

`await asyncio.sleep(1)`은 현재 작업이 1초 동안 대기하는 동안 다른 비동기 작업을 진행할 수 있도록 합니다.

따라서 고객 조회 작업이 완료되기를 기다리는 동안 주문 조회와 상품 조회도 함께 진행할 수 있습니다.

| 시간 | 고객 조회 | 주문 조회 | 상품 조회 |
| --- | --- | --- | --- |
| 0~1초 | 조회 및 대기 | 조회 및 대기 | 조회 및 대기 |
| 1초 | 완료 | 완료 | 완료 |

#### ③ 두 함수의 차이

| 구분 | `time.sleep(1)` | `await asyncio.sleep(1)` |
| --- | --- | --- |
| 대기 방식 | 동기 방식 | 비동기 방식 |
| 대기 시간 | 1초 | 1초 |
| 대기 중 다른 비동기 작업 진행 | 불가능 | 가능 |
| 세 작업을 함께 실행한 경우 | 약 3초 | 약 1초 |

> 💡 비동기 함수를 정의하고 `asyncio.gather()`를 사용하더라도 함수 내부에서 다른 작업의 진행을 막는 코드가 실행되면 동시 실행의 효과를 얻기 어려울 수 있습니다.
>
> 따라서 비동기 함수 내부에서 사용하는 함수의 동작 방식도 확인해야 합니다.

---

### 5-2. 비동기 함수 안에서 동기 함수를 호출한다면?

앞선 예제에서는 `time.sleep()`을 `asyncio.sleep()`으로 변경하여 문제를 해결했습니다.

하지만 실제 프로그램을 개발하다 보면 다음과 같은 상황이 발생할 수 있습니다.

- 기존에 작성한 동기 함수를 그대로 사용해야 하는 경우
- 사용 중인 라이브러리가 비동기 함수를 제공하지 않는 경우
- 파일 읽기나 외부 API 호출에 시간이 오래 걸리는 경우

이러한 경우에는 어떻게 해야 할까요?

#### ① 기존 동기 함수 사용하기

파일에서 데이터를 읽어오는 함수가 있다고 가정하겠습니다.

```python
import time

def read_file():
    print("파일 읽기 시작")

    time.sleep(1)

    print("파일 읽기 완료")

    return "파일 데이터"
```

파일을 읽어오는 데 1초가 소요되는 상황을 `time.sleep(1)`로 재현했습니다.

이번에는 주문 정보를 조회하는 비동기 함수도 준비하겠습니다.

```python
import asyncio

async def get_order():
    print("주문 조회 시작")

    await asyncio.sleep(1)

    print("주문 조회 완료")

    return "주문 데이터"
```

파일 읽기와 주문 조회는 서로 독립적인 작업이므로 두 작업을 함께 진행하려고 합니다.

#### ② 기존 동기 함수를 비동기 함수 안에서 호출하기

```python
import asyncio
import time

def read_file():
    print("파일 읽기 시작")

    time.sleep(1)

    print("파일 읽기 완료")

    return "파일 데이터"

async def get_file():
    result = read_file()

    return result

async def get_order():
    print("주문 조회 시작")

    await asyncio.sleep(1)

    print("주문 조회 완료")

    return "주문 데이터"

async def main():
    start = time.perf_counter()

    file_data, order_data = await asyncio.gather(
        get_file(),
        get_order()
    )

    print(file_data)
    print(order_data)

    elapsed = time.perf_counter() - start

    print(f"실행 시간: {elapsed:.2f}초")

asyncio.run(main())
```

**실행 결과**

```text
파일 읽기 시작
파일 읽기 완료
주문 조회 시작
주문 조회 완료
파일 데이터
주문 데이터
실행 시간: 2.00초
```

다음 함수를 살펴보겠습니다.

```python
async def get_file():
    result = read_file()

    return result
```

`get_file()`은 비동기 함수이지만 내부에서 호출하는 `read_file()`은 동기 함수입니다.

따라서 위 실행 예시에서는 `read_file()`이 파일을 읽는 동안 주문 조회 작업을 진행할 수 없습니다.

**기존 동기 함수를 비동기 함수 내부에서 호출한다고 해서 해당 동기 함수의 실행 방식까지 자동으로 변경되지는 않습니다.**

#### ③ 동기 함수에 await를 사용하면 될까?

앞선 코드에서 `get_file()` 함수를 다음과 같이 변경한 후 전체 코드를 다시 실행해 보겠습니다.

```python
async def get_file():
    result = await read_file()

    return result
```

하지만 해당 코드를 실행하면 오류가 발생합니다.

**실행 결과**

```text
TypeError: 'str' object can't be awaited
```

`await`를 사용한다고 해서 기존 동기 함수가 비동기 함수로 변경되는 것은 아닙니다.

> ✏️ **[보충]** 원문은 여기서 끝나지만, 동기 함수를 그대로 써야 할 때는 `asyncio.to_thread()`로 **별도 스레드**에서 실행하면 됩니다.
>
> ```python
> async def get_file():
>     result = await asyncio.to_thread(read_file)
>
>     return result
> ```
>
> ② 코드에서 이 부분만 바꿔 실행하면 전체 시간이 2.01초에서 1.02초로 줄어듭니다. `read_file()`이 아니라 괄호 없이 **함수 자체**를 넘기는 점에 주의합니다. 파일 읽기나 API 호출처럼 기다리는 작업에 알맞고, CPU 계산이 오래 걸리는 작업은 일반적으로 이 방법으로 빨라지지 않습니다.

---

## 6. async with의 이해

### 6-1. with 문이란?

Python에서는 다음과 같은 문법을 사용한 적이 있습니다.

```python
with open("example.txt", "w", encoding="utf-8") as file:
    file.write("안녕하세요.")
```

`with` 문은 파일과 같은 자원을 사용하는 동안 필요한 실행 환경을 관리하고, 블록이 끝날 때 정리하도록 구성하는 문법입니다.

### 6-2. async with란?

`async with`는 비동기 자원 관리에 사용하는 문법입니다.

예를 들어 MCP Client는 Server에 연결하고, 도구를 호출한 뒤, 연결을 정리해야 합니다.

```python
async with Client(server) as mcp_client:
    result = await mcp_client.call_tool(
        "lookup_order",
        {"order_id": "A100"}
    )
```

이 코드에서는 다음과 같은 과정을 수행합니다.

```text
MCP Client 준비
    ↓
async with 진입
    ↓
MCP Server 연결
    ↓
도구 실행 요청
    ↓
결과 수신
    ↓
async with 종료
    ↓
연결 정리
```

일반적인 `with`와 `async with`의 차이는 자원을 준비하고 정리하는 과정 자체에서도 비동기 작업을 수행할 수 있다는 점입니다.

### 6-3. 실행 가능한 async with 예제

Python 3.11 이상에서 제공하는 `asyncio.timeout()`을 이용하여 비동기 작업의 실행 시간을 제한해 보겠습니다.

```python
import asyncio

async def main():
    async with asyncio.timeout(2):
        print("작업 시작")

        await asyncio.sleep(1)

        print("작업 완료")

asyncio.run(main())
```

**실행 결과**

```text
작업 시작
작업 완료
```

`asyncio.timeout(2)`는 해당 블록의 비동기 작업에 시간 제한을 설정합니다.

이번에는 작업이 약 1초 만에 끝나므로 정상적으로 완료됩니다.

> ✏️ **[실행 확인]** `asyncio.sleep(3)`으로 바꾸면 2초가 지났을 때 작업이 취소되고 `TimeoutError`가 발생합니다.

**MCP에서 `async with`가 등장하는 이유는 Client 연결과 같은 비동기 자원을 안전하게 관리하기 위해서입니다.**

---

# Chapter 2. Python 데코레이터

## 7. 데코레이터의 이해

### 7-1. 데코레이터란?

데코레이터(Decorator)는 **기존 함수를 수정하지 않고 함수에 새로운 기능을 적용하거나, 함수를 특정 시스템에 등록하는 데 사용할 수 있는 Python 기능**입니다.

예를 들어 매출 계산 함수를 작성했다고 가정하겠습니다.

```python
def calculate_sales():
    print("매출 계산 실행")

calculate_sales()
```

실행 결과는 다음과 같습니다.

```text
매출 계산 실행
```

그런데 함수가 실행될 때마다 다음 내용을 출력하고 싶다고 가정하겠습니다.

```text
함수 실행 시작
매출 계산 실행
함수 실행 완료
```

매번 함수 내부에 로그 출력 코드를 작성할 수도 있습니다.

하지만 여러 함수에서 동일한 기능이 필요하다면 공통 기능을 데코레이터로 분리할 수 있습니다.

### 7-2. 가장 간단한 데코레이터

```python
def log_decorator(func):

    def wrapper():
        print("함수 실행 시작")

        result = func()

        print("함수 실행 완료")

        return result

    return wrapper

@log_decorator
def calculate_sales():
    print("매출 계산 실행")

calculate_sales()
```

**실행 결과**

```text
함수 실행 시작
매출 계산 실행
함수 실행 완료
```

이 코드의 실행 흐름을 살펴보겠습니다.

```text
calculate_sales() 호출
    ↓
wrapper() 실행
    ↓
"함수 실행 시작" 출력
    ↓
원래 calculate_sales() 실행
    ↓
"함수 실행 완료" 출력
    ↓
결과 반환
```

데코레이터를 이용하여 원래 함수의 코드를 수정하지 않고 실행 전후에 기능을 추가했습니다.

### 7-3. @ 문법의 의미

앞선 코드는 다음과 같이 작성할 수도 있습니다.

```python
def calculate_sales():
    print("매출 계산 실행")

calculate_sales = log_decorator(calculate_sales)
```

즉, 다음 두 형태는 같은 방식으로 데코레이터를 적용합니다.

**데코레이터 문법**

```python
@log_decorator
def calculate_sales():
    ...
```

**일반 함수 호출 문법**

```python
def calculate_sales():
    ...

calculate_sales = log_decorator(calculate_sales)
```

`@`는 함수를 정의하는 과정에서 데코레이터를 적용하도록 하는 문법입니다.

---

## 8. 데코레이터의 실행 시점

데코레이터를 이해할 때는 **함수를 정의할 때와 실제로 호출할 때**를 구분해야 합니다.

다음 예제를 살펴보겠습니다.

```python
def register(func):
    print("데코레이터 적용:", func.__name__)

    return func

@register
def hello():
    print("안녕하세요.")

print("함수 정의 완료")

hello()
```

**실행 결과**

```text
데코레이터 적용: hello
함수 정의 완료
안녕하세요.
```

이 결과에서 중요한 점은 `hello()`를 호출하기 전에 이미 데코레이터가 적용되었다는 것입니다.

```text
함수 정의
    ↓
데코레이터 적용
    ↓
함수 정의 완료
    ↓
hello() 호출
    ↓
원래 함수 실행
```

따라서 데코레이터는 반드시 함수를 호출하는 순간에만 실행되는 기능이 아닙니다.

**데코레이터를 적용하는 과정은 함수 정의 시 수행되고, 실제로 감싼 함수의 실행 시점은 데코레이터 구현에 따라 달라집니다.**

이 개념은 11절에서 MCP 도구 등록을 이해할 때 중요합니다.

---

## 9. 매개변수가 있는 함수에 데코레이터 적용하기

### 9-1. *args와 **kwargs

앞선 예제의 `wrapper()`는 입력 매개변수가 없는 함수만 처리했습니다.

그렇다면 다음 함수처럼 매개변수가 있다면 어떻게 해야 할까요?

```python
def calculate_total(price, quantity):
    return price * quantity
```

여러 함수에 공통으로 적용할 수 있도록 `*args`와 `**kwargs`를 사용할 수 있습니다.

| 문법 | 의미 |
| --- | --- |
| `*args` | 위치 인수들을 모아서 전달 |
| `**kwargs` | 키워드 인수들을 모아서 전달 |

### 9-2. 함수 호출 기록 데코레이터

```python
from functools import wraps

def log_call(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        print(f"실행 함수: {func.__name__}")
        print("위치 인수:", args)
        print("키워드 인수:", kwargs)

        result = func(*args, **kwargs)

        print("반환 결과:", result)

        return result

    return wrapper

@log_call
def calculate_total(price, quantity):
    return price * quantity

calculate_total(10000, quantity=2)
```

**실행 결과**

```text
실행 함수: calculate_total
위치 인수: (10000,)
키워드 인수: {'quantity': 2}
반환 결과: 20000
```

### 9-3. functools.wraps란?

다음 코드를 확인해 보겠습니다.

```python
from functools import wraps
```

`@wraps(func)`는 데코레이터로 감싼 함수가 원래 함수의 이름이나 설명 등의 정보를 유지하도록 돕습니다.

예를 들어 다음과 같이 함수 이름을 확인할 수 있습니다.

```python
print(calculate_total.__name__)
```

**실행 결과**

```text
calculate_total
```

데코레이터를 직접 구현할 때는 일반적으로 `functools.wraps()`를 함께 사용합니다.

> ✏️ **[실행 확인]** `@wraps(func)`를 빼면 이름이 `wrapper`로 출력됩니다. MCP 도구처럼 함수 이름과 docstring을 읽어 등록하는 경우에는 이 정보가 바뀌면 도구 이름과 설명도 달라질 수 있습니다.
>
> 또한 이 데코레이터를 `async def` 함수에 붙이면 `반환 결과: <coroutine object ...>`가 출력됩니다. `func()` 호출이 코루틴 객체만 만들기 때문이며(2-2), 비동기 함수용으로는 `async def wrapper`와 `await func(...)`가 필요합니다.

---

## 10. 함수 등록 데코레이터 이해하기

앞선 데코레이터들은 기존 함수를 감싸서 실행 전후에 새로운 기능을 추가했습니다.

하지만 모든 데코레이터가 함수를 감싸는 방식으로 동작하는 것은 아닙니다.

**함수를 특정 목록에 등록하는 용도**로도 사용할 수 있습니다.

### 10-1. Python 함수 등록 예시

다음 코드를 살펴보겠습니다.

```python
# 등록된 함수를 관리할 딕셔너리
TOOLS = {}

def register_tool():

    def decorator(func):

        # 함수 이름으로 함수 등록
        TOOLS[func.__name__] = func

        return func

    return decorator

@register_tool()
def get_order(order_id):
    return {
        "order_id": order_id,
        "status": "배송 완료"
    }

@register_tool()
def get_product(product_id):
    return {
        "product_id": product_id,
        "price": 25000
    }

print(list(TOOLS.keys()))
```

**실행 결과**

```text
['get_order', 'get_product']
```

이번에는 다음처럼 등록된 함수를 이름으로 실행할 수도 있습니다.

```python
result = TOOLS["get_order"]("A100")

print(result)
```

**실행 결과**

```text
{'order_id': 'A100', 'status': '배송 완료'}
```

> ✏️ **[코드 수정]** 원문 코드는 `TOOLS"get_order"`로 되어 있어 문법 오류가 납니다. 노트 앱에서 옮기며 `["get_order"](...)`가 링크 문법으로 처리되어 사라진 것으로 보여 `TOOLS["get_order"]("A100")`으로 고쳤습니다. 인수 `"A100"`은 원문에 남아 있지 않아 다른 예제에 맞춰 채운 값입니다.

### 10-2. 등록 과정과 실행 과정 구분

```text
Python 프로그램 실행
    ↓
get_order 위의 @register_tool() 적용
    ↓
get_order 함수 등록
    ↓
다른 코드에서 함수 이름 확인
    ↓
필요한 함수 호출
    ↓
실제 get_order 실행
```

앞선 코드에서는 함수를 정의할 때 등록하지만, 실제 주문 조회는 함수를 호출했을 때 수행합니다.

이 구조는 MCP의 도구 등록을 이해하는 데 도움이 됩니다.

---

## 11. MCP에서 데코레이터 사용하기

### 11-1. @mcp.tool()

앞선 3장 MCP 실습에서는 다음과 같은 코드를 작성했습니다.

```python
from mcp.server import MCPServer

mcp = MCPServer("order-management")

@mcp.tool()
def get_order(order_id: str) -> dict:
    """주문 정보를 조회합니다."""

    return {
        "order_id": order_id,
        "status": "배송 완료"
    }

if __name__ == "__main__":
    mcp.run()
```

여기서 다음 코드가 중요합니다.

```python
@mcp.tool()
```

이 데코레이터를 이용하여 바로 아래 Python 함수를 MCP Server의 Tool로 등록합니다.

등록된 함수의 이름과 설명, 입력 매개변수 구조 등을 MCP Client가 확인할 수 있도록 SDK가 관리합니다.

### 11-2. 함수 등록과 실행의 차이

```text
MCP Server 코드 실행
    ↓
MCPServer 객체 생성
    ↓
@mcp.tool() 적용
    ↓
get_order 도구 등록
    ↓
mcp.run()
    ↓
MCP Client 요청 대기
    ↓
Client가 get_order 호출
    ↓
실제 Python 함수 실행
    ↓
결과 반환
```

따라서 `@mcp.tool()`은 도구를 등록하는 역할이며, 서버를 시작했다고 주문 조회 함수가 자동으로 호출되는 것은 아닙니다.

### 11-3. MCP의 다른 데코레이터

MCP Server에서는 Tools뿐 아니라 Resources와 Prompts도 제공할 수 있습니다.

```python
from mcp.server import MCPServer

mcp = MCPServer("retail-example")

# 1. Tool 등록
@mcp.tool()
def calculate_total(price: int, quantity: int) -> int:
    """상품의 전체 구매 금액을 계산합니다."""

    return price * quantity

# 2. Resource 등록
@mcp.resource("policy://return")
def get_return_policy() -> str:
    """반품 규정을 제공합니다."""

    return "미사용 상품은 수령 후 7일 이내 반품 가능합니다."

# 3. Prompt 등록
@mcp.prompt()
def summarize_request(text: str) -> str:
    """고객 문의 요약에 사용할 프롬프트입니다."""

    return f"다음 고객 문의를 한 문장으로 요약하세요: {text}"

if __name__ == "__main__":
    mcp.run()
```

세 가지 데코레이터의 역할은 다음과 같습니다.

| 데코레이터 | 등록 대상 | 역할 |
| --- | --- | --- |
| `@mcp.tool()` | Tool | 실행 가능한 함수 제공 |
| `@mcp.resource()` | Resource | 읽거나 참고할 수 있는 데이터 제공 |
| `@mcp.prompt()` | Prompt | 재사용 가능한 프롬프트 제공 |

MCP에서는 이러한 데코레이터를 이용하여 Python 함수의 역할을 명확하게 구분할 수 있습니다.

> ✏️ **[실행 확인]** 위 Server에 Client로 연결해 Tool `calculate_total`, Resource `policy://return`, Prompt `summarize_request`가 각각 등록되는 것을 확인했습니다.

---

# Chapter 3. 실제 LLM/MCP 코드

## 12. 실제 LLM·MCP 코드

이번에는 실제 LLM/MCP 코드를 살펴보겠습니다.

### 12-1. LLM 비동기 호출

```python
response = await llm.responses.create(
    model=MODEL,
    input=question
)
```

이 코드에서는 LLM API에 요청을 보내고 결과를 기다립니다.

`await`를 이용하여 비동기 API 호출이 완료된 뒤 `response`를 전달받습니다.

### 12-2. MCP Client 연결

```python
async with Client(server) as mcp_client:

    tools = await mcp_client.list_tools()

    result = await mcp_client.call_tool(
        "lookup_order",
        {"order_id": "A100"}
    )
```

여기서는 두 개념이 함께 활용됩니다.

**① `async with`**

MCP Client의 연결 및 정리 과정을 관리합니다.

**② `await`**

도구 목록 조회나 실제 도구 실행 요청의 결과를 기다립니다.

### 12-3. MCP Server의 도구 등록

```python
@mcp.tool()
def lookup_order(order_id: str) -> dict:
    ...
```

여기서는 데코레이터를 이용하여 Python 함수를 MCP Server의 Tool로 등록합니다.

따라서 MCP 실습 코드에서 각각의 문법은 다음 역할을 수행합니다.

| 코드 | 실제 역할 |
| --- | --- |
| `@mcp.tool()` | Python 함수를 MCP 도구로 등록 |
| `async def main()` | 비동기 실행 함수 정의 |
| `asyncio.run(main())` | 비동기 프로그램 실행 |
| `async with Client(server)` | MCP Client 연결과 정리 관리 |
| `await client.list_tools()` | 도구 목록 조회 결과 기다리기 |
| `await client.call_tool()` | 도구 실행 결과 기다리기 |

### 12-4. Agentic Workflow에서의 비동기 실행

Agentic Workflow에서도 다음과 같이 LLM 호출과 도구 실행을 연결합니다.

```text
LLM에 작업 요청
    ↓
await LLM 응답
    ↓
도구 호출 요청 확인
    ↓
실제 Python 또는 MCP 도구 실행
    ↓
await 도구 결과
    ↓
LLM에 도구 결과 전달
    ↓
추가 작업 필요 여부 판단
```

이 구조에서는 모든 작업을 동시에 실행하는 것이 목적이 아닙니다.

LLM이 이전 도구의 실행 결과를 확인해야 다음 작업을 결정할 수 있다면 필요한 순서대로 `await`해야 합니다.

반면 서로 독립적인 여러 데이터 조회가 필요하다면 `asyncio.gather()` 등의 방법으로 동시 실행을 고려할 수 있습니다.

**비동기 프로그래밍은 외부 요청과 대기 시간을 효율적으로 관리하는 방법이고, Agentic Workflow는 LLM이 다음에 수행할 작업을 판단하는 실행 구조입니다.**

두 개념은 역할이 다르지만 하나의 프로그램에서 함께 활용할 수 있습니다.

---

## 연습문제

다음 문제들을 통해 학습한 내용을 확인해보겠습니다.

### 문제 1. 동기와 비동기

다음 작업은 각각 외부 응답을 받는 데 1초가 걸립니다.

- 고객 조회
- 주문 조회
- 상품 조회

1. 세 작업을 순차적으로 실행하면 약 몇 초가 걸리나요?
2. 세 작업이 서로 독립적일 때 비동기 동시 실행을 활용하면 어떤 장점이 있나요?
3. `async def`를 사용하기만 하면 자동으로 세 작업이 동시에 실행되나요?

### 문제 2. async와 await

다음 코드를 살펴보겠습니다.

```python
async def get_order():
    return "주문 데이터"

async def main():
    result = await get_order()

    print(result)
```

1. `async def`의 역할은 무엇인가요?
2. `await get_order()`는 무엇을 의미하나요?
3. 일반적인 Python Script에서 `main()`을 실행하려면 어떤 코드를 사용할 수 있나요?

### 문제 3. 순차 실행과 동시 실행

다음 두 코드를 비교해 보겠습니다.

**코드 A**

```python
customer = await get_customer()
order = await get_order()
```

**코드 B**

```python
customer, order = await asyncio.gather(
    get_customer(),
    get_order()
)
```

1. 두 코드에서 실행 흐름에는 어떤 차이가 있나요?
2. 주문 조회 결과를 이용하여 고객을 조회해야 한다면 어떤 방식이 더 적절한가요?

### 문제 4. 데코레이터

```python
@log_call
def calculate_total(price, quantity):
    return price * quantity
```

1. `@log_call`은 어떤 역할을 하나요?
2. 원래 함수 내부에 로그 출력 코드를 직접 작성해야 하나요?
3. 데코레이터를 적용하는 과정은 함수 정의 시점과 호출 시점 중 언제 수행되나요?

### 문제 5. MCP 데코레이터

```python
@mcp.tool()
def get_order(order_id: str) -> dict:
    ...
```

1. `@mcp.tool()`의 역할은 무엇인가요?
2. 함수가 MCP 도구로 등록되면 바로 실행되나요?
3. 실제 도구 실행은 어떤 구성 요소의 요청을 통해 이루어지나요?

<details>
<summary><b>예시 답안 (클릭해서 펼치기)</b></summary>

**문제 1**

1. 약 3초입니다.
2. 기다리는 시간을 다른 작업에 활용하여 전체 처리 시간을 줄일 수 있습니다.
3. 아닙니다. 작업을 어떻게 실행하고 예약하는지에 따라 달라집니다.

**문제 2**

1. 비동기 함수를 정의합니다.
2. 비동기 작업의 실행 결과가 준비될 때까지 기다립니다.
3. `asyncio.run(main())`을 사용할 수 있습니다.

**문제 3**

1. 코드 A는 순차적으로 실행하고, 코드 B는 독립적인 두 작업을 동시 진행합니다.
2. 코드 A와 같은 순차 실행 방식이 적절합니다. 다만 현재 코드 A는 고객 정보를 먼저 조회하고 있으므로 실행 순서를 변경해야 합니다. 주문 정보를 먼저 조회한 뒤 해당 결과에서 고객 ID를 확인하여 고객 정보를 조회해야 합니다.

**문제 4**

1. 기존 함수에 공통 기능을 적용합니다.
2. 아닙니다. 데코레이터에서 공통 로그 기능을 구현할 수 있습니다.
3. 데코레이터 자체의 적용은 함수 정의 시점에 이루어집니다. 감싼 함수의 본문 실행은 실제 호출 시 이루어질 수 있습니다.

**문제 5**

1. Python 함수를 MCP 도구로 등록합니다.
2. 아닙니다. 등록과 실제 실행은 구분됩니다.
3. MCP Client가 Server에 도구 실행을 요청할 때 실행될 수 있습니다.

</details>

---

## 질문 · 더 알아볼 것



---

## ✏️ 수정 내역

개념 설명은 원문 그대로 두었습니다. 고친 것은 **문법 오류 코드 두 곳**(도입의 `async with` 들여쓰기, 10-1의 `TOOLS"get_order"`)과 지칭 표현, Notion 형식입니다. 가장 중요한 보충은 5-2 ③의 `asyncio.to_thread()`입니다. 원문은 동기 함수에 `await`를 붙이면 안 된다는 데서 끝나고 해결 방법이 없습니다.

실행 결과는 Windows, Python 3.14, `mcp` 2.3.0에서 확인했습니다(2026-12-23). 실행 시간은 환경에 따라 조금씩 다릅니다. 11-1의 Server와 12절의 코드 조각은 실행하지 않았고, 3-4의 `order_server.py`·`order_client.py`는 프로젝트 루트에 있습니다.

| # | 위치 | 종류 | 원문 | 수정 / 추가 내용 |
| --- | --- | --- | --- | --- |
| 1 | 전체 | 형식 | Notion 박스(`<aside>`)·이모지 이미지·토글 | 박스 제거, 연습문제는 섹션으로, 예시 답안은 `<details>` 블록으로 변환 |
| 2 | 전체 | 형식 | 언어 표시 없는 코드 블록 | `python` / `bash` / `text` 표시 추가 |
| 3 | 전체 | 실행 확인 | `image.png` 19곳 (이미지 없음) | 코드를 직접 실행한 출력으로 대체 |
| 4 | 도입 | **코드 수정** | `async with` 아래 `...`의 들여쓰기 누락 | 한 단계 들여쓰기 |
| 5 | 도입 | 표현 수정 | "앞선 실습에서 사용한 MCP 라이브러리" | "앞선 3장 실습에서 사용한 MCP 라이브러리" |
| 6 | 도입 | 보충 | (없음) | 3장 참고자료 7-3과의 관계 |
| 7 | 2-3 | 보충 | (없음) | 노트북에서는 `await main()` |
| 8 | 2-4 | 실행 확인 | (없음) | `await`를 뺐을 때의 실제 출력과 경고 |
| 9 | 3-4 | 표현 수정 | "앞선 MCP 실습에서도" | "앞선 3장 MCP 실습에서도" |
| 10 | 3-4 ① | 보충 | (없음) | `mcp`는 이미 설치됨 |
| 11 | 3-4 ⑤ | 실행 확인 | (없음) | 일반 `def` 도구도 동시 호출 시 약 1초 |
| 12 | 5-1 | 표현 수정 | "앞선 실습에서는 대기 시간을" | "앞선 1~4절 예제에서는 대기 시간을" |
| 13 | 5-1 ① | 표현 수정 | "앞선 실습과 동일하게" | "앞선 3-2 예제와 동일하게" |
| 14 | 5-2 ③ | 보충 | (없음) | 해결 방법 `asyncio.to_thread()` (2.01초 → 1.02초) |
| 15 | 6-3 | 실행 확인 | (없음) | 제한 시간을 넘기면 `TimeoutError` |
| 16 | 8절 | 표현 수정 | "이 개념은 나중에 MCP 도구 등록을" | "이 개념은 11절에서 MCP 도구 등록을" |
| 17 | 9-3 | 실행 확인 | (없음) | `@wraps` 유무 비교, 비동기 함수에 적용할 때의 주의점 |
| 18 | 10-1 | **코드 수정** | `TOOLS"get_order"` (문법 오류) | `TOOLS["get_order"]("A100")` (인수는 추정) |
| 19 | 10-2 | 표현 수정 | "@get_order 관련 @register_tool() 적용" | "get_order 위의 @register_tool() 적용" (`@get_order`라는 데코레이터는 없음) |
| 20 | 11-1 | 표현 수정 | "앞선 MCP 실습에서는" | "앞선 3장 MCP 실습에서는" |
| 21 | 11-3 | 실행 확인 | (없음) | 세 가지가 각각 등록됨 |
