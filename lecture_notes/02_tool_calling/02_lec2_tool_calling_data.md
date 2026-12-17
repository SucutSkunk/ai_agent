# Tool Calling을 활용한 데이터 연동

> 구분: 2장 2강
>
> ✏️ 표시는 원문을 수정하거나 보충한 부분입니다. 전체 수정 내역은 문서 끝에 있습니다.

## 학습 목표

- Python 함수와 외부 API를 이용하여 데이터를 조회하는 도구를 구현할 수 있다.
- 외부 API 요청과 응답의 기본 구조를 이해하고 필요한 데이터를 추출할 수 있다.
- Tool Calling을 이용하여 외부 데이터 조회와 처리 작업을 연결할 수 있다.
- 도구 실행 결과와 오류를 확인하고 적절하게 처리할 수 있다.

---

## 이번에 배울 것

앞선 1강에서는 Tool Schema를 정의하고, LLM이 Python 함수를 호출하도록 구성했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는" → "앞선 1강에서는" (2장 1강 내용을 가리키므로)

지금까지는 코드 내부에 미리 준비한 매출 데이터를 사용했습니다.

하지만 실제 데이터 분석 업무에서는 데이터베이스나 외부 API에서 필요한 정보를 조회하는 경우가 많습니다.

이번 강의에서는 외부 데이터 소스와 연결하는 Python 함수를 작성하고, Tool Calling을 이용하여 데이터 조회부터 처리·결과 확인까지 수행하는 방법을 학습합니다.

**1. Python 함수와 외부 API를 활용한 도구 구현**

외부 API에 데이터를 요청하고 JSON 응답을 처리하는 방법을 살펴봅니다. 조회한 데이터를 Python 함수로 분석하고 Agent가 사용할 수 있는 도구로 구성합니다.

**2. Tool Calling 기반 데이터 조회 및 처리**

LLM이 사용자 요청에 필요한 데이터 조회 도구를 선택하고, 외부 API의 데이터를 이용하여 분석 결과를 생성하도록 구현합니다.

**3. 도구 실행 결과 확인과 오류 처리**

API 요청 실패, 매개변수 오류, 데이터 누락 등 실제 도구 실행 과정에서 발생할 수 있는 문제를 확인하고 대응 방법을 학습합니다.

---

## 1. Python 함수와 외부 API를 활용한 도구 구현

이커머스 기업에서 의류 상품의 매출 변화를 분석하고 있습니다.

데이터 분석가는 특정 기간의 매출 감소가 날씨 변화와 관련이 있는지 추가로 검토하려고 합니다.

이를 위해 다음과 같은 요청을 받았습니다.

**업무 요청**

> 2026년 10월 1일부터 7일까지 서울의 일별 최고기온과 강수량을 조회하고, 해당 기간의 기상 정보를 요약해 주세요.

이 업무를 수행하려면 외부 기상 데이터를 확보해야 합니다.

하지만 현재 프로그램에는 매출 데이터만 존재하고 기상 정보는 없습니다.

따라서 외부 기상 API에 데이터를 요청해야 합니다.

이번에는 공개 기상 데이터를 제공하는 **Open-Meteo Historical Weather API**를 활용하겠습니다.

**필요한 작업**

1. 외부 API에 요청할 기간을 설정합니다.
2. API를 호출하여 기상 데이터를 조회합니다.
3. API가 반환한 JSON 데이터를 확인합니다.
4. 일별 최고기온과 강수량을 추출합니다.
5. 기간별 기상 정보를 요약합니다.

예를 들어 다음과 같은 형태의 데이터를 확보할 수 있습니다.

| 날짜 | 일최고기온(°C) | 일강수량(mm) |
| --- | --- | --- |
| 10월 1일 | API 조회값 | API 조회값 |
| 10월 2일 | API 조회값 | API 조회값 |
| 10월 3일 | API 조회값 | API 조회값 |
| ... | ... | ... |
| 10월 7일 | API 조회값 | API 조회값 |

실제 값은 API를 호출하여 확인합니다.

> ✏️ **[실행 확인]** 2026-12-17에 실제로 조회한 값은 1절 6번 실행 결과에 있습니다.

이 데이터를 Python으로 처리하면 다음 정보를 계산할 수 있습니다.

- 조회 기간의 일최고기온 평균
- 기간 중 가장 높은 기온과 해당 날짜
- 기간 전체 강수량 합계

이러한 작업을 하나의 Python 함수로 구현하면 이후 Agent의 도구로 제공할 수 있습니다.

예를 들어 사용자가 날짜를 지정하여 질문하면 LLM이 외부 기상 데이터 조회 도구를 선택하도록 구성할 수 있습니다.

**핵심 개념**

- **API(Application Programming Interface):** 프로그램이 다른 시스템의 기능이나 데이터에 접근하기 위한 인터페이스
- **HTTP 요청(HTTP Request):** 외부 서버에 데이터 조회 등의 작업을 요청하는 과정
- **API Endpoint:** 특정 API 기능에 접근하기 위한 URL
- **Query Parameter:** API 요청 시 URL을 통해 전달하는 조회 조건
- **JSON:** 프로그램 간 데이터를 주고받을 때 활용하는 구조화된 데이터 형식
- **API Response:** API 서버가 요청에 대한 처리 결과로 반환하는 데이터

### 1. Python 함수와 외부 API의 역할

앞선 실습에서는 매출 데이터를 Python 딕셔너리에 직접 작성했습니다.

예를 들어 다음과 같습니다.

```python
sales_data = {
    "의류": {
        "previous": 10000000,
        "current": 7000000
    }
}
```

이 방식은 Tool Calling의 동작 원리를 이해하는 데 적절하지만, 실제 서비스에서는 데이터가 계속 변경될 수 있습니다.

따라서 데이터가 저장된 외부 시스템에 접근하여 필요한 정보를 조회해야 합니다.

예를 들어 다음과 같은 데이터 소스를 사용할 수 있습니다.

| 데이터 소스 | 조회 방법 예시 | 활용 사례 |
| --- | --- | --- |
| CSV 파일 | Pandas | 업로드한 데이터 분석 |
| 데이터베이스 | SQL | 매출·고객 데이터 조회 |
| 외부 REST API | HTTP 요청 | 기상·환율·공공데이터 조회 |
| 사내 업무 시스템 | 제공된 API | 재고·주문·상품 정보 조회 |

외부 API를 사용하는 경우에는 다음과 같은 구조로 데이터를 확보합니다.

**처리 흐름**

`Python 프로그램 → API 요청 → 외부 서버 → API 응답 → Python 데이터 처리`

이때 LLM이 반드시 필요한 것은 아닙니다.

외부 API에 데이터를 요청하는 기능 자체는 일반적인 Python 함수로 구현할 수 있습니다.

이후 이러한 함수를 Tool Calling에 연결하면 LLM이 사용자의 요청에 따라 외부 데이터를 조회하도록 구성할 수 있습니다.

> ✏️ **[보충]** 프로젝트 폴더의 `weather_daily.csv`도 Open-Meteo에서 받은 서울 기상 데이터(일평균기온·강수량)입니다. 위 표로 보면 "CSV 파일" 방식이고, 이번 강의는 같은 종류의 데이터를 "외부 REST API" 방식으로 그때그때 조회하는 것입니다.

### 2. API 요청의 기본 구조

외부 API를 호출하려면 API가 제공하는 주소와 필요한 매개변수를 알아야 합니다.

예를 들어 Open-Meteo의 과거 기상 데이터 API 주소는 다음과 같습니다.

```text
https://archive-api.open-meteo.com/v1/archive
```

이 주소를 API Endpoint라고 합니다.

해당 API에서는 조회할 위치와 기간, 필요한 기상 데이터를 매개변수로 전달할 수 있습니다.

| 매개변수 | 의미 | 예시 |
| --- | --- | --- |
| `latitude` | 조회 위치의 위도 | 37.5665 |
| `longitude` | 조회 위치의 경도 | 126.9780 |
| `start_date` | 조회 시작일 | 2026-10-01 |
| `end_date` | 조회 종료일 | 2026-10-07 |
| `daily` | 조회할 일별 기상 변수 | `temperature_2m_max,precipitation_sum` |
| `timezone` | 날짜와 시간의 기준 시간대 | Asia/Seoul |

> ✏️ **[보충]** `timezone`은 "하루"를 어디서 끊을지 정합니다. `Asia/Seoul`이면 한국 시각 0시~24시를 하루로 묶어 최고기온과 강수량 합계를 계산합니다. 지정하지 않으면 GMT(UTC) 기준 하루로 계산되어, 한국 날짜와 9시간 어긋난 값이 나옵니다. 매출 데이터처럼 한국 날짜 기준 데이터와 비교할 때 특히 중요합니다.

이번 실습에서는 서울의 기상 데이터를 조회합니다.

실제 API 요청은 다음과 같은 형태로 구성할 수 있습니다.

```python
params = {
    "latitude": 37.5665,
    "longitude": 126.9780,
    "start_date": "2026-10-01",
    "end_date": "2026-10-07",
    "daily": "temperature_2m_max,precipitation_sum",
    "timezone": "Asia/Seoul"
}
```

여기서 `params`는 API에 전달할 조회 조건입니다.

예를 들어 시작일과 종료일을 변경하면 다른 기간의 기상 데이터를 조회할 수 있습니다.

다만 실제 API에서 어떤 매개변수를 제공하는지, 어떤 형식의 값을 허용하는지는 해당 API의 문서를 확인해야 합니다.

### 3. HTTP GET 요청과 JSON 응답

데이터를 조회하는 API에서는 HTTP GET 요청을 사용하는 경우가 많습니다.

Python에서는 `requests` 라이브러리를 이용하여 HTTP 요청을 보낼 수 있습니다.

예를 들어 다음과 같습니다.

```python
import requests

url = "https://archive-api.open-meteo.com/v1/archive"

params = {
    "latitude": 37.5665,
    "longitude": 126.9780,
    "start_date": "2026-10-01",
    "end_date": "2026-10-07",
    "daily": "temperature_2m_max,precipitation_sum",
    "timezone": "Asia/Seoul"
}

response = requests.get(
    url,
    params=params,
    timeout=15
)

response.raise_for_status()

data = response.json()

print(data.keys())
```

**코드 설명**

- `requests.get()`: 외부 API에 HTTP GET 요청을 보냅니다.
- `url`: 요청할 API 주소입니다.
- `params`: API에 전달할 조회 조건입니다.
- `timeout=15`: 서버 연결 및 응답 데이터 수신 과정에서 대기 시간을 제한합니다. 전체 API 요청이 반드시 15초 이내에 완료된다는 의미는 아닙니다.
- `raise_for_status()`: HTTP 오류 응답이 발생하면 예외를 발생시킵니다.
- `response.json()`: JSON 응답을 Python 자료구조로 변환합니다.

> ✏️ **[보충]** `params`로 넘긴 딕셔너리는 `requests`가 URL 뒤에 `?latitude=37.5665&longitude=126.978&...` 형태의 Query Parameter로 붙여 줍니다. 실제로 보낸 주소는 `print(response.url)`로 확인할 수 있습니다. 브라우저 주소창에 그 URL을 붙여 넣어도 같은 JSON이 보입니다.

성공적으로 응답받았다면 Python에서는 딕셔너리 형태로 데이터를 확인할 수 있습니다.

Open-Meteo의 일별 기상 데이터는 일반적으로 다음과 같은 구조로 제공됩니다.

```json
{
    "latitude": ...,
    "longitude": ...,
    "timezone": "Asia/Seoul",
    "daily": {
        "time": [...],
        "temperature_2m_max": [...],
        "precipitation_sum": [...]
    }
}
```

*위 구조는 응답 형식을 설명하기 위해 값을 생략한 예시입니다.*

> ✏️ **[실행 확인]** 실제 응답(2026-12-17 조회)에는 위 구조 외에 몇 가지 항목이 더 있습니다. `data.keys()`의 출력은 다음과 같습니다.
> ```text
> dict_keys(['latitude', 'longitude', 'generationtime_ms', 'utc_offset_seconds', 'timezone', 'timezone_abbreviation', 'elevation', 'daily_units', 'daily'])
> ```
> - `latitude` / `longitude`는 요청한 37.5665 / 126.978이 아니라 **37.57469 / 126.96**으로 돌아옵니다. Open-Meteo는 격자(grid) 데이터라서 요청 좌표에 가장 가까운 격자 칸의 값을 돌려주기 때문입니다. 요청 위치와 응답 위치가 조금 다를 수 있다는 것도 "응답을 그대로 믿지 말고 확인"해야 하는 예입니다.
> - `daily_units`에는 `{"time": "iso8601", "temperature_2m_max": "°C", "precipitation_sum": "mm"}`처럼 각 변수의 **단위**가 들어 있습니다. 2절 8번의 "단위 관리"에 활용할 수 있습니다.

여기서 `daily`에는 날짜와 각 기상 변수의 값이 배열로 포함됩니다.

따라서 필요한 데이터를 추출하여 Pandas DataFrame으로 변환할 수 있습니다.

> 🖼️ (원본 교안 이미지: Open-Meteo JSON 응답 구조. 노트에는 포함되지 않음)

### 4. API 응답과 필요한 데이터 추출

외부 API는 여러 정보를 반환할 수 있습니다.

하지만 분석 목적에 따라 필요한 정보만 선택하여 사용할 수 있습니다.

이번 실습에서는 다음 세 항목을 사용합니다.

- 날짜
- 일최고기온
- 일강수량

예를 들어 API 응답이 `data`에 저장되어 있다면 다음과 같이 추출할 수 있습니다.

```python
daily = data["daily"]

dates = daily["time"]
temperatures = daily["temperature_2m_max"]
precipitations = daily["precipitation_sum"]
```

이후 Pandas DataFrame으로 변환할 수 있습니다.

```python
import pandas as pd

df = pd.DataFrame({
    "date": dates,
    "max_temp_c": temperatures,
    "precipitation_mm": precipitations
})

print(df)
```

이렇게 하면 API가 반환한 JSON 데이터를 표 형태로 확인할 수 있습니다.

> 🖼️ (원본 교안 이미지: DataFrame 출력 화면. 노트에는 포함되지 않음)

실제 데이터 분석에서는 다음 사항을 함께 확인해야 합니다.

1. 필요한 필드가 응답에 존재하는가?
2. 날짜와 기상 값의 개수가 일치하는가?
3. 결측치가 존재하는가?
4. 날짜와 데이터 타입이 적절한가?
5. 요청한 기간의 데이터가 모두 포함되어 있는가?

이러한 검증을 수행하지 않으면 잘못된 데이터를 분석할 수 있습니다.

따라서 **API 호출에 성공했다는 사실과 필요한 데이터를 정상적으로 확보했다는 사실은 구분해야 합니다.**

> ✏️ **[보충]** JSON의 `null`은 Python에서 `None`이 됩니다. `pd.DataFrame()`에 `None`이 섞인 숫자 리스트를 넣으면 `NaN`으로 바뀌고, `mean()`·`sum()`은 기본적으로 `NaN`을 **조용히 건너뛰고** 계산합니다. 즉 누락값이 있어도 오류 없이 "그럴듯한" 평균이 나옵니다. 그래서 아래 6번 코드처럼 DataFrame으로 바꾸기 **전에** `None`을 직접 검사합니다.

### 5. 외부 API 조회 함수를 도구로 구성하기

앞선 코드에서는 API 요청을 직접 실행했습니다.

하지만 Agent에서 활용하려면 이를 재사용 가능한 Python 함수로 작성하는 것이 좋습니다.

예를 들어 다음과 같은 함수를 만들 수 있습니다.

**함수 이름**

`get_seoul_weather_data`

**입력**

- `start_date`: 조회 시작일
- `end_date`: 조회 종료일

**출력**

- 조회 위치
- 조회 기간
- 날짜별 최고기온
- 날짜별 강수량

이러한 함수는 입력과 출력이 명확하므로 Agent가 활용하는 도구로 제공하기 적절합니다.

또한 실제 API 주소와 위치 정보는 함수 내부에서 관리하고, Agent에는 날짜만 입력받도록 구성할 수 있습니다.

이를 통해 LLM이 임의의 API 주소나 외부 시스템을 지정하지 못하도록 제한할 수 있습니다.

### 6. Python으로 실제 외부 API 데이터 조회 및 분석 도구 구현하기

이번에는 Open-Meteo의 과거 기상 데이터 API를 사용하여 외부 데이터를 조회하고 분석하는 함수를 구현하겠습니다.

**실습 목표**

1. 외부 API 요청 함수를 작성합니다.
2. 날짜 매개변수를 검증합니다.
3. JSON 응답에서 필요한 데이터를 추출합니다.
4. Pandas로 기간별 기상 정보를 요약합니다.
5. 분석 결과를 딕셔너리 형태로 반환합니다.

이번 실습에서는 **외부 API와 Python 함수의 연동 자체**에 집중합니다.

LLM이 이러한 함수를 선택하여 실행하도록 구성하는 것은 2절에서 다룹니다.

> ✏️ **[표현 수정]** 원문 "다음 섹션에서 다룹니다" → "2절에서 다룹니다"

**실행 환경 준비**

```bash
uv add requests pandas
```

> ✏️ **[보충]** 이 프로젝트에는 `pandas`(3.1.2)가 원래 있었고, `requests`는 2026-12-17에 `uv add requests`로 추가되었습니다(`requests>=2.34.2`). `openai` 라이브러리는 내부적으로 `requests`가 아닌 다른 HTTP 라이브러리를 쓰기 때문에, `openai`를 설치했다고 `requests`가 함께 설치되지는 않습니다. 그래서 따로 추가해야 합니다.

**전체 실행 코드**

