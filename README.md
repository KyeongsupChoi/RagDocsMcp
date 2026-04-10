# housing-supply-rules MCP server

Minimal MCP server that exposes `housing_supply_rules.md` as a resource plus
two lookup tools (`search_rules`, `get_section`) over Streamable HTTP.

## Local run

```bash
pip install -r requirements.txt
python server.py
# -> http://localhost:8000/mcp
```

## Deploy on Render

This folder contains a `render.yaml`. Either:

- **Blueprint**: in Render, *New → Blueprint* and point at the repo — it will
  pick up `render.yaml` and provision the service.
- **Manual**: *New → Web Service*, set **Root Directory** to `rag_docs_mcp`,
  build `pip install -r requirements.txt`, start `python server.py`.

Render injects `$PORT`; `server.py` binds to it. The free plan sleeps after
~15 min idle — use `starter` if you need always-on.

## Connect a client

Claude Desktop / Claude Code config:

```json
{
  "mcpServers": {
    "housing-supply-rules": {
      "url": "https://<service>.onrender.com/mcp"
    }
  }
}
```

## Tools

- `search_rules(query, max_chars=4000)` — case-insensitive paragraph search.
- `get_section(heading)` — return a markdown section by heading substring.

## Resource

- `doc://housing-supply-rules` — the full document.
