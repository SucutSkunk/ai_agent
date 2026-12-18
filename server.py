from mcp.server import MCPServer

# 1. MCP Server 생성
mcp = MCPServer("sales-analysis")


# 2. 도구 등록
@mcp.tool()
def get_sales_change(
    previous_sales: int,
    current_sales: int
) -> dict[str, str | float]:
    """지난주와 이번 주 매출을 원 단위 정수로 받아 증감률(%)을 계산합니다."""

    # 이전 매출 검증
    if previous_sales <= 0:
        return {
            "status": "error",
            "message": "지난주 매출이 0 이하입니다."
        }

    # 매출 증감률 계산
    growth = (
        (current_sales - previous_sales)
        / previous_sales
        * 100
    )

    # 계산 결과 반환
    return {
        "status": "success",
        "growth_rate": round(growth, 2)
    }


# 3. MCP Server 실행
if __name__ == "__main__":
    mcp.run()