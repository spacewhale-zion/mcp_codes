import logging
from mcp.server import MCPServer
from app_context import AppContext, app_lifespan
from mcp.server.mcpserver import Context

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

mcp = MCPServer[AppContext](
    name="research-notes-mcp",
    version="0.1.0",
    instructions=(
        "A research notes management server. "
        "Use this server to create, retrieve, update, "
        "delete, search and organize research notes."
    ),
    lifespan=app_lifespan
)



@mcp.tool()
def server_status(
    ctx: Context[AppContext]
) -> dict[str, str]:

    """Verify that the server and its dependencies are initialized."""

    app_context = ctx.request_context.lifespan_context

    note_service = app_context.note_service

    return {
        "status": "running",
        "service": type(note_service).__name__
    }
    

if __name__ == "__main__":

    mcp.run(transport="stdio")