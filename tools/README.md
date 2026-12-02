# Tools — Verify, Templates, MCP

| Pfad | Zweck |
|------|-------|
| `scripts/verify.sh` | Alle Verify-Gates (`make verify`) — Agent-Regel: nie behaupten, immer ausführen |
| `scripts/validate_components.py` | Bauteile-Lib Schema-Validierung |
| `templates/` | ADR-Template, Recherche-Notiz-Template |
| `../.pi/mcp.json` | KiCad MCP Server (250 Tools: pcbnew, ERC/DRC, JLCPCB) |

## MCP-Server in anderen Harnesses registrieren

```json
{ "mcpServers": { "kicad": {
    "command": "node",
    "args": ["/pfad/zu/kicad-mcp-server/dist/index.js"],
    "cwd": "/pfad/zu/kicad-mcp-server" } } }
```

Source: github.com/mixelpixx/KiCAD-MCP-Server (v2.9.0, lokal gebaut).