```python
from datetime import date

import pandas as pd
import requests

# 1. 외부 API 설정
API_URL = "https://archive-api.open-meteo.com/v1/archive"

# 2. 외부 API 데이터 조회 함수
def get_seoul_weather_data(
    start_date: str,
    end_date: str
) -> dict:
    """서울의 일별 최고기온과 강수량을 조회합니다."""

    # 날짜 형식과 기간 검증
    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    if start.isoformat() != start_date or end.isoformat() != end_date:
        raise ValueError(
            "날짜는 YYYY-MM-DD 형식이어야 합니다."
        )

    if start > end:
        raise ValueError(
            "시작일은 종료일보다 늦을 수 없습니다."
        )

    days = (end - start).days + 1

    if days > 31:
        raise ValueError(
            "한 번에 최대 31일까지만 조회할 수 있습니다."
        )

    # API 요청 매개변수
    params = {
        "latitude": 37.5665,
        "longitude": 126.9780,
        "start_date": start_date,
        "end_date": end_date,
        "daily": (
            "temperature_2m_max,"
            "precipitation_sum"
        ),
        "timezone": "Asia/Seoul"
    }

    # 실제 외부 API 요청
    response = requests.get(
        API_URL,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    # 응답 구조 확인
    daily = data["daily"]

    dates = daily["time"]
    temperatures = daily["temperature_2m_max"]
    precipitations = daily["precipitation_sum"]

    expected_dates = (
        pd.date_range(start, end)
        .strftime("%Y-%m-%d")
        .tolist()
    )

    if dates != expected_dates:
        raise ValueError(
            "요청한 날짜의 데이터가 완전하지 않습니다."
        )

    if len(temperatures) != days or len(precipitations) != days:
        raise ValueError(
            "기상 데이터의 개수가 일치하지 않습니다."
        )

    # JSON으로 표현 가능한 형태로 변환
    records = []

    for day, temp, rain in zip(
        dates, temperatures, precipitations
    ):
        if temp is None or rain is None:
            raise ValueError(
                f"{day}의 기상 데이터가 누락되었습니다."
            )

        records.append({
            "date": day,
            "max_temp_c": float(temp),
            "precipitation_mm": float(rain)
        })

    return {
        "source": "Open-Meteo Historical Weather API",
        "location": "서울",
        "start_date": start_date,
        "end_date": end_date,
        "daily": records
    }

# 3. 기상 데이터 분석 함수
def summarize_weather(weather_data: dict) -> dict:
    """조회한 기상 데이터의 주요 지표를 계산합니다."""

    df = pd.DataFrame(weather_data["daily"])

    if df.empty:
        raise ValueError("분석할 데이터가 없습니다.")

    # 일최고기온이 가장 높은 날짜
    highest_idx = df["max_temp_c"].idxmax()

    return {
        "source": weather_data["source"],
        "location": weather_data["location"],
        "start_date": weather_data["start_date"],
        "end_date": weather_data["end_date"],
        "days": len(df),
        "average_daily_max_temp_c": round(
            float(df["max_temp_c"].mean()), 2
        ),
        "highest_temp_c": float(
            df.loc[highest_idx, "max_temp_c"]
        ),
        "highest_temp_date": df.loc[
            highest_idx, "date"
        ],
        "total_precipitation_mm": round(
            float(df["precipitation_mm"].sum()), 2
        )
    }

# 4. 조회와 분석을 연결한 함수
def get_seoul_weather_summary(
    start_date: str,
    end_date: str
) -> dict:
    """외부 기상 데이터를 조회하고 분석 결과를 반환합니다."""

    weather_data = get_seoul_weather_data(
        start_date=start_date,
        end_date=end_date
    )

    return summarize_weather(weather_data)

# 5. 실제 함수 실행
if __name__ == "__main__":
    try:
        weather = get_seoul_weather_data(
            start_date="2026-10-01",
            end_date="2026-10-07"
        )

        print("=== 외부 API 조회 결과 ===")
        print(pd.DataFrame(weather["daily"]))

        summary = summarize_weather(weather)

        print("\n=== 기상 데이터 분석 결과 ===")
        print(summary)

    except requests.RequestException as e:
        print("API 요청 실패:", e)

    except (ValueError, KeyError, TypeError) as e:
        print("데이터 처리 실패:", e)
```

> 🖼️ (원본 교안 이미지: 위 코드의 실행 결과 화면. 노트에는 포함되지 않음)

> ✏️ **[실행 확인]** `requests`·`pandas` 3.1.2(Python 3.14)에서 실제 Open-Meteo API를 호출해 실행했습니다(2026-12-17). 출력은 다음과 같습니다.
> ```text
> === 외부 API 조회 결과 ===
>          date  max_temp_c  precipitation_mm
> 0  2026-10-01        21.6               0.0
> 1  2026-10-02        21.4               0.0
> 2  2026-10-03        23.0               0.0
> 3  2026-10-04        24.9               3.9
> 4  2026-10-05        20.2               1.3
> 5  2026-10-06        21.5               0.0
> 6  2026-10-07        23.2               0.0
>
> === 기상 데이터 분석 결과 ===
> {'source': 'Open-Meteo Historical Weather API', 'location': '서울', 'start_date': '2026-10-01', 'end_date': '2026-10-07', 'days': 7, 'average_daily_max_temp_c': 22.26, 'highest_temp_c': 24.9, 'highest_temp_date': '2026-10-04', 'total_precipitation_mm': 5.2}
> ```
> - 손으로 검산: 기온 합 155.8 ÷ 7 = 22.257… → 22.26°C, 강수량 3.9 + 1.3 = 5.2mm. 맞습니다.
> - 기상 재분석 자료는 이후에 보정될 수 있으므로, 실행 시점에 따라 값이 조금 다를 수 있습니다.

> ✏️ **[실행 확인 · 입력 검증]** 잘못된 날짜를 넣었을 때의 결과입니다.
>
> | 입력 | 결과 |
> | --- | --- |
> | `"2026-10-07"`, `"2026-10-01"` (순서 뒤바뀜) | `시작일은 종료일보다 늦을 수 없습니다.` |
> | `"20261001"`, `"20261007"` | `날짜는 YYYY-MM-DD 형식이어야 합니다.` |
> | `"2026-10-01"`, `"2026-11-15"` (46일) | `한 번에 최대 31일까지만 조회할 수 있습니다.` |
> | `"2026-13-01"`, `"2026-10-07"` | `month must be in 1..12, not 13` |
>
> - Python 3.11부터 `date.fromisoformat()`은 `"20261001"` 같은 하이픈 없는 형식도 받아들입니다. 그래서 코드가 `start.isoformat() != start_date`로 **다시 문자열로 바꿔 비교**하여 `YYYY-MM-DD` 형식만 통과시키는 것입니다.
> - 존재하지 않는 날짜(13월)는 `fromisoformat()` 자체가 영어 메시지의 `ValueError`를 냅니다. 1·2절 코드에서는 이 메시지가 그대로 나가고, 3절 코드에서는 `try/except`로 감싸 한국어 오류 결과로 바꿉니다.
> - **미래 날짜**를 요청하면 API가 HTTP 400과 함께 `{"reason": "Parameter 'start_date' is out of allowed range from 1940-01-01 to 2026-12-17", "error": true}`를 돌려줍니다(2026-12-17 조회). 이 코드에서는 `raise_for_status()`가 `HTTPError`를 내고 `"API 요청 실패: ..."`로 출력됩니다.

**코드 설명**

**① 외부 API 설정**

`API_URL`에 Open-Meteo의 과거 기상 데이터 조회 주소를 정의합니다.

**② 입력값 검증**

`date.fromisoformat()`으로 날짜 형식을 확인합니다.

시작일이 종료일보다 늦거나 조회 기간이 31일을 초과하면 오류를 발생시킵니다.

이번 예제의 31일 제한은 실습을 위해 설정한 조건입니다.

**③ HTTP 요청**

`requests.get()`으로 외부 API를 호출합니다.

이 단계에서 실제 외부 서버와 통신합니다.

**④ JSON 응답 처리**

`response.json()`을 이용하여 반환된 JSON을 Python 딕셔너리로 변환합니다.

**⑤ 데이터 검증**

날짜와 기상 값의 개수가 일치하는지 확인하고, 누락된 값이 없는지 검증합니다.

**⑥ 분석 수행**

Pandas를 이용하여 일최고기온의 평균, 기간 중 최고기온, 강수량 합계를 계산합니다.

**⑦ 구조화된 결과 반환**

계산 결과를 딕셔너리로 반환하여 다른 프로그램이나 LLM이 활용할 수 있도록 구성합니다.

> ✏️ **[보충]** `records`를 만들 때 `float(temp)`로 바꾸고, 요약에서도 `float(...)`·`round(...)`로 감싸는 이유는 **JSON으로 바꿀 수 있는 기본 타입**으로 반환하기 위해서입니다. pandas 계산 결과는 `numpy.float64`·`numpy.int64` 같은 타입인데, 특히 `numpy.int64`는 `json.dumps()`가 처리하지 못해 `TypeError`가 납니다. 2절에서 결과를 `json.dumps()`로 LLM에 넘기므로 미리 맞춰 둔 것입니다.

이번 실습에서 중요한 점은 외부 API 조회와 데이터 분석을 각각 함수로 구현했다는 것입니다.

이러한 함수는 일반적인 Python 프로그램에서 직접 호출할 수도 있고, 이후 Tool Calling을 통해 LLM이 사용하도록 연결할 수도 있습니다.

### 7. API 호출 함수와 분석 함수의 역할 구분

앞선 예제에서는 세 가지 함수를 작성했습니다.

| 함수 | 역할 |
| --- | --- |
| `get_seoul_weather_data()` | 외부 API 호출 및 데이터 추출 |
| `summarize_weather()` | 조회된 기상 데이터 분석 |
| `get_seoul_weather_summary()` | 조회와 분석을 연결한 기능 제공 |

이처럼 외부 데이터 조회와 분석 기능을 분리하면 다음과 같은 장점이 있습니다.

**① 기능별 오류 확인**

API 호출에 실패한 것인지, 데이터를 분석하는 과정에서 오류가 발생한 것인지 구분할 수 있습니다.

**② 함수 재사용**

조회한 데이터를 이용하여 평균뿐 아니라 날짜별 변화나 특정 조건의 분석도 수행할 수 있습니다.

**③ 도구 설계**

Agent가 필요로 하는 기능에 따라 조회 도구와 분석 도구를 별도로 제공하거나 하나로 결합할 수 있습니다.

예를 들어 사용자에게 기간별 기상 요약만 제공하는 것이 목적이라면 `get_seoul_weather_summary()` 하나를 도구로 제공할 수 있습니다.

반면 조회한 데이터를 기반으로 여러 종류의 분석을 수행해야 한다면 조회 함수와 분석 함수를 구분하여 활용할 수 있습니다.

다만 함수를 여러 개로 나누었다고 해서 반드시 LLM에 모든 함수를 별도의 도구로 제공해야 하는 것은 아닙니다.

**Agent가 실제로 선택해야 하는 작업을 기준으로 도구의 범위를 정하는 것이 중요합니다.**

### 8. Python 함수를 Tool Calling에 연결하려면?

앞선 코드에서는 Python이 직접 외부 API 조회 함수를 실행했습니다.

하지만 실제 Agent에서는 사용자가 다음과 같이 질문할 수 있습니다.

> 2026년 10월 1일부터 7일까지 서울의 기상 정보를 요약해 주세요.

이 질문을 처리하기 위해 `get_seoul_weather_summary()`를 Tool Calling에 연결할 수 있습니다.

예를 들어 다음과 같은 Tool Schema를 정의할 수 있습니다.

```python
weather_tool = {
    "type": "function",
    "name": "get_seoul_weather_summary",
    "description": (
        "지정한 기간의 서울 과거 기상 데이터를 "
        "외부 API에서 조회하고 일최고기온과 강수량을 요약합니다."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "start_date": {
                "type": "string",
                "description": "조회 시작일. YYYY-MM-DD 형식"
            },
            "end_date": {
                "type": "string",
                "description": "조회 종료일. YYYY-MM-DD 형식"
            }
        },
        "required": [
            "start_date",
            "end_date"
        ],
        "additionalProperties": False
    },
    "strict": True
}
```

이렇게 정의하면 LLM은 사용자의 요청에서 날짜를 추출하고 해당 도구의 실행을 요청할 수 있습니다.

이후 애플리케이션은 도구 호출 인수를 검증하고 실제 Python 함수를 실행합니다.

> ✏️ **[보충]** JSON Schema에는 `"format": "date"`라는 날짜 형식 표시가 있지만, 형식을 실제로 강제해 주는지는 API마다 다릅니다. 그래서 이 강의에서는 Schema에는 `string`과 설명만 적고, 형식 검사는 Python의 `date.fromisoformat()`이 맡습니다. (1강 2절 8번 "Schema 검증과 실제 실행 검증의 차이"와 같은 이야기입니다.)

**예상 처리 흐름**

```text
사용자 질문
    ↓
LLM: 날짜와 필요한 도구 선택
    ↓
Tool Calling 요청
    ↓
Python: 날짜 매개변수 검증
    ↓
외부 기상 API 호출
    ↓
JSON 데이터 수신 및 검증
    ↓
Python: 기상 데이터 분석
    ↓
Tool Result 반환
    ↓
LLM: 결과 요약
```

이때 실제 LLM API 호출에 사용할 모델은 다음과 같이 설정합니다.

```python
MODEL = "gpt-5.6-luna"
```

2절에서는 이 Tool Schema와 Python 함수를 OpenAI Responses API에 실제로 연결합니다.

> ✏️ **[표현 수정]** 원문 "다음 섹션에서는" → "2절에서는"
>
> ✏️ **[보충]** 2절에서는 함수 이름이 바뀝니다. 공통 조회 함수는 `fetch_weather_data()`, 도구는 `get_daily_weather()`·`get_weather_summary()`이고, 3절에서는 조회 함수가 `fetch_weather()`가 됩니다. 이름은 달라도 하는 일(날짜 검증 → API 호출 → 응답 검증)은 같습니다.

### 9. 외부 API 도구에서 발생할 수 있는 오류

외부 API를 사용하면 Python 내부 함수만 사용할 때보다 추가로 고려해야 하는 오류가 존재합니다.

| 오류 유형 | 발생 상황 | 확인할 사항 |
| --- | --- | --- |
| 연결 오류 | 외부 서버에 연결할 수 없음 | 네트워크·서버 상태 |
| 타임아웃 | 지정한 시간 내 응답 없음 | 요청 시간 제한 |
| HTTP 오류 | 400·429·500 등의 응답 | 상태 코드와 오류 메시지 |
| 응답 구조 오류 | 필요한 JSON 필드가 없음 | API 응답 구조 |
| 데이터 누락 | 특정 날짜의 값이 없음 | 데이터 완전성 |
| 매개변수 오류 | 잘못된 날짜 범위 요청 | 입력값 검증 |
| 권한 오류 | 인증되지 않은 API 요청 | 인증 키 및 사용 권한 |

예를 들어 HTTP 상태 코드가 200이라면 HTTP 요청이 성공적으로 처리되었다는 의미입니다.

하지만 실제 필요한 날짜의 데이터가 누락되어 있을 수도 있습니다.

따라서 **HTTP 요청 성공과 분석에 필요한 데이터를 정상적으로 확보한 것은 구분해야 합니다.**

또한 외부 API에서 데이터를 조회하지 못했다면 LLM이 기상 수치를 임의로 생성하지 않도록 구성해야 합니다.

실제 서비스에서는 오류의 종류에 따라 재시도하거나 사용자에게 조회 실패 사실을 안내할 수 있습니다.

> ✏️ **[보충]** 위 표의 오류가 1절 6번 코드에서 각각 어떤 예외로 나타나는지 정리하면 다음과 같습니다.
>
> | 오류 | 예외 | 1절 코드의 `except` |
> | --- | --- | --- |
> | 연결 오류 | `requests.ConnectionError` | `RequestException` → "API 요청 실패" |
> | 타임아웃 | `requests.Timeout` | `RequestException` → "API 요청 실패" |
> | HTTP 오류 | `raise_for_status()`의 `requests.HTTPError` | `RequestException` → "API 요청 실패" |
> | 응답 구조 오류 | `data["daily"]`에서 `KeyError` | "데이터 처리 실패" |
> | 데이터 누락·매개변수 오류 | 코드에서 직접 낸 `ValueError` | "데이터 처리 실패" |
>
> `ConnectionError`·`Timeout`·`HTTPError`는 모두 `requests.RequestException`의 하위 클래스라서 한 번에 잡힙니다. 3절에서는 이들을 다시 나누어 재시도 여부를 다르게 정합니다.

### 10. 외부 API를 Agent 도구로 제공할 때 고려할 사항

외부 API를 Agent에 연결할 때는 다음 사항을 확인해야 합니다.

**① 입력값 제한**

사용자가 요청한 기간이나 조회 대상이 API에서 허용되는 값인지 확인해야 합니다.

**② 호출 대상 제한**

LLM이 임의의 URL에 요청하도록 하기보다, 애플리케이션에서 허용한 API와 기능만 사용할 수 있도록 구성할 수 있습니다.

**③ 응답 데이터 검증**

반환된 JSON의 구조와 값이 분석 목적에 적합한지 확인해야 합니다.

**④ 출력 구조화**

도구 실행 결과는 의미가 명확한 딕셔너리 등으로 반환하는 것이 좋습니다.

**⑤ 필요한 데이터만 전달**

외부 API가 대량의 데이터를 반환하더라도 LLM에는 분석에 필요한 요약 결과만 전달할 수 있습니다.

**⑥ 데이터 출처와 시점 확인**

조회한 데이터의 출처와 조회 기간을 결과에 포함하면 LLM이 잘못된 기간의 정보를 사용하는 문제를 줄일 수 있습니다.

예를 들어 이번 실습에서는 조회 결과에 `source`, `start_date`, `end_date` 등을 포함했습니다.

또한 Open-Meteo의 과거 기상 데이터는 관측소의 단일 실측값과 동일한 개념이 아니라 기상 재분석 자료 등을 기반으로 제공되므로, 결과를 해석할 때 데이터의 특성을 고려해야 합니다.

이처럼 외부 데이터를 활용할 때는 **조회 결과의 출처와 의미를 함께 관리하는 것**이 중요합니다.

