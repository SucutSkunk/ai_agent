import asyncio
import json
import os
import math

from mcp import Client, StdioServerParameters, MCPError
from mcp.types import TextContent, TextResourceContents


# 1. 기존 MCP Server 연결 설정
def create_server_config():
    package = "@modelcontextprotocol/server-everything"

    # Windows에서는 cmd를 통해 npx 실행
    if os.name == "nt":
        return StdioServerParameters(
            command="cmd",
            args=["/c", "npx", "-y", package]
        )

    # macOS / Linux
    return StdioServerParameters(
        command="npx",
        args=["-y", package]
    )


# 2. MCP Client 연결 및 기능 확인
async def main():
    server_config = create_server_config()

    async with Client(server_config) as client:

        # 3. 연결된 Server 정보
        print("=== MCP Server 연결 정보 ===")

        if client.server_info is not None:
            print("Server 이름:", client.server_info.name)

        print("프로토콜 버전:", client.protocol_version)

        capabilities = client.server_capabilities

        print("Tools 지원:", capabilities.tools is not None)
        print("Resources 지원:", capabilities.resources is not None)
        print("Prompts 지원:", capabilities.prompts is not None)

        print("프로토콜 버전:", client.protocol_version)

        # 4. Tools 목록 조회
        tools_result = await client.list_tools()

        print("\n=== Tools ===")

        for tool in tools_result.tools:
            print("\n도구 이름:", tool.name)
            print("설명:", tool.description)

        # 5. echo 도구의 입력 스키마 확인
        echo_tool = next(
            (
                tool
                for tool in tools_result.tools
                if tool.name == "echo"
            ),
            None
        )

        if echo_tool is None:
            raise RuntimeError("echo 도구를 찾지 못했습니다.")

        print("\n=== echo 입력 Schema ===")
        print(json.dumps(
            echo_tool.input_schema,
            ensure_ascii=False,
            indent=2
        ))

        # 6. Resources 목록 조회
        resources_result = await client.list_resources()

        print("\n=== Resources ===")

        for resource in resources_result.resources:
            print("이름:", resource.name)
            print("URI:", resource.uri)

        # 7. Resource Templates 목록 조회
        templates_result = (
            await client.list_resource_templates()
        )

        print("\n=== Resource Templates ===")

        for template in templates_result.resource_templates:
            print("이름:", template.name)
            print("URI:", template.uri_template)

        # 8. Prompts 목록 조회
        prompts_result = await client.list_prompts()

        print("\n=== Prompts ===")

        for prompt in prompts_result.prompts:
            print("이름:", prompt.name)
            print("설명:", prompt.description)

        # 9. 실제 Tool 호출
        print("\n=== echo Tool 실행 ===")

        tool_result = await client.call_tool(
            "echo",
            {"message": "MCP 연결 테스트"}
        )

        print("도구 실행 오류:", tool_result.is_error)

        for content in tool_result.content:
            if isinstance(content, TextContent):
                print("실행 결과:", content.text)

        # 10. 실제 Resource 조회
        print("\n=== Resource 조회 ===")

        resource_result = await client.read_resource(
            "demo://resource/collection/summer-specials"
        )

        for content in resource_result.contents:
            if isinstance(content, TextResourceContents):
                print("URI:", content.uri)
                print("내용:", content.text[:200])

        # 11. 실제 Prompt 조회
        print("\n=== Prompt 조회 ===")

        prompt_result = await client.get_prompt(
            "simple-prompt",
            arguments={}
        )

        for message in prompt_result.messages:
            print("역할:", message.role)

            if isinstance(message.content, TextContent):
                print("내용:", message.content.text)


# 12. 실행
if __name__ == "__main__":
    asyncio.run(main())