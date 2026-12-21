# AI Agent & MCP 실습

강의 노트는 [lecture_notes/README.md](lecture_notes/README.md)에 장별로 정리되어 있습니다.

실습 노트북과 스크립트는 데이터 파일을 상대 경로로 읽기 때문에 모두 프로젝트 루트에 둡니다.

## 실습 노트북

| 파일 | 강의 |
| --- | --- |
| `1장1강 AI Agent의 개념과 활용 실습문제.ipynb` | 1장 1강 |
| `1장2강 Agent 구조와 업무 흐름 설계 실습문제.ipynb` | 1장 2강 |
| `2장1강 Tool Calling의 개념과 구조 실습문제.ipynb` | 2장 1강 |
| `2장2강 Tool Calling을 활용한 데이터 연동 실습문제.ipynb` | 2장 2강 |
| `3장1강 MCP의 개념과 구조 실습문제.ipynb` | 3장 1강 |
| `3장2강 MCP를 활용한 외부 도구 연동 실습문제.ipynb` | 3장 2강 |

## 실습 스크립트 (3장)

| 파일 | 내용 |
| --- | --- |
| `server.py` | 직접 만든 MCP Server |
| `client.py` | `server.py`에 연결하는 MCP Client |
| `host.py` | LLM과 MCP Client를 잇는 Host |
| `mcp_sales_demo.py`, `mcp_multi_server_demo.py` | 3장 1강 데모 |
| `existing_mcp_client.py` | 3장 2강: Everything MCP Server 연결 |

## 데이터

| 파일 | 사용처 |
| --- | --- |
| `online_retail.csv` | 1~3장 실습 |
| `MCP_Ch3_Only/online_retail.sqlite` | 3장 1강 실습 |
| `weather_daily.csv`, `API_Examples/` | 2장 2강 실습 |
| `olist_*.csv` | 아직 사용하는 실습 없음 (4장 예정 자료로 추정) |

## 실행

```bash
uv sync
uv run existing_mcp_client.py
```

노트북에서는 `asyncio.run(main())` 대신 `await main()`으로 실행합니다.