> ✏️ **[보충 · 이용 조건]** 외부 API는 이용 조건도 확인해야 합니다. Open-Meteo의 무료 API는 비상업적 용도를 전제로 하고, 상업적 서비스에는 API 키가 있는 유료 플랜을 안내하고 있습니다. 강의처럼 실습하는 데는 문제가 없지만, 시나리오 속 "이커머스 기업"이 실제 서비스에 붙인다면 Open-Meteo 이용 약관과 요금제를 먼저 확인해야 합니다. 이때는 9번 표의 "권한 오류(인증 키)"도 실제로 고려 대상이 됩니다.

**외부 API 도구 구현의 핵심은 Python 함수에서 실제 데이터를 조회하고, 필요한 정보를 검증·처리하여 LLM이 활용하기 적절한 형태로 반환하도록 구성하는 것입니다.**

---

### 연습문제 1. 외부 API 조회와 Python 데이터 처리

다음 문제를 통해 외부 API 조회와 Python 데이터 처리 함수를 구현하는 원리를 확인해 보겠습니다.

#### 문제 1. 외부 API 요청

다음과 같은 외부 API를 사용하려고 합니다.

**API 주소**

```text
https://archive-api.open-meteo.com/v1/archive
```

API에 전달할 매개변수는 다음과 같습니다.

| 매개변수 | 값 |
| --- | --- |
| latitude | 37.5665 |
| longitude | 126.9780 |
| start_date | 2026-10-01 |
| end_date | 2026-10-07 |
| daily | temperature_2m_max,precipitation_sum |
| timezone | Asia/Seoul |

1. API Endpoint는 무엇을 의미하나요?
2. `start_date`와 `end_date`는 어떤 역할을 하나요?
3. `requests.get()`은 어떤 작업을 수행하나요?
4. `response.json()`은 어떤 역할을 하나요?

#### 문제 2. API 응답 처리

외부 API에서 다음과 같은 JSON 응답을 받았다고 가정하겠습니다.

```json
{
  "daily": {
    "time": [
      "2026-10-01",
      "2026-10-02",
      "2026-10-03"
    ],
    "temperature_2m_max": [
      20.0,
      23.0,
      19.0
    ],
    "precipitation_sum": [
      0.0,
      5.0,
      2.0
    ]
  }
}
```

*위 값은 계산 연습을 위한 가상의 데이터입니다.*

1. 조회된 날짜는 총 며칠인가요?
2. 일최고기온의 평균은 얼마인가요?
3. 가장 높은 일최고기온이 나타난 날짜는 언제인가요?
4. 전체 강수량 합계는 얼마인가요?
5. JSON의 날짜 개수와 기온 값의 개수가 다르다면 어떻게 처리하는 것이 적절할까요?

#### 문제 3. Agent 도구 설계

다음 Python 함수를 Agent가 사용할 수 있도록 제공하려고 합니다.

```python
def get_seoul_weather_summary(
    start_date: str,
    end_date: str
) -> dict:
    ...
```

1. Tool Schema에 정의해야 하는 입력 매개변수는 무엇인가요?
2. LLM이 날짜를 잘못 전달했다면 어느 단계에서 검증해야 하나요?
3. API 호출에 실패했는데 LLM이 임의의 기상 데이터를 생성하도록 허용해도 될까요?
4. 실제 API의 응답 전체를 LLM에 전달하는 대신 Python에서 요약한 값을 반환하면 어떤 장점이 있나요?
5. 외부 API를 호출하는 함수가 있다고 해서 그 자체로 AI Agent가 되는 것은 아닌 이유는 무엇인가요?

<details>
<summary><b>예시 답안 (클릭해서 펼치기)</b></summary>

**1. 외부 API 요청**

1. API Endpoint는 외부 시스템의 특정 기능이나 데이터에 접근하기 위한 URL을 의미합니다.
2. 조회할 데이터의 시작일과 종료일을 지정합니다.
3. 외부 서버에 HTTP GET 요청을 보내 데이터를 조회합니다.
4. API에서 받은 JSON 응답을 Python의 딕셔너리나 리스트 등의 자료구조로 변환합니다.

**2. API 응답 처리**

1. 10월 1일부터 3일까지 총 3일입니다.
2. (20 + 23 + 19) / 3 = 약 20.67°C입니다.
3. 23°C가 기록된 2026년 10월 2일입니다.
4. 0 + 5 + 2 = 7mm입니다.
5. 날짜와 기상 값의 개수가 일치하지 않으므로 데이터 오류로 처리하고, 누락된 값이나 API 응답 구조를 확인하는 것이 적절합니다.

> ✏️ **[실행 확인]** 이 가상 응답을 3절 코드에 넣어 실행하면 `average_daily_max_temp_c: 20.67`, `total_precipitation_mm: 7.0`이 나옵니다. 예시 답안과 같습니다.

**3. Agent 도구 설계**

1. `start_date`와 `end_date`를 문자열 매개변수로 정의할 수 있습니다.
2. Tool Schema에서 입력 구조를 정의하고, 실제 Python 함수를 실행하기 전에도 날짜 형식과 조회 기간을 검증해야 합니다.
3. 안 됩니다. 실제 데이터를 조회하지 못했다면 조회 실패 사실을 반환하고 근거 없는 값을 생성하지 않도록 해야 합니다.
4. LLM에 전달하는 데이터의 양을 줄일 수 있고, Python에서 계산한 수치를 활용하여 분석 결과를 설명하도록 구성할 수 있습니다.
5. 외부 API를 호출하는 Python 함수는 일반적인 데이터 조회 기능이며, AI Agent가 되려면 LLM이 사용자 요청과 실행 결과에 따라 필요한 도구와 후속 작업을 판단하도록 구성해야 하기 때문입니다.

</details>

---

## 2. Tool Calling 기반 데이터 조회 및 처리

이커머스 기업에서 외부 기상 데이터를 활용하는 데이터 분석 Agent를 개발하고 있습니다.

앞선 1절에서는 Open-Meteo API를 이용하여 서울의 기상 데이터를 조회하고, Python으로 일최고기온 평균과 강수량 합계를 계산하는 함수를 구현했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는" → "앞선 1절에서는" (같은 강의의 1절을 가리키므로)

이번에는 해당 함수를 LLM과 연결하여 사용자의 자연어 요청에 따라 필요한 데이터를 조회하도록 구성하겠습니다.

예를 들어 다음 두 가지 요청을 생각해 보겠습니다.

**요청 A**

> 2026년 10월 1일부터 7일까지 서울의 일최고기온 평균과 총강수량을 알려주세요.

**요청 B**

> 2026년 10월 1일부터 3일까지 서울의 날짜별 최고기온과 강수량을 보여주세요.

두 요청 모두 외부 기상 데이터를 필요로 하지만 기대하는 결과가 다릅니다.

| 구분 | 요청 A | 요청 B |
| --- | --- | --- |
| 분석 목적 | 기간별 기상 요약 | 날짜별 기상 정보 확인 |
| 필요한 데이터 | 일별 최고기온·강수량 | 일별 최고기온·강수량 |
| Python 처리 | 평균·합계 계산 | 날짜별 데이터 정리 |
| 기대 결과 | 요약 지표 | 날짜별 표 |

이러한 업무를 처리하기 위해 다음 두 도구를 제공할 수 있습니다.

| 도구 | 수행 작업 |
| --- | --- |
| `get_weather_summary()` | 외부 API에서 기상 데이터를 조회하고 기간별 요약 계산 |
| `get_daily_weather()` | 외부 API에서 기상 데이터를 조회하고 날짜별 결과 반환 |

사용자가 요청 A를 입력하면 LLM은 기간별 요약 도구를 선택할 수 있습니다.

반면 요청 B에서는 날짜별 조회 도구를 선택할 수 있습니다.

**처리 흐름**

```text
사용자 질문
    ↓
LLM이 요청 내용 확인
    ↓
필요한 도구 선택
    ↓
날짜 매개변수 결정
    ↓
Python에서 실제 외부 API 호출
    ↓
JSON 응답 수신 및 검증
    ↓
Python에서 필요한 데이터 처리
    ↓
도구 실행 결과를 LLM에 전달
    ↓
LLM 최종 답변 생성
```

여기서 중요한 점은 **LLM이 외부 기상 데이터를 직접 알고 있는 것이 아니라, 도구를 호출하여 실제 데이터를 확보한다는 것**입니다.

또한 Python으로 계산한 결과를 LLM에 전달하므로 LLM이 직접 평균이나 합계를 계산하도록 할 필요는 없습니다.

**핵심 개념**

- **외부 데이터 연동(External Data Integration):** 외부 API나 데이터베이스 등의 시스템에서 데이터를 확보하는 과정
- **도구 선택(Tool Selection):** LLM이 사용자 요청에 적절한 도구를 결정하는 과정
- **매개변수 추출(Argument Extraction):** 자연어 요청에서 날짜·상품군 등 도구 실행에 필요한 값을 결정하는 과정
- **도구 실행 결과(Tool Result):** 실제 함수가 수행한 데이터 조회·처리 결과
- **실행 결과 검증(Result Validation):** 도구에서 반환한 데이터가 요청한 조건과 일치하는지 확인하는 과정

### 1. 외부 API를 이용한 Tool Calling의 전체 구조

앞선 1절에서는 Python에서 직접 API 조회 함수를 실행했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는" → "앞선 1절에서는"

예를 들어 다음과 같습니다.

```python
result = get_seoul_weather_summary(
    start_date="2026-10-01",
    end_date="2026-10-07"
)
```

이 경우 개발자가 어떤 함수를 사용할지 결정하고, 필요한 매개변수도 직접 작성합니다.

반면 Tool Calling에서는 사용자의 자연어 요청을 LLM에 전달하고, LLM이 도구와 매개변수를 선택하도록 구성할 수 있습니다.

**사용자 요청**

> 2026년 10월 1일부터 7일까지 서울의 기상 정보를 요약해 주세요.

**LLM의 도구 호출 요청 예시**

```json
{
  "name": "get_weather_summary",
  "arguments": {
    "start_date": "2026-10-01",
    "end_date": "2026-10-07"
  }
}
```

이 정보를 받은 Python 프로그램이 실제 함수를 실행합니다.

> ✏️ **[보충]** 1강에서 본 것처럼 실제 Responses API 응답에서 `arguments`는 위처럼 객체가 아니라 `'{"start_date": "2026-10-01", "end_date": "2026-10-07"}'` 같은 **JSON 문자열**로 옵니다. 그래서 6번 코드에서 `json.loads(call.arguments)`로 풀어서 씁니다. 위 예시는 읽기 쉽게 풀어 쓴 형태입니다.

**Python 함수 실행**

```python
result = get_weather_summary(
    start_date="2026-10-01",
    end_date="2026-10-07"
)
```

이후 실제 기상 데이터의 평균과 합계를 계산한 결과를 LLM에 전달합니다.

마지막으로 LLM은 반환된 데이터를 사용자에게 이해하기 쉬운 형태로 설명합니다.

따라서 **도구 선택과 결과 해석은 LLM이 담당하고, 외부 데이터 조회와 정확한 계산은 Python 함수가 담당하도록 구성할 수 있습니다.**

### 2. 사용자 요청에 따라 도구 선택하기

여러 도구를 제공할 때는 각 도구의 역할을 명확하게 구분해야 합니다.

예를 들어 다음 두 도구를 생각해 보겠습니다.

**도구 A. `get_daily_weather`**

지정한 기간의 날짜별 최고기온과 강수량을 반환합니다.

**도구 B. `get_weather_summary`**

지정한 기간의 기상 데이터를 조회하고 일최고기온 평균과 강수량 합계를 반환합니다.

두 도구는 동일한 외부 API를 이용하지만 반환하는 데이터의 형태가 다릅니다.

| 사용자 질문 | 적절한 도구 | 선택 이유 |
| --- | --- | --- |
| 10월 1일의 최고기온은? | `get_daily_weather` | 특정 날짜의 정보 확인 |
| 10월 1~7일의 기온을 날짜별로 알려줘 | `get_daily_weather` | 날짜별 데이터 필요 |
| 10월 첫째 주의 평균 일최고기온은? | `get_weather_summary` | 기간별 요약 계산 |
| 10월 1~7일의 강수량 합계는? | `get_weather_summary` | 기간 합계 필요 |

> ✏️ **[보충]** 첫 번째 질문처럼 **하루**만 조회할 때는 `start_date`와 `end_date`를 같은 날짜(`2026-10-01`, `2026-10-01`)로 넘기면 됩니다. 코드의 검사는 `start > end`일 때만 막으므로 같은 날짜는 통과하고, `days`는 1이 됩니다. 또 "10월 첫째 주"처럼 연도가 없는 표현은 3번에서 말하는 모호한 표현에 해당합니다.

이처럼 LLM이 질문을 이해하고 도구를 선택하려면 Tool Schema의 `description`이 명확해야 합니다.

다만 실제 시스템에서 반드시 두 도구를 구분해야 하는 것은 아닙니다.

하나의 도구가 날짜별 데이터와 요약 지표를 모두 반환하도록 구성할 수도 있습니다.

따라서 **Agent가 선택해야 하는 작업의 종류와 결과 형태에 따라 도구를 구분하는 것이 적절합니다.**

### 3. 자연어에서 매개변수 결정하기

Tool Calling에서는 도구를 선택하는 것뿐 아니라 적절한 매개변수를 전달하는 것이 중요합니다.

예를 들어 다음과 같은 질문이 있습니다.

> 2026년 10월 1일부터 7일까지 서울의 기상 정보를 요약해 주세요.

여기서는 다음 값을 추출할 수 있습니다.

```json
{
  "start_date": "2026-10-01",
  "end_date": "2026-10-07"
}
```

반면 다음과 같은 질문은 어떨까요?

> 지난주 서울의 기상 정보를 알려주세요.

이 경우 `지난주`가 어떤 기간을 의미하는지 결정해야 합니다.

현재 날짜와 주차의 시작 기준에 따라 시작일과 종료일이 달라질 수 있기 때문입니다.

따라서 상대적인 날짜 표현을 사용한다면 시스템에서 현재 날짜와 시간대를 제공하거나, 기간을 명확하게 정의해야 합니다.

> ✏️ **[보충]** LLM은 "오늘이 며칠인지"를 스스로 알지 못합니다(학습 시점의 날짜를 오늘로 착각하기도 합니다). 현재 날짜를 제공하는 가장 간단한 방법은 `instructions`에 넣는 것입니다.
> ```python
> from datetime import datetime
> from zoneinfo import ZoneInfo
>
> today = datetime.now(ZoneInfo("Asia/Seoul")).date()
> instructions = (
>     f"오늘은 {today.isoformat()}(Asia/Seoul)입니다. "
>     "'지난주'는 월요일~일요일 기준 직전 주를 뜻합니다. "
>     # ... 나머지 지시 ...
> )
> ```
> 이렇게 해도 LLM이 날짜 계산을 틀릴 수 있으므로, 중요한 경우에는 "지난주" 같은 표현을 Python에서 날짜로 바꿔 주는 별도 도구를 두는 방법도 있습니다.

이번 실습에서는 이러한 문제를 피하기 위해 **연도·월·일이 명확하게 포함된 질문**을 사용하겠습니다.

또한 매개변수가 날짜 형식에 맞더라도 실제 조회 가능한 기간인지는 Python 함수에서 확인해야 합니다.

### 4. 외부 데이터 조회와 Python 분석 연결하기

앞선 1절에서는 기상 데이터 조회와 요약 분석을 별도 함수로 구현했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 섹션에서는" → "앞선 1절에서는"

이번에도 다음과 같이 역할을 구분할 수 있습니다.

| 함수 | 역할 |
| --- | --- |
| `fetch_weather_data()` | 외부 API에서 실제 일별 기상 데이터 조회 |
| `get_daily_weather()` | 날짜별 기상 결과 반환 |
| `get_weather_summary()` | 기간별 평균·합계 등의 분석 결과 반환 |

두 도구 모두 내부에서 `fetch_weather_data()`를 재사용할 수 있습니다.

**날짜별 조회**

`get_daily_weather() → fetch_weather_data() → 날짜별 데이터 반환`

**기간별 요약**

`get_weather_summary() → fetch_weather_data() → Pandas 집계 → 요약 결과 반환`

이처럼 외부 API 요청 코드를 공통 함수로 분리하면 동일한 로직을 여러 곳에 중복하여 작성할 필요가 없습니다.

> 🖼️ (원본 교안 이미지: 두 도구가 공통 조회 함수를 재사용하는 구조. 노트에는 포함되지 않음)

또한 API 응답 형식이 변경되었을 때 공통 조회 함수를 중심으로 수정할 수 있습니다.

> ✏️ **[보충]** 1절의 함수와 비교하면 `fetch_weather_data()`는 출처·기간이 담긴 딕셔너리가 아니라 **`records` 리스트만** 반환합니다. 출처(`source`)·기간·`status`는 각 도구 함수가 붙입니다. 조회 함수는 "데이터 확보"만, 도구 함수는 "LLM에 보낼 결과 모양 만들기"를 맡도록 나눈 것입니다.

### 5. Tool Calling으로 반환할 결과 설계

Python 함수의 반환값은 LLM이 결과를 정확하게 해석할 수 있도록 구성하는 것이 좋습니다.

예를 들어 다음과 같은 항목을 반환할 수 있습니다.

| 항목 | 의미 |
| --- | --- |
| `status` | 조회·분석 성공 여부 |
| `source` | 데이터 출처 |
| `location` | 조회 지역 |
| `start_date` | 조회 시작일 |
| `end_date` | 조회 종료일 |
| `average_daily_max_temp_c` | 기간 중 일최고기온의 평균 |
| `total_precipitation_mm` | 기간 강수량 합계 |

이처럼 결과에 출처와 기간을 포함하면 LLM이 어느 날짜의 기상 데이터인지 확인하는 데 도움이 됩니다.

또한 데이터 조회에 실패했다면 정상적인 요약 결과 대신 오류 상태를 반환할 수 있습니다.

**오류 결과 예시**

```json
{
  "status": "error",
  "message": "외부 API 데이터 조회에 실패했습니다."
}
```

이러한 결과를 전달하면 LLM이 존재하지 않는 기상 수치를 임의로 생성하지 않고 조회 실패 사실을 설명하도록 구성할 수 있습니다.

