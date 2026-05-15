# DuckDuckGo MCP Server — Instalación y uso

## Iniciar el servidor

```bash
conda activate langchain-mcp
python mcp_server.py
```

Endpoint disponible en: `http://localhost:8000/mcp`

---

## Instalar en Claude Desktop

Archivo: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "duckduckgo-search": {
      "url": "http://localhost:8000/mcp"
    }
  }
}
```

---

## Instalar en Claude Code

**Por proyecto** (`.claude/settings.json`) o **global** (`~/.claude/settings.json`):

```json
{
  "mcpServers": {
    "duckduckgo-search": {
      "type": "http",
      "url": "http://localhost:8000/mcp"
    }
  }
}
```

---

## Usar desde otro agente Python (MCP SDK)

```python
from mcp.client.streamable_http import streamablehttp_client
from mcp import ClientSession

async with streamablehttp_client("http://localhost:8000/mcp") as (read, write, _):
    async with ClientSession(read, write) as session:
        await session.initialize()
        result = await session.call_tool("search", {"query": "tu consulta aquí"})
        print(result.content[0].text)
```

---

## Tool disponible

| Tool | Descripción | Parámetros |
|------|-------------|------------|
| `search` | Busca en internet con DuckDuckGo | `query` (str, requerido), `max_results` (int, default 5) |
