#!/usr/bin/env python3
"""
Servidor MCP remoto con herramienta de búsqueda DuckDuckGo.
Transporte: streamable-http (MCP estándar para servidores remotos)

Iniciar: python mcp_server.py
Endpoint: http://localhost:8000/mcp
"""

from mcp.server.fastmcp import FastMCP
from ddgs import DDGS

mcp = FastMCP("duckduckgo-search", host="0.0.0.0", port=8000)


@mcp.tool()
def search(query: str, max_results: int = 5) -> str:
    """Busca información en internet usando DuckDuckGo. Útil para obtener información actualizada."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))

        if not results:
            return "No se encontraron resultados."

        formatted = []
        for i, r in enumerate(results, 1):
            formatted.append(
                f"{i}. **{r.get('title', 'Sin título')}**\n"
                f"   URL: {r.get('href', 'N/A')}\n"
                f"   {r.get('body', 'Sin descripción')}\n"
            )

        return f"Resultados para '{query}':\n\n" + "\n".join(formatted)

    except Exception as e:
        return f"Error en la búsqueda: {str(e)}"


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