다만 도구가 정상 결과를 반환했다고 해서 데이터가 반드시 정확하다는 의미는 아닙니다.

실제 API 응답 구조와 조회 기간, 누락값 등을 확인해야 합니다.

> ✏️ **[보충]** 필드 이름에 단위를 붙인 것(`_c`, `_mm`)도 결과 설계의 일부입니다. `average_daily_max_temp_c`라는 이름만으로 "일최고기온의 평균, 섭씨"라는 뜻이 전달되므로, 단위를 따로 적지 않아도 LLM이 °F나 cm로 착각할 가능성이 줄어듭니다.

### 6. Python으로 외부 API를 연결한 Tool Calling 구현하기

이번에는 실제 외부 기상 데이터를 조회하는 Python 함수 두 개를 Tool Calling에 연결하겠습니다.

**실습 목표**

1. Open-Meteo API에 기상 데이터를 요청하는 함수를 구현합니다.
2. 조회한 데이터를 날짜별로 반환하는 도구를 작성합니다.
3. 조회한 데이터를 집계하는 도구를 작성합니다.
4. 각 도구의 Tool Schema를 정의합니다.
5. LLM이 사용자 질문에 따라 필요한 도구와 날짜를 선택하도록 구성합니다.
6. 실제 API 조회 및 분석 결과를 LLM에 전달합니다.

이번 실습에서는 `gpt-5.6-luna`를 사용합니다.

**실행 환경 준비**

```bash
uv add openai requests pandas python-dotenv
```

프로젝트 폴더의 `.env` 파일에 API 키를 설정합니다.

```text
OPENAI_API_KEY=발급받은_API_키
```

> ✏️ **[보충]** 이 프로젝트에는 네 패키지가 모두 `pyproject.toml`에 있고(`requests`는 1절 6번 참고), `.env`도 `.gitignore`에 등록되어 있어서 `uv add`를 다시 하지 않아도 됩니다.

**전체 실행 코드**

```python
import json
from datetime import date

import pandas as pd
import requests

from dotenv import load_dotenv
from openai import OpenAI

# 1. API 키 및 모델 설정
load_dotenv()

client = OpenAI()
MODEL = "gpt-5.6-luna"

API_URL = "https://archive-api.open-meteo.com/v1/archive"

# 2. 공통 API 조회 함수
def fetch_weather_data(start_date: str, end_date: str) -> list:
    """서울의 일별 최고기온과 강수량을 조회합니다."""

    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    if start.isoformat() != start_date or end.isoformat() != end_date:
        raise ValueError("날짜는 YYYY-MM-DD 형식이어야 합니다.")

    if start > end:
        raise ValueError("시작일이 종료일보다 늦습니다.")

    days = (end - start).days + 1

    if days > 31:
        raise ValueError("최대 31일까지만 조회할 수 있습니다.")

    params = {
        "latitude": 37.5665,
        "longitude": 126.9780,
        "start_date": start_date,
        "end_date": end_date,
        "daily": "temperature_2m_max,precipitation_sum",
        "timezone": "Asia/Seoul"
    }

    response = requests.get(
        API_URL,
        params=params,
        timeout=15
    )

    response.raise_for_status()
    data = response.json()

    daily = data["daily"]

    dates = daily["time"]
    temperatures = daily["temperature_2m_max"]
    precipitations = daily["precipitation_sum"]

    expected_dates = (
        pd.date_range(start, end)
        .strftime("%Y-%m-%d")
        .tolist()
    )

    if dates != expected_dates:
        raise ValueError("요청한 날짜의 데이터가 완전하지 않습니다.")

    if len(temperatures) != days or len(precipitations) != days:
        raise ValueError("기상 데이터의 개수가 일치하지 않습니다.")

    records = []

    for day, temp, rain in zip(dates, temperatures, precipitations):
        if temp is None or rain is None:
            raise ValueError(f"{day}의 기상 값이 누락되었습니다.")

        records.append({
            "date": day,
            "max_temp_c": float(temp),
            "precipitation_mm": float(rain)
        })

    return records

# 3. 도구 A: 날짜별 기상 데이터
def get_daily_weather(start_date: str, end_date: str) -> dict:
    records = fetch_weather_data(start_date, end_date)

    return {
        "status": "success",
        "source": "Open-Meteo Historical Weather API",
        "location": "서울",
        "start_date": start_date,
        "end_date": end_date,
        "daily": records
    }

# 4. 도구 B: 기간별 요약
def get_weather_summary(start_date: str, end_date: str) -> dict:
    records = fetch_weather_data(start_date, end_date)

    df = pd.DataFrame(records)
    highest_idx = df["max_temp_c"].idxmax()

    return {
        "status": "success",
        "source": "Open-Meteo Historical Weather API",
        "location": "서울",
        "start_date": start_date,
        "end_date": end_date,
        "days": len(df),
        "average_daily_max_temp_c": round(
            float(df["max_temp_c"].mean()), 2
        ),
        "highest_temp_c": float(
            df.loc[highest_idx, "max_temp_c"]
        ),
        "highest_temp_date": df.loc[
            highest_idx, "date"
        ],
        "total_precipitation_mm": round(
            float(df["precipitation_mm"].sum()), 2
        )
    }

# 5. Tool Schema에 사용할 공통 매개변수
date_parameters = {
    "type": "object",
    "properties": {
        "start_date": {
            "type": "string",
            "description": "조회 시작일. YYYY-MM-DD 형식"
        },
        "end_date": {
            "type": "string",
            "description": "조회 종료일. YYYY-MM-DD 형식"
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
        "description": (
            "서울의 특정 날짜 또는 기간에 대한 "
            "날짜별 최고기온과 강수량을 조회합니다. "
            "날짜별 정보가 필요할 때 사용합니다."
        ),
        "parameters": date_parameters,
        "strict": True
    },
    {
        "type": "function",
        "name": "get_weather_summary",
        "description": (
            "서울의 지정한 기간에 대한 일최고기온 평균, "
            "기간 중 최고기온, 강수량 합계를 계산합니다. "
            "평균이나 합계가 필요한 질문에 사용합니다."
        ),
        "parameters": date_parameters,
        "strict": True
    }
]

# 7. 허용된 도구 실행 함수
def execute_tool(name: str, arguments: dict) -> dict:
    if set(arguments) != {"start_date", "end_date"}:
        raise ValueError("시작일과 종료일이 필요합니다.")

    start_date = arguments["start_date"]
    end_date = arguments["end_date"]

    if not isinstance(start_date, str) or not isinstance(end_date, str):
        raise ValueError("날짜는 문자열이어야 합니다.")

    if name == "get_daily_weather":
        return get_daily_weather(start_date, end_date)

    if name == "get_weather_summary":
        return get_weather_summary(start_date, end_date)

    raise ValueError("허용되지 않은 도구입니다.")

# 8. Tool Calling 실행 함수
def ask_weather_agent(question: str):
    print("\n=== 사용자 질문 ===")
    print(question)

    instructions = (
        "서울의 과거 기상 데이터를 분석하는 보조자입니다. "
        "질문에 적절한 도구를 선택하세요. "
        "실제 도구 결과에 있는 수치만 사용하세요. "
        "날짜와 단위를 정확하게 표시하세요. "
        "조회에 실패하면 수치를 추측하지 마세요."
    )

    # 첫 번째 LLM 요청
    first_response = client.responses.create(
        model=MODEL,
        instructions=instructions,
        input=question,
        tools=tools,
        tool_choice="required",
        parallel_tool_calls=False
    )

    tool_outputs = []

    # 9. 도구 호출 요청 확인 및 실행
    for call in first_response.output:
        if call.type != "function_call":
            continue

        print("\n선택한 도구:", call.name)
        print("매개변수:", call.arguments)

        try:
            arguments = json.loads(call.arguments)
            result = execute_tool(call.name, arguments)

        except (
            ValueError,
            TypeError,
            KeyError,
            requests.RequestException
        ) as e:
            result = {
                "status": "error",
                "message": str(e)
            }

        print("도구 실행 상태:", result["status"])

        print("\n=== 도구 실행 결과 ===")
        print(json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        ))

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

    # 10. 도구 결과를 LLM에 전달
    final_response = client.responses.create(
        model=MODEL,
        previous_response_id=first_response.id,
        instructions=instructions,
        input=tool_outputs
    )

    print("\n=== 최종 답변 ===")
    print(final_response.output_text)

# 11. 서로 다른 질문 실행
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
    ask_weather_agent(question)
```

> 🖼️ (원본 교안 이미지: 위 코드의 실행 결과 화면. 노트에는 포함되지 않음)

> ✏️ **[실행 확인]** Open-Meteo는 **실제로 호출**하고, OpenAI는 호출하지 않았습니다(API 키·비용). LLM 응답만 흉내 내는 가짜 클라이언트(질문에 "날짜별"이 있으면 `get_daily_weather`, 아니면 `get_weather_summary`를 고르도록 고정)로 바꿔 끼워 Python 쪽 흐름을 끝까지 실행했습니다. Python 쪽 출력은 다음과 같습니다.
> ```text
> === 사용자 질문 ===
> 2026년 10월 1일부터 7일까지 서울의 일최고기온 평균과 총강수량을 알려주세요.
>
> 선택한 도구: get_weather_summary
> 매개변수: {"start_date": "2026-10-01", "end_date": "2026-10-07"}
> 도구 실행 상태: success
>
> === 도구 실행 결과 ===
> {
>   "status": "success",
>   "source": "Open-Meteo Historical Weather API",
>   "location": "서울",
>   "start_date": "2026-10-01",
>   "end_date": "2026-10-07",
>   "days": 7,
>   "average_daily_max_temp_c": 22.26,
>   "highest_temp_c": 24.9,
>   "highest_temp_date": "2026-10-04",
>   "total_precipitation_mm": 5.2
> }
>
> === 사용자 질문 ===
> 2026년 10월 1일부터 3일까지 서울의 날짜별 최고기온과 강수량을 보여주세요.
>
> 선택한 도구: get_daily_weather
> 매개변수: {"start_date": "2026-10-01", "end_date": "2026-10-03"}
> 도구 실행 상태: success
>
> === 도구 실행 결과 ===
> {
>   "status": "success",
>   ...
>   "daily": [
>     {"date": "2026-10-01", "max_temp_c": 21.6, "precipitation_mm": 0.0},
>     {"date": "2026-10-02", "max_temp_c": 21.4, "precipitation_mm": 0.0},
>     {"date": "2026-10-03", "max_temp_c": 23.0, "precipitation_mm": 0.0}
>   ]
> }
> ```
> (`daily` 부분은 지면상 한 줄씩 줄였습니다. 실제로는 `indent=2`라 항목마다 여러 줄로 나옵니다.) 질문 하나당 LLM 요청이 2번(도구 선택 → 최종 답변), 총 4번 일어납니다. "=== 최종 답변 ===" 문장은 모델이 만들기 때문에 확인하지 않았고, 실행할 때마다 다를 수 있습니다. 모델이 실제로 두 질문에 다른 도구를 고르는지도 실제 API로만 확인할 수 있습니다.
>
> - 매개변수를 `"2026-13-01"`로 바꿔 넣으면 `{"status": "error", "message": "month must be in 1..12, not 13"}`이 LLM에 전달됩니다. 영어 메시지가 그대로 가는 점이 3절에서 개선됩니다.
> - `model="gpt-5.6-luna"`는 강의 자료에 적힌 이름입니다. 오류가 나면 OpenAI 문서에서 현재 사용할 수 있는 모델 이름을 확인하세요.

> ✏️ **[보충]** 두 번째 요청에서 `instructions`를 **다시** 넘기는 데는 이유가 있습니다. Responses API에서 `previous_response_id`로 이어 가면 이전 대화 내용(질문·도구 호출)은 이어지지만, 이전 요청의 `instructions`는 이어지지 않습니다. 빼먹으면 최종 답변 단계에서 "도구 결과에 있는 수치만 사용하라"는 지시가 사라집니다.

**코드 설명**

**① API 조회 함수**

`fetch_weather_data()`는 실제 Open-Meteo API에 요청하여 서울의 일별 기상 데이터를 반환합니다.

**② 데이터 처리 함수**

`get_daily_weather()`는 날짜별 데이터를 반환합니다.

`get_weather_summary()`는 Pandas를 이용하여 기간별 평균과 합계를 계산합니다.

**③ Tool Schema**

두 함수의 이름·설명·입력 매개변수를 LLM에 제공합니다.

**④ LLM의 도구 선택**

사용자 질문을 확인하여 필요한 도구를 선택하도록 구성합니다.

**⑤ 매개변수 검증**

`execute_tool()`은 허용된 도구인지 확인하고 날짜 입력 구조를 검증합니다.

**⑥ 실제 API 조회**

검증된 매개변수를 이용하여 Python에서 외부 API를 호출합니다.

**⑦ 결과 전달**

실제 조회 및 분석 결과를 `function_call_output`으로 LLM에 전달합니다.

**⑧ 최종 답변**

LLM은 반환된 데이터에 근거하여 사용자 질문에 답변합니다.

이번 코드에서는 첫 번째 요청에 `tool_choice="required"`를 설정하여 도구 호출을 요청하도록 했습니다.

이후에는 도구의 결과를 LLM에 전달하고 최종 답변을 생성합니다.

따라서 이번 실습은 **사용자의 질문에 따라 적절한 외부 데이터 조회·분석 도구를 선택하여 실행하는 Tool Calling 구조**를 구현한 것입니다.

이번 실습에서는 외부 API 연동과 데이터 조회·처리에 집중하기 위해 도구를 한 번 호출하고 그 결과를 이용하여 최종 답변을 생성하도록 구성했습니다.

1강 3절에서 학습한 Agent Loop를 적용하면 외부 API 조회 결과를 바탕으로 추가적인 도구를 선택하고 실행하도록 확장할 수 있습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서 학습한 Agent Loop" → "1강 3절에서 학습한 Agent Loop"

이후 단일 Agent 기반 자동화 실습에서는 이러한 기능들을 연결하여 활용하겠습니다.

> ✏️ **[보충]** `execute_tool()`이 오류를 `raise`하면 9번 부분의 `try/except`가 받아서 `{"status": "error", "message": ...}`로 바꿔 LLM에 전달합니다. 프로그램이 멈추지 않고, LLM이 "조회에 실패했다"고 답할 수 있게 하는 구조입니다. 다만 이 코드의 오류 결과에는 `code`가 없어서 LLM이 오류의 종류(입력 오류인지, 서버 문제인지)를 메시지 문장으로만 짐작해야 합니다. 3절에서 `code`를 추가해 이 부분을 개선합니다.

### 7. Tool Calling 실행 결과 확인하기

실제 Tool Calling에서는 최종 답변만 확인하는 것으로 충분하지 않습니다.

예를 들어 다음 사항을 함께 확인해야 합니다.

| 확인 항목 | 질문 A | 질문 B |
| --- | --- | --- |
| 사용자 요청 | 기간별 요약 | 날짜별 데이터 |
| 적절한 도구 | `get_weather_summary` | `get_daily_weather` |
| 조회 기간 | 10월 1~7일 | 10월 1~3일 |
| 실제 API 요청 | 성공 여부 확인 | 성공 여부 확인 |
| 데이터 처리 | 평균·합계 계산 | 날짜별 데이터 정리 |
| 최종 답변 | 계산 결과와 일치하는가? | 날짜별 조회값과 일치하는가? |

예를 들어 사용자가 10월 1일부터 7일까지 요청했는데 LLM이 10월 1일부터 3일까지의 데이터만 조회했다면 Tool Calling의 매개변수 선택에 문제가 있습니다.

반면 올바른 기간을 조회했지만 평균값을 잘못 설명했다면 최종 답변 생성 과정에 문제가 있을 수 있습니다.

따라서 다음 세 가지를 구분해야 합니다.

**① 도구 선택의 정확성**

사용자 요청에 적절한 도구를 선택했는가?

**② 데이터 조회와 계산의 정확성**

올바른 기간의 데이터를 조회하고 계산했는가?

**③ 최종 답변의 정확성**

실제 도구 반환값을 정확하게 설명했는가?

이러한 검증은 이후 Agent의 실행 결과를 평가할 때도 활용할 수 있습니다.

> ✏️ **[보충]** 6번 코드가 "선택한 도구", "매개변수", "도구 실행 결과"를 모두 `print`하는 것이 바로 이 세 가지를 구분해 확인하기 위한 장치입니다. 최종 답변만 출력했다면 숫자가 틀렸을 때 ①·②·③ 중 어디서 틀렸는지 알 수 없습니다.

### 8. 외부 데이터 조회 결과의 출처와 단위

외부 API를 활용하는 경우에는 데이터의 출처와 단위를 함께 관리하는 것이 좋습니다.

예를 들어 다음과 같은 정보를 반환할 수 있습니다.

| 항목 | 예시 |
| --- | --- |
| 출처 | Open-Meteo Historical Weather API |
| 지역 | 서울 |
| 조회 기간 | 2026-10-01 ~ 2026-10-07 |
| 기온 단위 | °C |
| 강수량 단위 | mm |

이러한 정보를 LLM에 함께 전달하면 잘못된 지역이나 기간을 기준으로 답변하는 문제를 줄이는 데 도움이 됩니다.

또한 평균 일최고기온과 일평균기온은 서로 다른 지표입니다.

따라서 LLM이 결과를 요약할 때 `average_daily_max_temp_c`를 단순히 평균기온이라고 설명하지 않도록 주의해야 합니다.

외부 API의 값은 실제 데이터에 근거한 정보이지만, LLM이 지표의 의미를 잘못 해석할 가능성은 여전히 존재합니다.

> ✏️ **[보충]** 차이가 얼마나 나는지 보면: 1절 실행 결과의 10월 1~7일 **평균 일최고기온은 22.26°C**입니다. 일평균기온은 밤 기온까지 포함하므로 보통 이보다 몇 도 낮습니다. 프로젝트의 `weather_daily.csv`에 있는 값은 `temperature_2m_mean`(**일평균기온**)이라서, 이번 강의의 `temperature_2m_max`와 섞어 비교하면 안 됩니다. 단위는 1절 3번에서 본 응답의 `daily_units`를 그대로 결과에 넣어 전달하는 방법도 있습니다.

