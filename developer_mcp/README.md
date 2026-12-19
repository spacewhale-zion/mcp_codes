# Developer Assistant MCP Server

A Python MCP server example for a sample email organizer project. It provides two tools (`count_line` and `search_files`), project information and file resources, and a `review_code` prompt. `client.py` connects to the server in-process and demonstrates listing and calling these capabilities.

## Setup

From this folder, create and activate a virtual environment, then install the dependencies:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run

Start the MCP Inspector in development mode:

```powershell
mcp dev server.py
```

To run the example client in a separate terminal:

```powershell
python client.py
```

`mcp dev` uses the MCP Inspector, which requires Node.js and `npx` to be available.
