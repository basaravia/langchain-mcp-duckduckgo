# LangChain + MCP + DuckDuckGo

Agente conversacional que combina **LangChain**, un **servidor MCP remoto** y **DuckDuckGo** para responder preguntas con información actualizada de internet. El modelo de lenguaje corre localmente con **Docker Model Runner**.

## Arquitectura

```
┌─────────────────────────────────────────────────────────┐
│                        agent.py                         │
│                                                         │
│  ┌──────────────────┐      ┌───────────────────────┐   │
│  │   LangChain LLM  │      │    MCP Client         │   │
│  │  (ChatOpenAI)    │      │  (streamable-http)    │   │
│  └────────┬─────────┘      └──────────┬────────────┘   │
└───────────┼────────────────────────────┼────────────────┘
            │                            │
            ▼                            ▼
┌───────────────────┐        ┌───────────────────────┐
│  Docker Model     │        │   mcp_server.py        │
│  Runner           │        │   FastMCP              │
│  ai/gemma3n       │        │   POST /mcp            │
│  :12434/v1        │        │   :8000                │
└───────────────────┘        └──────────┬────────────┘
                                         │
                                         ▼
                              ┌───────────────────────┐
                              │   DuckDuckGo (ddgs)   │
                              │   Búsqueda web        │
                              └───────────────────────┘
```

### Flujo de una consulta

1. El usuario escribe una pregunta en `agent.py`
2. El LLM (local via Docker Model Runner) decide si necesita buscar en internet
3. Si necesita buscar, el agente llama al servidor MCP via HTTP (`POST /mcp`)
4. El servidor MCP ejecuta la búsqueda con DuckDuckGo y devuelve los resultados
5. El LLM genera la respuesta final con base en los resultados

## Componentes

| Archivo | Rol |
|---------|-----|
| `mcp_server.py` | Servidor MCP remoto (FastMCP + streamable-http), expone la tool `search` |
| `agent.py` | Agente LangChain que consume el MCP y el LLM local |

## Requisitos

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) con **Docker Model Runner** habilitado
- Python 3.11+ con conda (entorno `langchain-mcp`)
- Modelo descargado en Docker Model Runner (ej: `ai/gemma3n:latest`)

## Instalación

```bash
# Clonar el repositorio
git clone https://github.com/tu-usuario/langchain-mcp-duckduckgo.git
cd langchain-mcp-duckduckgo

# Crear el entorno conda
conda create -n langchain-mcp python=3.13
conda activate langchain-mcp

# Instalar dependencias
pip install -r requirements.txt

# Copiar y ajustar variables de entorno
cp .env.example .env
```

Edita `.env` con la URL y modelo de tu Docker Model Runner.

## Ejecución

**Terminal 1 — Servidor MCP:**
```bash
conda activate langchain-mcp
python mcp_server.py
# Servidor en http://localhost:8000/mcp
```

**Terminal 2 — Agente:**
```bash
conda activate langchain-mcp
python agent.py
```

```
==================================================
🤖 Agente LangChain + MCP DuckDuckGo (remoto)
📡 Modelo: ai/gemma3n:latest
🔗 LLM URL: http://localhost:12434/v1
🌐 MCP URL: http://localhost:8000/mcp
==================================================
Tú: busca quién fue el último capturado en el toque de queda en Quito

🔍 Buscando: toque de queda Quito último capturado
📄 Resultados obtenidos

Asistente: Según los resultados más recientes...
```

## Usar el MCP desde otro agente

Ver [MCP_INSTALL.md](MCP_INSTALL.md) para instrucciones de integración con Claude Desktop, Claude Code y otros clientes MCP.

## Stack

- [LangChain](https://python.langchain.com/) — orquestación del agente
- [MCP (Model Context Protocol)](https://modelcontextprotocol.io/) — protocolo de herramientas
- [FastMCP](https://github.com/modelcontextprotocol/python-sdk) — servidor MCP con transporte HTTP
- [ddgs](https://pypi.org/project/ddgs/) — cliente DuckDuckGo
- [Docker Model Runner](https://docs.docker.com/ai/model-runner/) — LLM local via API OpenAI-compatible
