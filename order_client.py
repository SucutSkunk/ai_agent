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