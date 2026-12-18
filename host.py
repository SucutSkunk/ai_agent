import asyncio
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from mcp import Client, StdioServerParameters
from openai import AsyncOpenAI


# 1. 환경변수 불러오기
BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

MODEL = os.getenv("LLM_MODEL", "gpt-5.6-luna")


# 2. MCP Server 실행 정보 설정
server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(BASE_DIR / "server.py")]
)


async def main():

    if not os.getenv("OPENAI_API_KEY"):
        print(".env 파일에 OPENAI_API_KEY를 설정해 주세요.")
        return

    # 3. 사용자 질문 입력
    example = (
        "지난주 매출은 1,000만 원이고 "
        "이번 주는 700만 원입니다. 증감률을 알려주세요."
    )

    question = input(
        "질문 입력 (Enter를 누르면 예시 사용): "
    ).strip() or example

    print("[1] 사용자 질문", question)

    # 4. OpenAI API Client 및 MCP Client 생성
    async with AsyncOpenAI() as llm, Client(server_params) as mcp_client:

        # 5. MCP Server의 도구 목록 조회
        catalog = await mcp_client.list_tools()

        print(
            "[2] 서버 도구 목록",
            [tool.name for tool in catalog.tools]
        )

        # 6. MCP 도구 명세를 OpenAI API 형식으로 변환
        tools = [
            {
                "type": "function",
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.input_schema
            }
            for tool in catalog.tools
            if tool.name == "get_sales_change"
        ]

        if not tools:
            print("매출 증감률 도구를 찾지 못했습니다.")
            return

        # 7. 첫 번째 LLM 호출
        first = await llm.responses.create(
            model=MODEL,
            instructions=(
                "두 주의 매출이 모두 있으면 원 단위 정수로 변환해 "
                "매출 증감률 도구를 호출하세요. "
                "금액이 빠졌다면 추측하지 말고 필요한 금액을 물어보세요."
            ),
            input=question,
            tools=tools,
            tool_choice="auto",
            parallel_tool_calls=False
        )

        # 8. LLM의 도구 호출 요청 확인
        calls = [
            item for item in first.output
            if item.type == "function_call"
        ]

        if not calls:
            print("[3] 도구 호출 없이 응답", first.output_text)
            return

        call = calls[0]
        args = json.loads(call.arguments)

        print("[3] LLM의 호출 요청", call.name, args)

        # 9. 실행할 도구 검증
        if call.name != "get_sales_change":
            print("허용되지 않은 도구입니다.")
            return

        # 10. MCP Server에 도구 실행 요청
        result = await mcp_client.call_tool(
            call.name,
            args
        )

        data = result.structured_content

        if result.is_error or data is None:
            print("도구 응답 확인 필요:", result.content)
            return

        print("[4] MCP Server 반환값", data)

        # 11. 도구 실행 결과 구성
        tool_output = {
            "type": "function_call_output",
            "call_id": call.call_id,
            "output": json.dumps(
                data,
                ensure_ascii=False
            )
        }

        # 12. 두 번째 LLM 호출
        final = await llm.responses.create(
            model=MODEL,
            previous_response_id=first.id,
            input=[tool_output],
            instructions=(
                "도구 결과에 근거해 매출의 증감 방향과 비율을 "
                "한국어로 설명하세요. "
                "status가 error이면 계산할 수 없는 이유를 설명하세요."
            )
        )

        # 13. 최종 답변 출력
        print("[5] 최종 답변", final.output_text)


if __name__ == "__main__":
    asyncio.run(main())