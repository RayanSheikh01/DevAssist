# DevAssist

DevAssist is a local [Model Context Protocol](https://modelcontextprotocol.io/)
server that exposes a small, curated set of tools — file reading, sandboxed
shell execution, and web search — to any MCP-compatible client (Claude
Desktop, Claude Code CLI, etc.). Once registered, the client can plan, write,
and run code across a project directory through natural language while
DevAssist enforces the security boundary.

## Features

- **`read_file`** — Read a UTF-8 text file inside the configured project
  root. Refuses paths outside the root and oversize reads.
- **`list_directory`** — List the immediate children of a directory.
- **`execute_shell`** — Run a single command in the project root with a
  timeout, an allowlist on the first token, and capped output.
- **`web_search`** — Query Tavily (or fall back to DuckDuckGo HTML) and
  return a small ranked result list.
- **`ping`** — Round-trip smoke tool used during the MCP handshake check.

## Requirements

- Python 3.11+
- Tested on Windows 11 with PowerShell. The code is cross-platform but the
  setup snippets below are PowerShell.

## Setup

Run from the project root:

```powershell
# 1. Create and activate a venv
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install in editable mode with dev extras
python -m pip install --upgrade pip
pip install -e ".[dev]"

# 3. Copy the env file and fill it in (optional — the DDG fallback works
#    without a Tavily key)
Copy-Item .env.example .env
# then edit .env: TAVILY_API_KEY=tvly-...

# 4. Run the tests
pytest -q

# 5. Run the server in stdio mode (manual debugging only — Claude Desktop
#    will spawn it itself once registered)
python -m devassist

# 6. Or run the FastAPI / Streamable HTTP transport
python -m devassist --http
# then: curl http://localhost:8765/status
```

## Register with Claude Desktop

The config file on Windows is at:

```text
%APPDATA%\Claude\claude_desktop_config.json
```

Open it (or use Settings → Developer → Edit Config) and add the `devassist`
entry. Note the absolute paths and the doubled backslashes:

```json
{
  "mcpServers": {
    "devassist": {
      "command": "C:\\Users\\LenSD\\Documents\\Rayan\\Career\\Programs\\DevAssist\\.venv\\Scripts\\python.exe",
      "args": ["-m", "devassist"],
      "env": {
        "PROJECT_ROOT": "C:\\Users\\LenSD\\Documents\\Rayan\\Career\\Programs\\DevAssist",
        "TAVILY_API_KEY": "tvly-replace-me"
      }
    }
  }
}
```

Quit Claude Desktop fully (tray icon → Quit) and relaunch. The hammer/slider
icon should list `read_file`, `list_directory`, `execute_shell`, `web_search`,
and `ping`.

## Register with Claude Code

Claude Code uses a `.mcp.json` file in the project root with the same
`mcpServers` shape as above. It is picked up automatically when Claude Code
is launched inside the project directory.

## Configuration

| Env var               | Default                                | Purpose                                                                 |
|-----------------------|----------------------------------------|-------------------------------------------------------------------------|
| `PROJECT_ROOT`        | cwd of `python -m devassist`           | Root directory for all filesystem and shell operations.                 |
| `TAVILY_API_KEY`      | _(unset)_                              | Enables the Tavily web-search provider. If unset, falls back to DDG.    |
| `MCP_SHELL_MODE`      | `allowlist`                            | `allowlist` (default) or `denylist`. See _Security caveats_.            |
| `DEVASSIST_LOG_DIR`   | `%LOCALAPPDATA%\DevAssist\logs` (Win)  | Override the log directory. Logs never go to stdout.                    |

`PROJECT_ROOT` and the others can be set in `.env` (loaded via
`python-dotenv`) or in the `env` block of the MCP client config above.

## Security caveats

`execute_shell` is the only genuinely dangerous tool. The boundary is
process-level, not kernel-level — be honest with yourself about the limits:

- The allowlist matches the **first token only**, so something like
  `python -c "import os; os.system('rm -rf /')"` is allowed by default.
  This is security-by-friction, not isolation.
- DevAssist does not run as a different user, does not use AppContainer
  or Job Objects, and does not validate `python -c` payloads.
- The shell tool can read any file the invoking user can read inside
  `PROJECT_ROOT`. Symlinks resolve to their real path; if the real path
  escapes the root, the call is refused.
- Pipes and redirects (`|`, `>`, `<`, `;`, `&&`, `||`) are passed as
  literal arguments because `shell=False`. The agent must call
  `execute_shell` twice to chain.
- For real isolation, run DevAssist itself inside a VM or container.

## Project layout

```text
DevAssist/
  pyproject.toml
  README.md
  PLAN.md
  .env.example
  src/
    devassist/
      __main__.py            # `python -m devassist` entrypoint
      server.py              # FastMCP instance + tool registration
      app.py                 # FastAPI app for the HTTP transport
      config.py
      logging_setup.py
      security/
        paths.py             # resolve_within_root()
        commands.py          # allowlist / denylist
      tools/
        files.py             # read_file, list_directory
        shell.py             # execute_shell
        search.py            # web_search
    tests/
      test_paths.py
      test_files.py
      test_shell.py
      test_search.py
      test_app.py
      test_handshake.py      # spawns the server, completes MCP initialize
      test_logging_setup.py
```

## License

Course project — no license declared.
