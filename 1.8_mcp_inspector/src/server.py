from mcp.server import MCPServer

mcp = MCPServer("Developer Assistant")


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two integers and return their sum."""

    return a + b


@mcp.tool()
def divide(a: float, b: float) -> float:
    """Divide the first number by the second number."""

    if b == 0:
        raise ValueError("Division by zero is not allowed")

    return a / b


@mcp.tool()
def analyze_code(code: str) -> str:
    """Calculate basic statistics for Python source code."""

    lines = code.splitlines()

    total_lines = len(lines)

    non_empty_lines = sum(
        1 for line in lines
        if line.strip()
    )

    characters = len(code)

    return (
        f"Total lines: {total_lines}\n"
        f"Non-empty lines: {non_empty_lines}\n"
        f"Characters: {characters}"
    )


@mcp.resource("project://info")
def project_info() -> str:
    """Return information about the current project."""

    return """
    Project: Developer Assistant
    Language: Python
    Author: Aryan Raj
    Version: 1.0.0
    """


@mcp.prompt()
def review_code(code: str) -> str:
    """Generate a prompt for reviewing Python code."""

    return f"""
    Review the following Python code.

    Identify:
    1. Logical errors
    2. Performance issues
    3. Code quality problems
    4. Possible improvements

    Code:
    {code}
    """
    
if __name__ == "__main__":
    mcp.run()