### 9. Tool Calling을 통한 데이터 조회의 장점과 한계

Tool Calling을 활용하면 사용자가 직접 API 매개변수를 작성하지 않아도 자연어로 데이터 조회를 요청할 수 있습니다.

예를 들어 다음과 같은 차이가 있습니다.

| 구분 | 일반 Python API 호출 | Tool Calling 기반 조회 |
| --- | --- | --- |
| 입력 방식 | 함수 이름과 매개변수를 직접 작성 | 자연어 질문 |
| 도구 선택 | 개발자가 결정 | LLM이 선택 가능 |
| 매개변수 지정 | 개발자가 입력 | LLM이 요청에서 추출 가능 |
| API 실행 | Python | Python |
| 결과 처리 | Python으로 직접 처리 | Python 처리 후 LLM이 설명 가능 |
| 주요 한계 | 사용자가 함수 사용 방법을 알아야 할 수 있음 | 도구 선택과 매개변수 오류 가능 |

Tool Calling을 사용하면 외부 데이터 조회와 분석 기능을 보다 유연하게 활용할 수 있습니다.

하지만 LLM의 도구 선택 과정에서 새로운 오류가 발생할 수 있습니다.

예를 들어 날짜를 잘못 추출하거나 질문에 적합하지 않은 도구를 선택할 수도 있습니다.

또한 LLM 호출에 따른 비용과 실행 시간이 추가됩니다.

따라서 **사용자가 자연어로 다양한 요청을 입력하는 상황에서 Tool Calling의 장점이 큰지 판단하는 것이 중요합니다.**

### 10. 데이터 분석 Agent로 확장하기

이번 실습에서는 사용자의 요청에 따라 외부 기상 데이터를 조회하고 필요한 값을 계산하도록 구성했습니다.

다음과 같은 도구가 있다고 가정하겠습니다.

| 도구 | 역할 |
| --- | --- |
| `get_weather_summary()` | 기간별 기상 데이터 분석 |
| `get_sales_summary()` | 기간별 매출 데이터 분석 |
| `compare_sales_weather()` | 매출과 기상 데이터의 변화 비교 |

이러한 도구를 하나의 Agent에 제공하면 다음과 같은 요청을 처리하도록 구성할 수 있습니다.

> 2026년 10월 첫째 주 서울의 강수량과 의류 매출 변화를 비교해 주세요.

이 경우 다음과 같은 작업이 필요합니다.

1. 해당 기간의 기상 데이터를 조회합니다.
2. 동일한 기간의 매출 데이터를 조회합니다.
3. 두 데이터의 날짜 기준을 확인합니다.
4. 매출과 강수량의 변화를 비교합니다.
5. 분석 결과를 요약합니다.

여기서 사용자의 질문과 중간 결과에 따라 필요한 도구를 추가로 선택하도록 구성하면 단일 Agent 기반 데이터 분석 자동화로 확장할 수 있습니다.

다만 두 데이터 사이에서 유사한 변화가 관찰되더라도 강수량 변화가 매출 변화의 원인이라고 단정해서는 안 됩니다.

또한 서로 다른 데이터 소스를 결합할 때는 날짜·지역·집계 단위가 일치하는지 확인해야 합니다.

> ✏️ **[보충]** "날짜 기준이 일치하는가"의 구체적인 예: 기상 데이터는 `timezone=Asia/Seoul`로 한국 날짜 기준인데, 매출 데이터가 UTC로 저장되어 있다면 오전 9시 이전 주문이 전날로 집계되어 날짜가 하루씩 어긋날 수 있습니다. 또 "10월 첫째 주"는 10월 1~7일일 수도, 10월의 첫 월~일요일일 수도 있어서(3번의 "지난주" 문제와 같음) 두 도구에 같은 기간이 들어갔는지 확인해야 합니다.

**Tool Calling 기반 데이터 연동의 핵심은 LLM이 사용자 요청에 적절한 도구와 매개변수를 선택하고, Python이 실제 외부 데이터를 조회·처리한 뒤 결과를 LLM에 전달하여 답변을 생성하도록 구성하는 것입니다.**

---

### 연습문제 2. Tool Calling을 활용한 외부 데이터 조회와 처리

다음 문제를 통해 Tool Calling을 활용한 외부 데이터 조회와 처리 과정을 확인해 보겠습니다.

#### 문제 1. 도구 선택

다음 두 가지 도구가 있습니다.

| 도구 | 기능 |
| --- | --- |
| `get_daily_weather()` | 지정한 기간의 날짜별 기상 데이터 조회 |
| `get_weather_summary()` | 지정한 기간의 기상 데이터 평균·합계 계산 |

다음 사용자 질문을 확인해 보겠습니다.

**질문 A**

> 2026년 10월 1일부터 7일까지 서울의 평균 일최고기온을 알려주세요.

**질문 B**

> 2026년 10월 1일부터 3일까지 날짜별 최고기온을 알려주세요.

1. 질문 A에 적절한 도구는 무엇인가요?
2. 질문 B에 적절한 도구는 무엇인가요?
3. 두 질문에서 LLM이 추출해야 하는 매개변수는 무엇인가요?
4. 두 도구가 동일한 외부 API를 사용하더라도 별도로 제공할 수 있는 이유는 무엇인가요?

#### 문제 2. Tool Calling 실행 결과 검증

사용자는 다음과 같이 요청했습니다.

> 2026년 10월 1일부터 7일까지 서울의 강수량 합계를 알려주세요.

그런데 LLM이 다음과 같은 도구 호출을 요청했습니다.

```json
{
  "name": "get_weather_summary",
  "arguments": {
    "start_date": "2026-10-01",
    "end_date": "2026-10-03"
  }
}
```

1. 도구 선택 자체는 적절한가요?
2. 매개변수에는 어떤 문제가 있나요?
3. API가 정상적으로 응답했다면 해당 결과를 그대로 사용해도 되나요?
4. 이러한 오류를 줄이기 위해 어떤 사항을 검증할 수 있나요?

#### 문제 3. 외부 데이터 처리와 Agent 확장

다음 세 가지 도구가 있습니다.

- `get_weather_summary()`: 기상 데이터 요약
- `get_sales_summary()`: 매출 데이터 요약
- `compare_sales_weather()`: 매출과 기상 데이터 비교

사용자가 다음과 같이 요청했습니다.

> 10월 첫째 주 서울의 강수량과 의류 매출 변화를 비교해 주세요.

1. 어떤 데이터를 조회해야 하나요?
2. Agent가 사용할 수 있는 도구와 작업 순서를 설명해 보세요.
3. 외부 API에서 기상 데이터를 조회하지 못했다면 어떻게 처리해야 하나요?
4. 강수량이 증가하고 매출이 감소했다면 강수량이 매출 감소의 원인이라고 판단할 수 있나요?

<details>
<summary><b>예시 답안 (클릭해서 펼치기)</b></summary>

**1. 도구 선택**

1. 기간별 평균값을 계산하는 `get_weather_summary()`가 적절합니다.
2. 날짜별 데이터를 반환하는 `get_daily_weather()`가 적절합니다.
3. 각 질문의 조회 시작일과 종료일을 추출해야 합니다.
4. 두 도구가 사용하는 데이터 소스는 같더라도 사용자에게 제공하는 결과의 형태와 처리 목적이 다르기 때문입니다.

**2. Tool Calling 실행 결과 검증**

1. 강수량 합계가 필요하므로 `get_weather_summary()`는 적절한 도구입니다.
2. 사용자는 10월 7일까지 요청했지만 LLM은 10월 3일까지 조회하도록 매개변수를 지정했습니다.
3. 안 됩니다. API 호출 자체는 성공하더라도 사용자 요청과 다른 기간의 데이터이므로 올바른 결과가 아닙니다.
4. 사용자 요청에서 추출한 기간과 실제 도구 호출 매개변수가 일치하는지 확인하고, 반환된 데이터의 시작일과 종료일도 검증해야 합니다.

> ✏️ **[실행 확인]** 실제 값으로 보면 차이가 분명합니다. 10월 1~3일 강수량 합계는 **0.0mm**, 10월 1~7일은 **5.2mm**입니다(1절 실행 결과). 잘못된 기간으로 조회하면 "이번 주는 비가 오지 않았다"는 정반대 결론이 나올 수 있습니다. 이 오류는 `execute_tool()`의 형식 검사로는 잡을 수 없다는 점도 중요합니다. 날짜 형식도, 기간도 모두 "올바른" 값이기 때문입니다. 그래서 결과의 `start_date`·`end_date`를 질문과 비교하는 확인이 따로 필요합니다.

**3. 외부 데이터 처리와 Agent 확장**

1. 10월 첫째 주 서울의 강수량과 동일 기간의 의류 매출 데이터가 필요합니다.
2. 기상 데이터 조회와 매출 데이터 조회를 수행한 뒤 날짜와 집계 단위를 확인하고, 비교 분석 도구를 실행하여 결과를 요약할 수 있습니다.
3. 조회 실패를 명시하고, 근거 없는 기상 데이터를 생성하지 않도록 해야 합니다. 오류 유형에 따라 제한된 재시도를 고려할 수 있습니다.
4. 판단할 수 없습니다. 강수량 증가와 매출 감소가 동시에 나타났더라도 인과관계를 확정하려면 추가적인 분석과 검증이 필요합니다.

</details>

---

## 3. 도구 실행 결과 확인과 오류 처리

이커머스 기업에서 외부 기상 데이터를 활용하는 데이터 분석 Agent를 개발했습니다.

앞선 2절에서는 LLM이 사용자의 질문에 따라 기상 데이터 조회 도구를 선택하고, Open-Meteo API에서 데이터를 가져와 분석하는 Tool Calling을 구현했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는" → "앞선 2절에서는"

그런데 실제 서비스를 운영하다 보면 항상 정상적인 결과가 반환되는 것은 아닙니다.

사용자가 다음과 같이 질문했다고 가정하겠습니다.

**사용자 질문**

> 2026년 10월 1일부터 7일까지 서울의 일최고기온 평균과 총강수량을 알려주세요.

이 요청을 처리하는 과정에서 다음과 같은 상황이 발생할 수 있습니다.

| 상황 | 발생한 문제 | 적절한 처리 |
| --- | --- | --- |
| A | API가 정상적으로 데이터를 반환 | 데이터 검증 후 분석 |
| B | 외부 API 응답 시간 초과 | 제한된 횟수의 재시도 |
| C | 시작일이 종료일보다 늦음 | 입력 오류 안내 |
| D | 요청한 날짜 중 일부 데이터 누락 | 분석 중단 및 오류 안내 |
| E | API는 정상 실행됐지만 LLM이 수치를 잘못 설명 | 최종 답변 검증 |

상황 A에서는 실제 기상 데이터를 이용하여 평균과 합계를 계산할 수 있습니다.

상황 B에서는 일시적인 네트워크 문제일 수 있으므로 재시도를 고려할 수 있습니다.

하지만 상황 C에서는 날짜 자체가 잘못되었으므로 동일한 요청을 반복해도 문제가 해결되지 않습니다.

또한 상황 D에서는 데이터가 일부 누락되었는데 그대로 평균을 계산하면 잘못된 결과를 생성할 수 있습니다.

상황 E에서는 Python 함수가 올바른 값을 반환했더라도 LLM이 해당 결과를 잘못 해석한 것이므로 별도 검증이 필요합니다.

따라서 **Tool Calling을 구현할 때는 도구가 실행되었는지뿐 아니라 입력값, API 응답, 데이터 품질, 최종 답변까지 구분하여 확인해야 합니다.**

**핵심 개념**

- **입력값 검증(Input Validation):** 도구에 전달된 매개변수가 올바른 형식과 허용 조건을 충족하는지 확인하는 과정
- **예외 처리(Exception Handling):** 프로그램 실행 중 발생하는 오류에 대응하는 방법
- **타임아웃(Timeout):** 정해진 시간 안에 작업이 완료되지 않는 상황
- **재시도(Retry):** 일시적인 오류 발생 시 동일한 작업을 제한된 횟수만큼 다시 실행하는 방식
- **데이터 검증(Data Validation):** API에서 반환한 데이터의 구조·범위·누락 여부 등을 확인하는 과정
- **오류 결과(Error Result):** 도구 실행 실패의 유형과 내용을 다른 프로그램이나 LLM에 전달하기 위한 정보

### 1. Tool Calling에서 오류 처리가 필요한 이유

앞선 2절에서는 다음과 같은 흐름으로 외부 데이터를 조회했습니다.

> ✏️ **[표현 수정]** 원문 "앞선 강의에서는" → "앞선 2절에서는"

**사용자 요청 → LLM 도구 선택 → Python 함수 실행 → 외부 API 조회 → 결과 전달 → 최종 답변**

하지만 이 과정에서는 여러 종류의 오류가 발생할 수 있습니다.

예를 들어 사용자가 잘못된 날짜를 입력할 수도 있고, 외부 API 서버가 일시적으로 응답하지 않을 수도 있습니다.

또한 API가 응답하더라도 필요한 데이터가 누락되어 있을 수 있습니다.

따라서 오류가 발생한 위치를 구분하는 것이 중요합니다.

| 오류 발생 단계 | 오류 예시 | 주요 확인 사항 |
| --- | --- | --- |
| 사용자 요청 해석 | 잘못된 기간 추출 | 원본 질문과 매개변수 비교 |
| 도구 호출 | 존재하지 않는 도구 요청 | 도구 이름과 실행 권한 |
| 입력값 검증 | 시작일이 종료일보다 늦음 | 날짜 형식과 허용 범위 |
| 외부 API 통신 | 타임아웃·HTTP 오류 | 네트워크 및 서버 상태 |
| 응답 데이터 처리 | 필요한 필드나 값 누락 | 응답 구조와 데이터 완전성 |
| LLM 최종 답변 | 조회 결과와 다른 수치 생성 | 실제 도구 결과와 답변 비교 |

이러한 오류는 발생 원인이 다르므로 대응 방법도 달라집니다.

예를 들어 외부 서버가 일시적으로 응답하지 않는다면 재시도를 고려할 수 있습니다.

하지만 날짜가 잘못되었다면 재시도보다 입력값을 수정하는 것이 적절합니다.

**Tool Calling의 오류 처리는 오류를 무조건 다시 시도하는 것이 아니라, 오류의 원인을 확인하고 적절한 후속 작업을 선택하는 과정입니다.**

### 2. HTTP 상태 코드와 API 오류

외부 API를 호출하면 서버는 HTTP 상태 코드를 반환합니다.

대표적인 상태 코드는 다음과 같습니다.

| 상태 코드 | 의미 | 대응 방법 예시 |
| --- | --- | --- |
| 200 | 요청 성공 | 응답 데이터 검증 |
| 400 | 잘못된 요청 | 매개변수 확인 |
| 401 | 인증 필요 또는 인증 실패 | 인증 정보 확인 |
| 403 | 접근 권한 없음 | 권한 확인 |
| 404 | 요청한 리소스를 찾을 수 없음 | URL·조회 대상 확인 |
| 429 | 요청 제한 초과 | 요청 제한에 따른 대기 및 재시도 검토 |
| 500 | 서버 내부 오류 | 제한된 재시도 검토 |
| 503 | 서비스 이용 불가 | 서버 상태 확인 및 재시도 검토 |

예를 들어 다음과 같은 코드를 사용할 수 있습니다.

```python
import requests

response = requests.get(
    "https://archive-api.open-meteo.com/v1/archive",
    params={
        "latitude": 37.5665,
        "longitude": 126.9780,
        "start_date": "2026-10-01",
        "end_date": "2026-10-07",
        "daily": "temperature_2m_max",
        "timezone": "Asia/Seoul"
    },
    timeout=10
)

print("HTTP 상태 코드:", response.status_code)

response.raise_for_status()
```

**코드 설명**

- `requests.get()`: 외부 API에 데이터를 요청합니다.
- `timeout=10`: 서버 연결 및 응답 데이터 수신 과정에서 대기 시간을 제한합니다. 전체 API 요청이 반드시 10초 이내에 완료된다는 의미는 아닙니다.
- `response.status_code`: 서버가 반환한 HTTP 상태 코드를 확인합니다.
- `response.raise_for_status()`: HTTP 오류 응답일 때 예외를 발생시킵니다.

> ✏️ **[실행 확인]** 시작일과 종료일을 뒤바꿔(`2026-10-07` ~ `2026-10-01`) 실제로 요청하면 Open-Meteo는 다음과 같이 응답합니다.
> ```text
> HTTP 상태 코드: 400
> 응답 본문: {"error":true,"reason":"End-date must be larger or equals than start-date"}
> ```
> 400 응답에도 본문에 `reason`으로 이유가 들어 있으므로, `raise_for_status()` 전에 `response.text`를 찍어 보면 원인 파악에 도움이 됩니다. (아래 3번처럼 이런 요청은 Python에서 먼저 막는 것이 좋습니다.)

다만 상태 코드가 200이라고 해서 필요한 데이터를 모두 확보했다는 의미는 아닙니다.

예를 들어 응답에 날짜는 있지만 최고기온 값이 누락되어 있을 수 있습니다.

따라서 **HTTP 요청 성공과 데이터 검증 성공은 구분해야 합니다.**

### 3. 입력값 검증

Tool Calling에서는 LLM이 도구 호출에 사용할 매개변수를 반환합니다.

예를 들어 다음과 같은 요청을 생성할 수 있습니다.

```json
{
  "start_date": "2026-10-07",
  "end_date": "2026-10-01"
}
```

하지만 시작일이 종료일보다 늦으므로 올바른 요청이 아닙니다.

> ✏️ **[오타 수정]** 원문 "늦으므로올바른" → "늦으므로 올바른"

이러한 경우 실제 API를 호출하기 전에 입력값을 검증할 수 있습니다.

```python
def validate_dates(start_date, end_date):
    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    if start.isoformat() != start_date or end.isoformat() != end_date:
        raise ValueError(
            "날짜는 YYYY-MM-DD 형식이어야 합니다."
        )

    if start > end:
        raise ValueError(
            "시작일은 종료일보다 늦을 수 없습니다."
        )

    days = (end - start).days + 1

    if days > 31:
        raise ValueError(
            "최대 31일까지만 조회할 수 있습니다."
        )

    return True
```

