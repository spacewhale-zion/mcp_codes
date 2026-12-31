# Research Notes MCP

A Python MCP server backed by SQLite. The project separates note handling into
Pydantic models, a `NoteService`, and a SQLite `NoteRepository`. The repository
supports creating, retrieving, listing, updating, deleting, searching, and
filtering notes by tag. The server currently registers a `server_status` tool
that confirms the service has initialized.

## Requirements

- Python 3.10 or newer
- Pydantic 2

## Setup

From this directory, create and activate a virtual environment, then install the
dependencies:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run the MCP server

```powershell
python server.py
```

The server uses the stdio transport. On startup, it creates the SQLite database
at `data/mcp_database.db` if needed. The database file is local and ignored by
Git.

## Tests

Run all tests:

```powershell
python -m pytest -v
```

Run the service and exception unit tests:

```powershell
python -m pytest tests/unit -v
```

Run the SQLite repository and service integration tests:

```powershell
python -m pytest tests/integration -v
```

Integration tests use temporary databases under pytest's `tmp_path`; they do
not use the application database.
