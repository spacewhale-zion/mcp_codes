import json

from mcp.server import MCPServer

mcp=MCPServer("Developer Assistant")

#sample project data
PROJECT={
    "name":"Email Organizer",
    "language":"Python",
    "description":"AI-powered email classification"
}

FILES={
    "main.py":"def add(a,b):\n    return a+b",
    "config.py":"PORT=8000"
}

#Tools

@mcp.tool()
def count_line(code:str)->int:
    """Count the number of lines in source code."""
    
    return len(code.splitlines())

@mcp.tool()
def search_files(keyword:str)->list[str]:
    """Find project files containing a keyword."""
    
    return [
        filename
        for filename,content in FILES.items()
        if keyword.lower() in content.lower()
    ]
    
#Resources
@mcp.resource("project://info")
def project_info() -> str:
    """Return information about the project."""
    
    return json.dumps(PROJECT,indent=2)

@mcp.resource("project://files/{filename}")
def read_file(filename:str)->str:
    """Retrieve a project source file."""
    
    if filename not in FILES:
        raise FileNotFoundError("File not found")

    return FILES[filename]

#PROMPTS

@mcp.prompt()

def review_code(code: str, language: str) -> str:
    """Generate a source code review prompt."""

    return f"""
    Review this {language} code:

    {code}

    Evaluate correctness, time complexity,
    space complexity, edge cases and readability.

    Suggest improvements with explanations.
    """.strip()