> ✏️ **[보충]** 이 코드 조각을 따로 실행하려면 맨 위에 `from datetime import date`가 필요합니다. 없으면 `NameError: name 'date' is not defined`가 납니다.

**실행 예시**

```python
validate_dates(
    start_date="2026-10-07",
    end_date="2026-10-01"
)
```

**실행 결과**

```text
ValueError: 시작일은 종료일보다 늦을 수 없습니다.
```

이처럼 입력값을 먼저 확인하면 잘못된 요청을 외부 API에 전달하지 않을 수 있습니다.

입력값 검증에서는 다음 사항을 고려할 수 있습니다.

- 날짜 형식이 올바른가?
- 시작일이 종료일보다 늦지 않은가?
- 조회 기간이 허용 범위를 초과하지 않는가?
- 필요한 매개변수가 모두 존재하는가?
- 실제 접근이 허용된 데이터인가?

특히 **Tool Schema에서 매개변수의 타입을 정의했더라도 실제 실행 시 업무 조건과 권한을 별도로 확인해야 합니다.**

> ✏️ **[보충]** 이 강의의 검증 코드에는 "조회 가능한 기간인가?"(미래 날짜가 아닌가) 검사가 없습니다. 미래 날짜는 API가 HTTP 400으로 거절하므로(1절 6번 참고) 결국 오류로 처리되긴 하지만, 불필요한 API 호출이 한 번 일어나고 오류 종류도 `INVALID_ARGUMENT`가 아닌 `API_HTTP_ERROR`가 됩니다. `if end >= date.today(): raise ...` 같은 검사를 추가하면 Python에서 먼저 막을 수 있습니다. (시간대에 따라 "오늘"이 다를 수 있다는 점은 주의.)

### 4. 예외 처리와 재시도

외부 API는 네트워크나 서버 상태에 따라 일시적으로 실패할 수 있습니다.

예를 들어 다음과 같은 상황입니다.

- 요청 시간 초과
- 일시적인 연결 실패
- 서버 내부 오류
- 일시적인 요청 제한

이러한 상황에서는 제한된 횟수만큼 재시도를 고려할 수 있습니다.

반면 다음과 같은 오류는 동일한 요청을 반복해도 해결되지 않을 가능성이 높습니다.

- 잘못된 날짜 형식
- 존재하지 않는 API 주소
- 잘못된 인증 정보
- 접근 권한 없음

따라서 재시도 여부를 오류 유형에 따라 결정해야 합니다.

> 🖼️ (원본 교안 이미지: 오류 유형별 재시도 여부 판단 흐름. 노트에는 포함되지 않음)

| 오류 유형 | 재시도 여부 | 이유 |
| --- | --- | --- |
| 일시적인 연결 실패 | 재시도 고려 | 네트워크 상태가 회복될 수 있음 |
| 타임아웃 | 재시도 고려 | 일시적인 응답 지연 가능 |
| HTTP 429 | 제한에 따른 재시도 고려 | 요청 제한이 해제될 수 있음 |
| HTTP 500·503 | 재시도 고려 | 서버 오류가 일시적일 수 있음 |
| 잘못된 날짜 | 재시도하지 않음 | 입력값 수정 필요 |
| HTTP 401·403 | 일반적으로 재시도하지 않음 | 인증 또는 권한 문제 해결 필요 |
| 데이터 필드 누락 | 동일 요청 반복보다 원인 확인 | 응답 구조·데이터 품질 검증 필요 |

재시도할 때는 다음 사항을 함께 고려해야 합니다.

1. 최대 재시도 횟수를 제한합니다.
2. 요청 사이에 대기 시간을 둡니다.
3. 반복 실패하면 오류를 반환합니다.
4. 동일한 작업을 반복해도 안전한지 확인합니다.

이번에 사용하는 기상 데이터 조회 API는 읽기 작업이므로 일시적인 오류 발생 시 재시도를 고려하기 비교적 쉽습니다.

반면 결제·데이터 수정·이메일 발송처럼 외부 상태를 변경하는 작업에서는 동일한 요청을 재시도하면 중복 실행 문제가 발생할 수 있습니다.

따라서 이러한 작업에는 중복 실행 방지와 실행 여부 확인 등의 장치가 필요합니다.

> ✏️ **[보충]** 여러 번 실행해도 결과가 한 번 실행한 것과 같은 성질을 **멱등성(idempotency)**이라고 합니다. 조회(GET)는 멱등이라 재시도해도 안전하고, 결제 같은 작업은 멱등이 아니라서 결제 API들은 보통 "멱등성 키"(같은 키로 다시 요청하면 처리하지 않고 이전 결과를 돌려줌)를 제공합니다.
>
> 대기 시간은 7번 코드처럼 0.5초 → 1.0초로 늘리는 방식 외에, 1초 → 2초 → 4초처럼 두 배씩 늘리는 **지수 백오프(exponential backoff)**가 흔히 쓰입니다. 직접 반복문을 쓰지 않고 `requests`의 `HTTPAdapter`에 `urllib3.util.Retry`를 붙이거나 `tenacity` 같은 라이브러리로 재시도를 설정하는 방법도 있습니다.

### 5. API 응답 데이터 검증

API가 정상적으로 응답하더라도 반환된 데이터가 분석에 적합한지 확인해야 합니다.

예를 들어 다음과 같은 응답이 있다고 가정하겠습니다.

```json
{
  "daily": {
    "time": [
      "2026-10-01",
      "2026-10-02",
      "2026-10-03"
    ],
    "temperature_2m_max": [
      20.0,
      null,
      19.0
    ],
    "precipitation_sum": [
      0.0,
      5.0,
      2.0
    ]
  }
}
```

*위 데이터는 오류 상황을 설명하기 위한 가상의 응답입니다.*

10월 2일의 최고기온이 누락되어 있습니다.

이때 누락된 값을 0으로 대체하면 기간별 평균 일최고기온이 실제와 다르게 계산될 수 있습니다.

> ✏️ **[보충]** 계산해 보면: 0으로 대체하면 (20 + 0 + 19) ÷ 3 = **13.0°C**, pandas 기본 동작처럼 누락값을 건너뛰면 (20 + 19) ÷ 2 = **19.5°C**가 됩니다. 두 방법 모두 오류 없이 숫자가 나오지만 어느 쪽도 "3일 평균"이 아닙니다. 1절 4번 보충에서 말한 "조용히 틀리는" 경우입니다.

따라서 다음 항목을 확인해야 합니다.

| 검증 항목 | 확인 내용 |
| --- | --- |
| 필수 필드 | `daily`, `time` 등이 존재하는가? |
| 날짜 범위 | 요청한 날짜가 모두 포함되어 있는가? |
| 데이터 개수 | 날짜와 기상 값의 개수가 일치하는가? |
| 결측치 | 필요한 값이 누락되지 않았는가? |
| 데이터 타입 | 기온·강수량이 숫자인가? |
| 값의 적절성 | 강수량 등 변수의 값이 허용 범위인가? |

이번 실습에서는 분석에 필요한 값이 하나라도 누락되면 분석을 중단하도록 하겠습니다.

다만 실제 업무에서는 결측치의 의미와 분석 목적에 따라 다른 처리 기준을 사용할 수 있습니다.

**중요한 점은 누락된 데이터를 임의로 정상 데이터처럼 처리하지 않는 것입니다.**

> 🖼️ (원본 교안 이미지: API 응답 데이터 검증 단계. 노트에는 포함되지 않음)

### 6. 도구 실행 결과를 구조화하기

Agent에서는 Python 함수가 반환한 결과를 LLM이 이해할 수 있도록 구성해야 합니다.

정상 실행과 오류를 구분하기 위해 다음과 같은 반환 형식을 사용할 수 있습니다.

**정상 결과 예시**

```json
{
  "status": "success",
  "source": "Open-Meteo Historical Weather API",
  "location": "서울",
  "start_date": "2026-10-01",
  "end_date": "2026-10-07",
  "days": 7,
  "average_daily_max_temp_c": 20.5,
  "total_precipitation_mm": 12.0
}
```

*위 기온과 강수량은 구조 설명을 위한 가상의 값입니다.*

> ✏️ **[보충]** 실제로 조회한 같은 기간 값은 `average_daily_max_temp_c: 22.26`, `total_precipitation_mm: 5.2`입니다(7번 실행 결과). 위 예시는 가상 값이므로 실제와 다릅니다.

**오류 결과 예시**

```json
{
  "status": "error",
  "code": "INVALID_ARGUMENT",
  "message": "시작일이 종료일보다 늦습니다."
}
```

이처럼 다음 항목을 구분할 수 있습니다.

| 항목 | 역할 |
| --- | --- |
| `status` | 정상 실행 또는 오류 여부 |
| `code` | 오류 유형 식별 |
| `message` | 오류 내용 설명 |
| `source` | 정상 결과의 데이터 출처 |
| 분석 결과 항목 | 실제 조회 및 계산된 값 |

정상 결과에서는 실제 데이터와 계산값을 반환합니다.

오류 결과에서는 발생한 문제의 유형과 내용을 반환합니다.

이러한 구조는 LLM이 정상적인 분석 결과와 실행 실패를 구분하는 데 도움이 됩니다.

> 🖼️ (원본 교안 이미지: 정상 결과와 오류 결과의 구조 비교. 노트에는 포함되지 않음)

다만 LLM에 오류 정보를 전달하는 것만으로 안전한 처리가 보장되지는 않습니다.

예를 들어 **API 조회 실패 시 임의의 수치를 생성하지 않도록 지시하고, 애플리케이션에서도 중요한 결과를 검증해야 합니다.**

> ✏️ **[보충]** `code`는 사람이 읽는 `message`와 달리 **프로그램이 분기하기 위한 값**입니다. 예를 들어 Python에서 `if result["code"] == "API_UNAVAILABLE": ...`처럼 "잠시 후 다시 시도" 안내를 띄울 수 있고, 메시지 문장이 바뀌어도 코드는 그대로 동작합니다.

### 7. Python으로 API 오류 처리와 Tool Calling 구현하기

이번에는 앞선 Open-Meteo 실습을 확장하여 입력값 검증, 제한된 재시도, API 응답 검증, 오류 결과 반환을 구현하겠습니다.

그리고 실제 도구 실행 결과를 LLM에 전달하여 사용자에게 정상 결과 또는 오류 내용을 설명하도록 구성하겠습니다.

**실습 목표**

1. 날짜 매개변수를 검증합니다.
2. 외부 API에 데이터를 요청합니다.
3. 타임아웃·연결 오류·일시적인 서버 오류에 제한적으로 재시도합니다.
4. 반환된 기상 데이터의 구조와 결측치를 검증합니다.
5. 정상 결과와 오류 결과를 구분하여 반환합니다.
6. LLM이 실제 도구 결과를 바탕으로 답변하도록 구성합니다.

**실행 환경 준비**

```bash
uv add openai requests pandas python-dotenv
```

프로젝트 폴더의 `.env` 파일에 API 키를 설정합니다.

```text
OPENAI_API_KEY=발급받은_API_키
```

**전체 실행 코드**

```python
import json
import math
import time
from datetime import date, timedelta

import pandas as pd
import requests

from dotenv import load_dotenv
from openai import OpenAI

# 1. API 키 및 모델 설정
load_dotenv()

client = OpenAI()

MODEL = "gpt-5.6-luna"

API_URL = "https://archive-api.open-meteo.com/v1/archive"

# 2. 도구 실행 오류 정의
class ToolExecutionError(Exception):
    def __init__(self, code, message):
        self.code = code
        self.message = message
        super().__init__(message)

# 3. 외부 기상 데이터 조회
def fetch_weather(start_date: str, end_date: str) -> list:

    # 날짜 입력 검증
    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
    except (TypeError, ValueError):
        raise ToolExecutionError(
            "INVALID_ARGUMENT",
            "날짜는 YYYY-MM-DD 형식이어야 합니다."
        )

    if (
        start.isoformat() != start_date
        or end.isoformat() != end_date
    ):
        raise ToolExecutionError(
            "INVALID_ARGUMENT",
            "날짜는 YYYY-MM-DD 형식이어야 합니다."
        )

    if start > end:
        raise ToolExecutionError(
            "INVALID_ARGUMENT",
            "시작일이 종료일보다 늦습니다."
        )

    days = (end - start).days + 1

    if days > 31:
        raise ToolExecutionError(
            "INVALID_ARGUMENT",
            "조회 기간은 최대 31일입니다."
        )

    # API 요청 매개변수
    params = {
        "latitude": 37.5665,
        "longitude": 126.9780,
        "start_date": start_date,
        "end_date": end_date,
        "daily": "temperature_2m_max,precipitation_sum",
        "timezone": "Asia/Seoul"
    }

    # 4. 일시적인 오류에 최대 3회 시도
    max_attempts = 3

    for attempt in range(1, max_attempts + 1):
        try:
            response = requests.get(
                API_URL,
                params=params,
                timeout=10
            )

        except (requests.Timeout, requests.ConnectionError):
            if attempt == max_attempts:
                raise ToolExecutionError(
                    "API_UNAVAILABLE",
                    "API 연결 또는 응답 대기 중 오류가 발생했습니다."
                )

            time.sleep(0.5 * attempt)
            continue

        except requests.RequestException:
            raise ToolExecutionError(
                "API_REQUEST_ERROR",
                "외부 API 요청 또는 응답 수신 중 오류가 발생했습니다."
            )

        # HTTP 429 또는 서버 오류는 재시도 고려
        if (
            response.status_code == 429
            or 500 <= response.status_code <= 599
        ):
            if attempt == max_attempts:
                raise ToolExecutionError(
                    "API_UNAVAILABLE",
                    f"HTTP {response.status_code}: "
                    "재시도 후에도 실패했습니다."
                )

            time.sleep(0.5 * attempt)
            continue

        # 그 외 HTTP 오류는 즉시 처리
        if not response.ok:
            raise ToolExecutionError(
                "API_HTTP_ERROR",
                f"HTTP {response.status_code}: "
                "요청을 처리할 수 없습니다."
            )

        # 5. JSON 응답 확인
        try:
            payload = response.json()
        except ValueError:
            raise ToolExecutionError(
                "INVALID_RESPONSE",
                "JSON 응답을 해석할 수 없습니다."
            )

        if not isinstance(payload, dict):
            raise ToolExecutionError(
                "INVALID_RESPONSE",
                "응답이 객체 형태가 아닙니다."
            )

        if payload.get("error"):
            raise ToolExecutionError(
                "API_HTTP_ERROR",
                "API가 요청 오류를 반환했습니다."
            )

        daily = payload.get("daily")

        if not isinstance(daily, dict):
            raise ToolExecutionError(
                "INVALID_RESPONSE",
                "일별 데이터가 없습니다."
            )

        dates = daily.get("time")
        temps = daily.get("temperature_2m_max")
        rains = daily.get("precipitation_sum")

        # 6. 요청한 날짜가 모두 존재하는지 확인
        expected_dates = [
            (start + timedelta(days=i)).isoformat()
            for i in range(days)
        ]

        if (
            dates != expected_dates
            or not isinstance(temps, list)
            or not isinstance(rains, list)
        ):
            raise ToolExecutionError(
                "INVALID_RESPONSE",
                "날짜 또는 측정값의 구조가 올바르지 않습니다."
            )

        if len(temps) != days or len(rains) != days:
            raise ToolExecutionError(
                "INVALID_RESPONSE",
                "측정값 개수가 조회 기간과 일치하지 않습니다."
            )

        # 7. 결측치와 데이터 타입 검증
        records = []

        for day, temp, rain in zip(dates, temps, rains):
            if temp is None or rain is None:
                raise ToolExecutionError(
                    "MISSING_DATA",
                    f"{day}의 기상 데이터가 누락되었습니다."
                )

            try:
                temp = float(temp)
                rain = float(rain)
            except (TypeError, ValueError, OverflowError):
                raise ToolExecutionError(
                    "INVALID_RESPONSE",
                    f"{day}에 올바르지 않은 숫자 값이 있습니다."
                )

            if not math.isfinite(temp) or not math.isfinite(rain):
                raise ToolExecutionError(
                    "INVALID_RESPONSE",
                    f"{day}의 기상 값에 NaN 또는 무한대가 포함되어 있습니다."
                )

            if rain < 0:
                raise ToolExecutionError(
                    "INVALID_RESPONSE",
                    f"{day}의 강수량이 음수입니다."
                )

            records.append({
                "date": day,
                "max_temp_c": temp,
                "precipitation_mm": rain
            })

        return records

    raise ToolExecutionError(
        "API_UNAVAILABLE",
        "API 요청에 실패했습니다."
    )

# 8. 기상 데이터 요약 도구
def get_weather_summary(
    start_date: str,
    end_date: str
) -> dict:

    records = fetch_weather(start_date, end_date)
    df = pd.DataFrame(records)

    return {
        "status": "success",
        "source": "Open-Meteo Historical Weather API",
        "location": "서울",
        "start_date": start_date,
        "end_date": end_date,
        "days": len(df),
        "average_daily_max_temp_c": round(
            float(df["max_temp_c"].mean()), 2
        ),
        "total_precipitation_mm": round(
            float(df["precipitation_mm"].sum()), 2
        )
    }

# 9. 허용된 도구의 입력값 검증 및 실행
def execute_tool(name, arguments):
    try:
        if name != "get_weather_summary":
            raise ToolExecutionError(
                "UNKNOWN_TOOL",
                "허용되지 않은 도구입니다."
            )

        if (
            not isinstance(arguments, dict)
            or set(arguments) != {"start_date", "end_date"}
        ):
            raise ToolExecutionError(
                "INVALID_ARGUMENT",
                "시작일과 종료일이 필요합니다."
            )

        if not all(
            isinstance(arguments[k], str)
            for k in ("start_date", "end_date")
        ):
            raise ToolExecutionError(
                "INVALID_ARGUMENT",
                "날짜는 문자열이어야 합니다."
            )

        return get_weather_summary(**arguments)

    except ToolExecutionError as e:
        return {
            "status": "error",
            "code": e.code,
            "message": e.message
        }

# 10. Tool Schema 정의
tools = [
    {
        "type": "function",
        "name": "get_weather_summary",
        "description": (
            "지정한 기간의 서울 과거 기상 데이터를 "
            "외부 API에서 조회하여 일최고기온 평균과 "
            "총강수량을 계산합니다."
        ),
        "parameters": {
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
        },
        "strict": True
    }
]

# 11. 잘못된 입력값 검증 예시
invalid_result = execute_tool(
    "get_weather_summary",
    {
        "start_date": "2026-10-07",
        "end_date": "2026-10-01"
    }
)

print("=== 잘못된 날짜 입력 ===")
print(invalid_result)

# 12. 실제 Tool Calling
question = (
    "2026년 10월 1일부터 7일까지 서울의 "
    "일최고기온 평균과 총강수량을 알려주세요."
)

instructions = (
    "실제 기상 데이터가 필요하면 도구를 사용하세요. "
    "도구가 반환한 수치와 날짜만 사용하세요. "
    "status가 error이면 수치를 추측하지 말고 "
    "조회 실패 사실을 설명하세요."
)

first_response = client.responses.create(
    model=MODEL,
    instructions=instructions,
    input=question,
    tools=tools,
    tool_choice="required",
    parallel_tool_calls=False
)

if first_response.status != "completed":
    raise RuntimeError(
        f"LLM 요청이 완료되지 않았습니다: "
        f"{first_response.status}"
    )

tool_outputs = []

# 13. 도구 호출 요청 확인
for call in first_response.output:
    if call.type != "function_call":
        continue

    print("\n=== 도구 호출 ===")
    print("도구:", call.name)
    print("매개변수:", call.arguments)

    try:
        arguments = json.loads(call.arguments)
        result = execute_tool(call.name, arguments)

    except (ValueError, TypeError) as e:
        result = {
            "status": "error",
            "code": "INVALID_ARGUMENT",
            "message": "도구 호출 인수를 해석할 수 없습니다."
        }

    print("실행 결과:", result)

    # 14. 도구 결과 전달 형식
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

# 15. 실행 결과를 LLM에 전달
final_response = client.responses.create(
    model=MODEL,
    previous_response_id=first_response.id,
    instructions=instructions,
    input=tool_outputs
)

if final_response.status != "completed":
    raise RuntimeError(
        f"최종 응답이 완료되지 않았습니다: "
        f"{final_response.status}"
    )

# 16. 최종 답변
print("\n=== LLM 최종 답변 ===")
print(final_response.output_text)
```

