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