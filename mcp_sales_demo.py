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