> 🖼️ (원본 교안 이미지: 위 코드의 실행 결과 화면. 노트에는 포함되지 않음)

> ✏️ **[실행 확인]** 2절과 같은 방법(Open-Meteo는 실제 호출, OpenAI는 가짜 클라이언트)으로 실행한 Python 쪽 출력입니다.
> ```text
> === 잘못된 날짜 입력 ===
> {'status': 'error', 'code': 'INVALID_ARGUMENT', 'message': '시작일이 종료일보다 늦습니다.'}
>
> === 도구 호출 ===
> 도구: get_weather_summary
> 매개변수: {"start_date": "2026-10-01", "end_date": "2026-10-07"}
> 실행 결과: {'status': 'success', 'source': 'Open-Meteo Historical Weather API', 'location': '서울', 'start_date': '2026-10-01', 'end_date': '2026-10-07', 'days': 7, 'average_daily_max_temp_c': 22.26, 'total_precipitation_mm': 5.2}
> ```
> 오류 상황은 실제로 만들기 어려우므로, `requests.get`을 가짜 응답을 돌려주는 함수로 바꿔 끼워 각 경로를 확인했습니다(입력은 `2026-10-01` ~ `2026-10-03`).
>
> | 상황 (가짜 응답) | 시도 횟수 | 결과 |
> | --- | --- | --- |
> | 정상 (연습문제 1의 가상 데이터) | 1 | `success`, 평균 20.67, 합계 7.0 |
> | 타임아웃이 계속 | 3 (대기 0.5s + 1.0s) | `API_UNAVAILABLE` |
> | 연결 실패 1번 후 정상 | 2 | `success` |
> | HTTP 503 1번 후 정상 | 2 | `success` |
> | HTTP 429가 계속 | 3 | `API_UNAVAILABLE` (`HTTP 429: 재시도 후에도 실패했습니다.`) |
> | HTTP 400 | 1 | `API_HTTP_ERROR` (재시도 없음) |
> | JSON이 아닌 본문 | 1 | `INVALID_RESPONSE` |
> | 10월 2일 기온이 `null` | 1 | `MISSING_DATA` (`2026-10-02의 기상 데이터가 누락되었습니다.`) |
> | 10월 2일 기온이 `"NaN"` | 1 | `INVALID_RESPONSE` (NaN 또는 무한대) |
> | 10월 3일 강수량이 `-1.0` | 1 | `INVALID_RESPONSE` (강수량이 음수) |
> | 날짜 하나가 빠짐 | 1 | `INVALID_RESPONSE` (날짜 또는 측정값의 구조) |
> | `daily` 항목이 없음 | 1 | `INVALID_RESPONSE` (일별 데이터가 없습니다) |
>
> `execute_tool()`에 직접 넣어 본 잘못된 입력도 모두 오류 결과로 바뀌었습니다: `"2026-13-01"` → `INVALID_ARGUMENT`(2절과 달리 한국어 메시지), `"20261001"` → `INVALID_ARGUMENT`, 숫자 `1` → `INVALID_ARGUMENT`(날짜는 문자열), `end_date` 누락 → `INVALID_ARGUMENT`, 도구 이름 `delete_all` → `UNKNOWN_TOOL`.

### 8. 코드 실행 과정 이해하기

앞선 코드를 단계별로 살펴보겠습니다.

**① 입력값 검증**

`date.fromisoformat()`을 이용하여 날짜 형식을 확인합니다.

시작일이 종료일보다 늦거나 조회 기간이 31일을 초과하면 API를 호출하기 전에 오류를 발생시킵니다.

**② 외부 API 요청**

`requests.get()`을 이용하여 실제 Open-Meteo API를 호출합니다.

**③ 재시도**

연결 실패, 타임아웃, HTTP 429 및 일부 서버 오류에 대해 최대 3회까지 시도합니다.

이번 예제에서는 시도 사이에 간단한 대기 시간을 적용했습니다.

실제 운영 환경에서는 API의 요청 제한 정책과 `Retry-After` 응답 헤더 등을 고려하여 재시도 간격을 설정하는 것이 좋습니다.

> ✏️ **[보충]** 코드의 `500 <= response.status_code <= 599`는 501(Not Implemented)처럼 재시도해도 소용없는 서버 오류까지 포함합니다. 원문이 "**일부** 서버 오류"라고 한 것과 달리 코드는 5xx 전체를 재시도합니다. 더 엄격하게 하려면 `in (429, 500, 502, 503, 504)`처럼 재시도할 코드만 나열할 수 있습니다.
>
> 또 `except` 순서도 의미가 있습니다. `requests.Timeout`·`requests.ConnectionError`도 `requests.RequestException`의 하위 클래스이므로, 위에서 먼저 잡지 않으면 아래 `except requests.RequestException`에 걸려 재시도 없이 끝납니다.

**④ 응답 데이터 검증**

응답에 필요한 날짜와 측정값이 모두 포함되어 있는지 확인합니다.

기온과 강수량을 숫자로 변환하고, `math.isfinite()`를 이용하여 NaN이나 무한대가 포함되어 있는지 확인합니다.

또한 강수량이 음수인지 확인하여 올바르지 않은 값을 검증합니다.

값이 누락되거나 데이터 구조 및 측정값에 문제가 있다면 정상적인 분석 결과를 반환하지 않습니다.

> ✏️ **[보충]** `float()`는 `"NaN"`, `"inf"` 같은 문자열도 숫자로 바꿔 버립니다(`float("NaN")` → `nan`). 그래서 `float()` 변환이 성공했다고 끝내지 않고 `math.isfinite()`로 한 번 더 검사하는 것입니다. 위 실행 확인 표의 `"NaN"` 경우가 여기서 걸렸습니다.
>
> `payload.get("error")` 검사는 Open-Meteo가 오류를 **HTTP 200과 함께** 보내는 경우를 대비한 것입니다. 실제로 확인한 Open-Meteo의 오류 응답은 HTTP 400과 함께 오기 때문에(2번 참고), 그 앞의 `if not response.ok`에서 먼저 처리됩니다.

**⑤ 결과 계산**

검증된 데이터를 Pandas DataFrame으로 변환하여 일최고기온 평균과 기간 강수량 합계를 계산합니다.

**⑥ 오류 결과 구조화**

오류가 발생하면 다음 항목을 포함한 딕셔너리를 반환합니다.

- `status`
- `code`
- `message`

> ✏️ **[보충]** 2절 코드와의 차이: 2절은 Python 기본 예외(`ValueError` 등)를 그대로 던지고 바깥에서 `str(e)`로 메시지만 전달했습니다. 3절은 `ToolExecutionError`라는 **직접 만든 예외 클래스**에 `code`를 담아 던지고, `execute_tool()` 안에서 잡아서 항상 딕셔너리로 돌려줍니다. 그래서 `execute_tool()`은 (예상한 오류에 대해서는) 예외를 밖으로 내보내지 않고, 13번 부분의 `try/except`는 `json.loads()`가 실패하는 경우 정도만 처리하면 됩니다.
>
> `fetch_weather()` 맨 끝의 `raise ToolExecutionError("API_UNAVAILABLE", ...)`는 실제로는 도달하지 않는 코드입니다. 반복문 안의 모든 경로가 `return`하거나, `raise`하거나, 마지막 시도에서는 `continue` 대신 `raise`하기 때문입니다. 나중에 코드를 고치다 실수로 빠져나가는 경로가 생겨도 `None`이 반환되지 않게 하는 안전장치입니다.

**⑦ Tool Calling 연결**

LLM이 선택한 도구와 매개변수를 Python에서 확인하고 실제 함수를 실행합니다.

**⑧ 최종 답변 생성**

도구의 정상 결과 또는 오류 결과를 LLM에 전달하여 최종 답변을 생성합니다.

이번 코드는 기본적인 오류 처리 예제입니다.

실제 서비스에서는 요청 로그, 호출 비용, 재시도 정책, 예상하지 못한 예외에 대한 처리, 응답 수치 검증 등을 추가로 구성할 수 있습니다.

### 9. 오류 결과를 LLM에 전달할 때 주의사항

Python 함수가 오류를 반환했을 때 LLM이 이를 올바르게 해석하도록 구성해야 합니다.

예를 들어 다음과 같은 오류가 반환되었다고 가정하겠습니다.

```json
{
  "status": "error",
  "code": "MISSING_DATA",
  "message": "2026-10-03의 기상 데이터가 누락되었습니다."
}
```

이때 LLM은 다음과 같이 응답해야 합니다.

> 요청하신 기간의 일부 기상 데이터가 누락되어 정확한 평균과 강수량 합계를 계산할 수 없습니다.

반면 다음과 같이 응답하면 문제가 있습니다.

> 누락된 날짜의 기온을 20°C로 가정하여 평균을 계산했습니다.

해당 가정은 사용자의 요청이나 데이터에 근거하지 않았기 때문입니다.

따라서 다음과 같은 기준을 설정할 수 있습니다.

| 도구 결과 | LLM의 적절한 후속 처리 |
| --- | --- |
| `success` | 반환된 실제 데이터를 이용하여 답변 |
| `INVALID_ARGUMENT` | 입력값 문제 안내 |
| `API_UNAVAILABLE` | 외부 데이터 조회 실패 안내 |
| `INVALID_RESPONSE` | 응답 구조 오류 안내 |
| `MISSING_DATA` | 필요한 데이터가 누락되었음을 안내 |

> ✏️ **[보충]** 7번 코드에는 위 표에 없는 코드도 있습니다: `UNKNOWN_TOOL`(허용되지 않은 도구), `API_HTTP_ERROR`(400·404 등 재시도하지 않는 HTTP 오류), `API_REQUEST_ERROR`(그 밖의 요청 오류). 모두 "조회 실패 안내"로 처리하면 됩니다.

이때 애플리케이션에서 오류의 종류를 판별하여 LLM에 전달하는 것은 가능합니다.

하지만 중요한 업무에서는 LLM의 문장 생성 결과만 신뢰하지 않고, 도구 오류 상태에 따라 후속 처리를 제한할 수도 있습니다.

예를 들어 데이터 조회에 실패했다면 분석 도구의 실행 자체를 중단하도록 구성하는 방법이 있습니다.

> ✏️ **[보충]** 가장 단순한 형태는 오류일 때 **LLM을 다시 부르지 않는** 것입니다. 예를 들어 15번 부분 앞에 `if result["status"] == "error":`로 미리 정해 둔 안내 문장을 출력하고 끝내면, LLM이 오류 상황에서 수치를 지어낼 가능성 자체가 없어집니다. 대신 답변이 딱딱해지고, LLM이 "날짜를 다시 확인해 주세요" 같은 맞춤 안내를 해 주는 장점은 잃습니다.

### 10. 오류 처리와 실행 결과 검증

Tool Calling을 구현한 뒤에는 정상적인 질문뿐 아니라 오류가 발생하는 상황도 함께 테스트해야 합니다.

예를 들어 다음과 같은 테스트를 수행할 수 있습니다.

| 테스트 상황 | 입력 또는 조건 | 기대 결과 |
| --- | --- | --- |
| 정상 요청 | 올바른 날짜 | 실제 API 조회 및 분석 |
| 시작일·종료일 오류 | 시작일이 종료일보다 늦음 | `INVALID_ARGUMENT` |
| 기간 초과 | 31일 초과 요청 | `INVALID_ARGUMENT` |
| 연결 실패 | 네트워크 연결 불가 | 제한된 재시도 후 오류 |
| API 오류 | HTTP 429·500 등 | 오류 유형에 따른 재시도 |
| 데이터 누락 | 특정 날짜의 값 누락 | `MISSING_DATA` |
| 응답 구조 변경 | 필요한 필드 없음 | `INVALID_RESPONSE` |
| LLM 해석 오류 | 반환값과 다른 수치 설명 | 최종 답변 검증 |

> ✏️ **[실행 확인]** 이 표의 "LLM 해석 오류"를 뺀 모든 항목을 7번 실행 확인에서 실제로 테스트했습니다. 연결 실패·HTTP 오류·데이터 누락처럼 일부러 만들기 어려운 상황은 `requests.get`을 가짜 함수로 바꿔 끼우는 방법(테스트에서는 **mock**이라고 부릅니다)으로 재현할 수 있습니다. 파이썬 표준 라이브러리의 `unittest.mock.patch`를 쓰면 같은 일을 더 간단하게 할 수 있습니다.

특히 다음 세 가지를 구분하여 평가하는 것이 중요합니다.

**① 도구 호출의 정확성**

LLM이 올바른 도구와 매개변수를 선택했는가?

**② 도구 실행의 정확성**

Python 함수가 실제 데이터를 조회하고 적절하게 처리했는가?

**③ 최종 답변의 정확성**

LLM이 도구 실행 결과를 정확하게 설명했는가?

예를 들어 API 요청이 성공했고 기상 데이터도 정확하게 계산되었더라도 LLM이 강수량을 잘못 설명할 수 있습니다.

따라서 최종 답변과 실제 도구 실행 결과의 일치 여부를 확인해야 합니다.

또한 모든 오류를 LLM에 맡겨 처리하기보다 입력값 검증, 권한 확인, 재시도 제한, 실행 중단 등 명확한 조건은 Python 코드에서 처리하도록 구성할 수 있습니다.

**Tool Calling 오류 처리의 핵심은 오류가 발생한 단계를 구분하고, 재시도할 문제와 즉시 중단할 문제를 판단하며, 잘못된 데이터를 이용한 후속 분석이나 근거 없는 답변이 생성되지 않도록 검증하는 것입니다.**

---

### 연습문제 3. Tool Calling의 오류 구분과 대응

다음 문제를 통해 Tool Calling에서 발생하는 오류를 구분하고 적절한 대응 방법을 선택해 보겠습니다.

#### 문제 1. 오류 유형과 처리 방법

외부 기상 API를 이용하여 데이터를 조회하는 과정에서 다음과 같은 문제가 발생했습니다.

**상황 A**

API 서버에 연결하지 못했습니다.

**상황 B**

시작일이 `2026-10-07`, 종료일이 `2026-10-01`로 전달되었습니다.

**상황 C**

HTTP 상태 코드는 200이지만 일부 날짜의 최고기온이 누락되어 있습니다.

**상황 D**

HTTP 상태 코드 429가 반환되었습니다.

1. 상황 A에서 고려할 수 있는 처리 방법은 무엇인가요?
2. 상황 B에서 동일한 요청을 반복하는 것이 적절한가요?
3. 상황 C에서 API 요청 성공만을 기준으로 분석을 진행해도 될까요?
4. 상황 D에서는 어떤 점을 고려하여 재시도해야 하나요?

#### 문제 2. 도구 실행 결과와 LLM의 후속 처리

다음과 같은 도구 실행 결과가 있습니다.

**결과 A**

```json
{
  "status": "success",
  "average_daily_max_temp_c": 20.5,
  "total_precipitation_mm": 12.0
}
```

**결과 B**

```json
{
  "status": "error",
  "code": "MISSING_DATA",
  "message": "기상 데이터가 누락되었습니다."
}
```

*결과 A의 수치는 연습문제를 위한 가상의 값입니다.*

1. 결과 A에서는 LLM이 어떤 정보를 활용하여 답변할 수 있나요?
2. 결과 B에서는 LLM이 어떤 내용을 사용자에게 안내해야 하나요?
3. 결과 B에서 LLM이 임의로 평균 일최고기온을 생성하면 어떤 문제가 있나요?
4. 도구 실행 결과와 최종 답변을 별도로 검증해야 하는 이유는 무엇인가요?

