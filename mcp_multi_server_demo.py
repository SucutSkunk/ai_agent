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