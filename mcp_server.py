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