> ✏️ **[표현 수정]** 3번 원문 "임의로 평균기온을 생성하면" → "임의로 평균 일최고기온을 생성하면". 결과 A의 지표는 `average_daily_max_temp_c`(평균 일최고기온)이고, 2절 8번에서 이를 "평균기온"이라고 부르지 않도록 주의하라고 했기 때문에 용어를 맞췄습니다.

#### 문제 3. 데이터 분석 Agent의 오류 처리 설계

다음 도구들을 활용하는 Agent를 구현하려고 합니다.

- `get_sales_data()`: 매출 데이터 조회
- `validate_sales_data()`: 매출 데이터 검증
- `calculate_sales_growth()`: 매출 증감률 계산
- `get_weather_data()`: 기상 데이터 조회

사용자는 다음과 같이 요청했습니다.

> 매출 변화를 분석하고 같은 기간의 날씨 정보와 비교해 주세요.

그런데 다음과 같은 문제가 발생할 수 있습니다.

- 매출 데이터에 결측치가 존재합니다.
- 기상 API가 일시적으로 응답하지 않습니다.
- LLM이 잘못된 기간을 매개변수로 전달합니다.

1. 매출 데이터의 결측치가 발견되면 어떻게 처리하는 것이 적절한가요?
2. 기상 API가 일시적으로 응답하지 않으면 어떤 대응 방법을 고려할 수 있나요?
3. 잘못된 기간이 전달되었는지 어떻게 확인할 수 있나요?
4. 최종 결과를 생성하기 전에 어떤 사항을 검증해야 하나요?

<details>
<summary><b>예시 답안 (클릭해서 펼치기)</b></summary>

**1. 오류 유형과 처리 방법**

1. 일시적인 연결 문제일 수 있으므로 제한된 횟수의 재시도를 고려할 수 있습니다.
2. 적절하지 않습니다. 시작일이 종료일보다 늦으므로 입력값을 수정해야 합니다.
3. 안 됩니다. HTTP 요청이 성공하더라도 필요한 데이터가 누락되면 정확한 분석 결과를 얻기 어려우므로 데이터 완전성을 확인해야 합니다.
4. API의 요청 제한 정책을 확인하고, 적절한 대기 시간을 적용하여 제한된 횟수만큼 재시도할 수 있습니다.

> ✏️ **[보충]** 7번 코드로 각 상황을 처리하면: A → 최대 3회 시도 후 `API_UNAVAILABLE`, B → API 호출 없이 `INVALID_ARGUMENT`, C → `MISSING_DATA`, D → 최대 3회 시도 후 `API_UNAVAILABLE`(실행 확인 표 참고). D의 "적절한 대기 시간"은 서버가 `Retry-After` 헤더로 알려 주는 경우가 많은데, 7번 코드는 이 헤더를 읽지 않고 0.5초·1.0초로 고정해서 기다립니다.

**2. 도구 실행 결과와 LLM의 후속 처리**

1. 기간 중 일최고기온 평균이 20.5°C이고 강수량 합계가 12.0mm라는 정보를 설명할 수 있습니다.
2. 필요한 기상 데이터가 누락되어 분석 결과를 계산할 수 없다는 사실을 안내해야 합니다.
3. 실제 데이터에 근거하지 않은 수치를 생성하는 문제가 발생합니다.
4. Python 함수가 올바른 값을 반환하더라도 LLM이 수치를 잘못 해석하거나 근거 없는 정보를 추가할 수 있기 때문입니다.

> ✏️ **[보충]** 결과 A에는 `start_date`·`end_date`·`source`가 없습니다. 그래서 LLM은 "어느 기간의 값인지"를 결과만 보고는 알 수 없고 질문에 의존해야 합니다. 2절 5번과 2절 연습문제 2-2에서 본 것처럼, 결과에 기간을 넣어야 "질문한 기간과 실제 조회한 기간이 같은가"를 확인할 수 있습니다.

**3. 데이터 분석 Agent의 오류 처리 설계**

1. 결측치의 종류와 의미를 확인하고, 사전에 정의된 처리 기준이 없다면 분석을 중단하거나 사람의 검토를 요청할 수 있습니다.
2. 타임아웃과 일시적인 연결 실패 등을 구분하여 제한된 재시도를 적용할 수 있습니다. 반복적으로 실패하면 오류를 반환해야 합니다.
3. 사용자 질문의 기간과 실제 Tool Calling 매개변수를 비교하고, 조회 결과의 날짜 범위도 확인해야 합니다.
4. 데이터 조회 성공 여부, 날짜와 집계 기준의 일치 여부, 결측치와 데이터 타입, 계산 결과, LLM의 최종 답변이 실제 도구 결과와 일치하는지 확인해야 합니다.

</details>

---

## 중요 개념 정리

| 개념 | 설명 |
| --- | --- |
| 외부 데이터 연동 | 외부 API나 데이터베이스 등의 데이터 소스와 연결하는 과정 |
| API Endpoint | 특정 API 기능에 접근하기 위한 URL |
| Query Parameter | API 요청 시 전달하는 조회 조건 |
| HTTP 상태 코드 | API 요청의 처리 결과를 나타내는 코드 |
| JSON | 프로그램 간 구조화된 데이터를 교환하기 위한 형식 |
| Tool Schema | 도구의 이름·기능·입력 매개변수 등을 정의하는 명세 |
| 입력값 검증 | 도구에 전달된 매개변수의 형식과 허용 조건을 확인하는 과정 |
| 예외 처리 | 프로그램 실행 중 발생한 오류에 대응하는 방법 |
| 타임아웃 | 정해진 시간 안에 요청이 완료되지 않는 상황 |
| 재시도 | 일시적인 오류에 대해 작업을 다시 실행하는 방식 |
| 데이터 검증 | 응답 데이터의 구조·값·누락 여부를 확인하는 과정 |
| Tool Result | 실제 도구 실행 후 반환된 결과 |
| 오류 결과 | 실패 유형과 내용을 구조화하여 반환하는 정보 |
| 실행 중단 조건 | 오류나 필수 조건 미충족 시 후속 작업을 중단하는 기준 |
| 결과 검증 | 실제 데이터와 계산값, 최종 답변의 일치 여부를 확인하는 과정 |

## 이번 강의 핵심 정리

1. 데이터 분석 Agent는 Python 함수와 외부 API를 연결하여 실제 데이터를 조회하고 처리할 수 있습니다.
2. 외부 API에서는 Endpoint와 매개변수를 이용하여 필요한 데이터를 요청하고 JSON 등의 형식으로 결과를 받을 수 있습니다.
3. Tool Calling을 이용하면 LLM이 사용자 질문에 필요한 도구와 매개변수를 선택하도록 구성할 수 있습니다.
4. 실제 외부 API 요청과 데이터 처리는 Python 함수가 수행하며, LLM은 도구 실행 결과를 바탕으로 답변을 생성할 수 있습니다.
5. API 요청이 성공하더라도 필요한 데이터가 올바르게 반환되었는지는 별도로 검증해야 합니다.
6. Tool Calling에서는 도구 선택 오류·매개변수 오류·API 통신 오류·데이터 품질 오류·결과 해석 오류 등을 구분해야 합니다.
7. 일시적인 연결 실패나 서버 오류에는 제한된 재시도를 고려할 수 있지만, 잘못된 입력값이나 권한 문제는 원인을 먼저 해결해야 합니다.
8. 도구 실행 결과를 정상 상태와 오류 상태로 구분하면 LLM이 실패 상황을 적절하게 설명하도록 구성하는 데 도움이 됩니다.
9. 도구가 정상 실행되었더라도 LLM이 반환값을 잘못 해석할 수 있으므로 최종 답변의 정확성을 확인해야 합니다.
10. Tool Calling 기반 데이터 연동은 **도구 선택 → 입력값 검증 → 외부 데이터 조회 → 응답 데이터 검증 → 결과 처리 → LLM 답변 생성 → 최종 결과 검증**의 흐름으로 구성할 수 있습니다.

---

## 질문 · 더 알아볼 것



---

## ✏️ 수정 내역

원문에서 개념상 오류나 실행되지 않는 코드는 발견되지 않았습니다. 고친 것은 "앞선 강의"·"다음 섹션" 같은 **지칭 표현**(대부분 같은 강의의 앞뒤 절을 가리킴), **오타 1곳**, 연습문제의 **용어 1곳**입니다. 나머지는 보충 설명과 실행 확인입니다.

전체 코드 3개(1절 6번, 2절 6번, 3절 7번)는 `requests`·`pandas` 3.1.2(Python 3.14) 환경에서 실행했습니다. **Open-Meteo API는 실제로 호출**했고(2026-12-17), OpenAI API는 호출하지 않고(API 키·비용) **LLM 응답만 흉내 내는 가짜 클라이언트**로 바꿔 끼워 Python 쪽 흐름과 숫자를 확인했습니다. 3절의 재시도·오류 경로는 `requests.get`을 가짜 응답으로 바꿔 확인했습니다. 모델이 실제로 어떤 도구를 고르고 어떤 문장으로 답하는지는 확인하지 않았습니다. 검증은 프로젝트와 분리된 임시 환경(`uv run --no-project --with requests --with pandas ...`)에서 했습니다.

| # | 위치 | 종류 | 원문 | 수정 / 추가 내용 |
| --- | --- | --- | --- | --- |
| 1 | 전체 | 형식 | Notion `<aside>`, 커스텀 이모지 `<img>`, 빈 박스(PDF·목차·사용 프로그램·실습 파일) | 태그 제거, 빈 박스 삭제, 학습 목표는 섹션으로 유지 |
| 2 | 전체 | 형식 | `image.png` 9곳 (이미지 자리) | 🖼️ 표시로 원본 이미지 자리만 남김 |
| 3 | 연습문제 1~3 | 형식 | Notion 토글 "예시 답안" | `<details>` 접기 블록으로 변환 |
| 4 | 전체 | 형식 | 언어 표시 없는 코드 블록 | 내용에 맞게 `json` / `python` / `bash` / `text` 표시 추가 |
| 5 | 연습문제 1~3 | 형식 | 제목 없음 ("연습문제 1.") | 1강 노트와 맞춰 주제를 붙인 제목 추가 |
| 6 | 이번에 배울 것 | 표현 수정 | "앞선 강의에서는" | "앞선 1강에서는" |
| 7 | 1절 도입 | 실행 확인 | "실제 값은 API를 호출하여 확인합니다." | 실제 조회값 위치 안내 |
| 8 | 1절 1번 | 보충 | (없음) | 프로젝트의 `weather_daily.csv`와의 관계(CSV 방식 vs API 방식) |
| 9 | 1절 2번 | 보충 | (없음) | `timezone`이 "하루"의 경계를 정함, 생략 시 GMT 기준 |
| 10 | 1절 3번 | 보충 | (없음) | `params`가 Query Parameter로 붙는 과정, `response.url` |
| 11 | 1절 3번 | 실행 확인 | 값을 생략한 응답 구조 | 실제 `data.keys()`, 격자 좌표(37.57469/126.96)로 응답, `daily_units` |
| 12 | 1절 4번 | 보충 | (없음) | `null` → `NaN`, pandas `mean()`·`sum()`이 누락값을 조용히 건너뜀 |
| 13 | 1절 6번 | 표현 수정 | "다음 섹션에서 다룹니다" | "2절에서 다룹니다" |
| 14 | 1절 6번 | 보충 | (없음) | `requests`는 `openai`와 함께 설치되지 않아 따로 추가해야 함 (이 프로젝트에는 추가됨) |
| 15 | 1절 6번 | 실행 확인 | 실행 결과 이미지 | 실제 API 조회 결과 표와 요약(평균 22.26°C, 합계 5.2mm), 손 검산 |
| 16 | 1절 6번 | 실행 확인 | (없음) | 잘못된 날짜 4가지 결과, `fromisoformat()`이 `"20261001"`도 받는 이유, 13월은 영어 메시지, 미래 날짜는 HTTP 400 |
| 17 | 1절 6번 ⑦ | 보충 | (없음) | `float()`·`round()`로 감싸는 이유 (`numpy.int64`는 `json.dumps()` 불가) |
| 18 | 1절 8번 | 보충 | (없음) | JSON Schema `"format": "date"`와 Python 검증의 역할 분담 |
| 19 | 1절 8번 | 표현 수정 | "다음 섹션에서는" | "2절에서는" |
| 20 | 1절 8번 | 보충 | (없음) | 2·3절에서 함수 이름이 바뀜 |
| 21 | 1절 9번 | 보충 | (없음) | 오류 유형별로 실제 발생하는 예외와 1절 코드의 `except` 대응표 |
| 22 | 1절 10번 | 보충 | (없음) | Open-Meteo 무료 API의 비상업적 이용 조건, 상업 서비스는 약관 확인 |
| 23 | 연습문제 1 | 실행 확인 | (없음) | 문제 2의 가상 데이터를 3절 코드로 계산하면 20.67 / 7.0 |
| 24 | 2절 도입 | 표현 수정 | "앞선 강의에서는" | "앞선 1절에서는" |
| 25 | 2절 1번 | 표현 수정 | "앞선 강의에서는" | "앞선 1절에서는" |
| 26 | 2절 1번 | 보충 | (없음) | 실제 `arguments`는 JSON 문자열로 옴 |
| 27 | 2절 2번 | 보충 | (없음) | 하루 조회는 시작일 = 종료일, "10월 첫째 주"의 모호함 |
| 28 | 2절 3번 | 보충 | (없음) | `instructions`에 오늘 날짜를 넣는 예시 코드 |
| 29 | 2절 4번 | 표현 수정 | "앞선 섹션에서는" | "앞선 1절에서는" |
| 30 | 2절 4번 | 보충 | (없음) | `fetch_weather_data()`는 `records`만 반환, 출처·`status`는 도구 함수가 붙임 |
| 31 | 2절 5번 | 보충 | (없음) | 필드 이름에 단위(`_c`, `_mm`)를 붙이는 효과 |
| 32 | 2절 6번 | 보충 | (없음) | 필요한 패키지가 이미 모두 설치되어 있음 |
| 33 | 2절 6번 | 실행 확인 | 실행 결과 이미지 | 두 질문의 Python 쪽 출력, LLM 요청 4회, 잘못된 날짜 시 영어 메시지 전달, 모델 이름 주의 |
| 34 | 2절 6번 | 보충 | (없음) | 두 번째 요청에 `instructions`를 다시 넘기는 이유 (`previous_response_id`로 이어지지 않음) |
| 35 | 2절 6번 | 표현 수정 | "앞선 강의에서 학습한 Agent Loop" | "1강 3절에서 학습한 Agent Loop" |
| 36 | 2절 6번 | 보충 | (없음) | 오류를 결과로 바꿔 전달하는 구조, `code`가 없는 한계 → 3절에서 개선 |
| 37 | 2절 7번 | 보충 | (없음) | 중간 과정을 `print`하는 것이 세 가지 정확성을 구분하는 장치 |
| 38 | 2절 8번 | 보충 | (없음) | 평균 일최고기온(22.26°C)과 일평균기온 차이, `weather_daily.csv`는 일평균기온이라 섞으면 안 됨 |
| 39 | 2절 10번 | 보충 | (없음) | 날짜 기준 불일치 예(UTC 매출 vs 한국 날짜 기상), "첫째 주" 정의 |
| 40 | 연습문제 2 | 실행 확인 | (없음) | 10월 1~3일 강수량 0.0mm vs 1~7일 5.2mm, 형식 검사로는 못 잡는 오류 |
| 41 | 3절 도입 | 표현 수정 | "앞선 강의에서는" | "앞선 2절에서는" |
| 42 | 3절 1번 | 표현 수정 | "앞선 강의에서는" | "앞선 2절에서는" |
| 43 | 3절 2번 | 실행 확인 | (없음) | 날짜를 뒤바꾼 실제 요청 → HTTP 400과 `reason` 본문 |
| 44 | 3절 3번 | 오타 수정 | "늦으므로올바른" | "늦으므로 올바른" |
| 45 | 3절 3번 | 보충 | (없음) | 코드 조각 실행에는 `from datetime import date` 필요 |
| 46 | 3절 3번 | 보충 | (없음) | 미래 날짜 검사가 없음, Python에서 먼저 막는 방법 |
| 47 | 3절 4번 | 보충 | (없음) | 멱등성, 지수 백오프, `urllib3.util.Retry`·`tenacity` |
| 48 | 3절 5번 | 보충 | (없음) | 누락값을 0으로 대체(13.0°C) vs 건너뛰기(19.5°C) 계산 |
| 49 | 3절 6번 | 보충 | (없음) | 가상 값과 실제 조회값 비교 |
| 50 | 3절 6번 | 보충 | (없음) | `code`는 프로그램 분기용 값 |
| 51 | 3절 7번 | 실행 확인 | 실행 결과 이미지 | 실제 실행 출력, 가짜 응답 12가지와 잘못된 입력 5가지의 결과표 |
| 52 | 3절 8번 ③ | 보충 | (없음) | 코드는 5xx 전체를 재시도함("일부"와 차이), `except` 순서의 의미 |
| 53 | 3절 8번 ④ | 보충 | (없음) | `float("NaN")`이 통과하는 이유, `payload.get("error")` 검사의 의미 |
| 54 | 3절 8번 ⑥ | 보충 | (없음) | 2절과 3절의 오류 처리 구조 차이, 끝의 도달하지 않는 `raise` |
| 55 | 3절 9번 | 보충 | (없음) | 표에 없는 오류 코드 3가지 (`UNKNOWN_TOOL` 등) |
| 56 | 3절 9번 | 보충 | (없음) | 오류일 때 LLM을 다시 부르지 않는 방식의 장단점 |
| 57 | 3절 10번 | 실행 확인 | (없음) | 표의 항목을 실제로 테스트함, mock과 `unittest.mock.patch` |
| 58 | 연습문제 3 | 표현 수정 | "임의로 평균기온을 생성하면" | "임의로 평균 일최고기온을 생성하면" (2절 8번과 용어 통일) |
| 59 | 연습문제 3 | 보충 | (없음) | 7번 코드로 상황 A~D를 처리한 결과, `Retry-After`를 읽지 않음 |
| 60 | 연습문제 3 | 보충 | (없음) | 결과 A에 기간·출처가 없어 기간 검증이 불가능 |
