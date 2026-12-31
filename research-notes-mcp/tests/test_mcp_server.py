import asyncio
import sys

from pathlib import Path

from mcp import Client, StdioServerParameters


BASE_DIR = Path(__file__).resolve().parent.parent


async def main():

    server = StdioServerParameters(
        command=sys.executable,
        args=[str(BASE_DIR / "server.py")],
        cwd=BASE_DIR
    )

    async with Client(server) as client:

        # Discover available tools

        result = await client.list_tools()

        for tool in result.tools:

            print(tool.name)

        # Execute diagnostic tool

        response = await client.call_tool(
            "server_status",
            {}
        )

        print(response.structured_content)


if __name__ == "__main__":

    asyncio.run(main())