# MCP setup

Server: `https://mailmanapi.com/mcp` (Streamable HTTP, no sign-in).

| App | How |
| --- | --- |
| Claude Code | `claude mcp add --transport http mailmanapi https://mailmanapi.com/mcp` |
| Claude (web, desktop) | Customize → Connectors → Add custom connector, paste the URL, no sign-in |
| ChatGPT | In a workspace that allows custom MCP: Plugins → + → Add custom MCP server, Authentication None |
| Cursor | Copy [`cursor.json`](cursor.json) to `.cursor/mcp.json` |
| VS Code | Copy [`vscode.json`](vscode.json) to `.vscode/mcp.json` |
| Codex | Add [`codex.toml`](codex.toml) to `~/.codex/config.toml` |

Then ask in plain words, for example: "Send a Certified letter to my landlord at ... asking for my deposit back." The
agent drafts it and gives you a link to check the preview and price before anything is paid or mailed.

Step-by-step with screenshots: https://mailmanapi.com/assistants
