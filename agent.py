#!/usr/bin/env python3
"""
Agente LangChain que se conecta al servidor MCP remoto de DuckDuckGo.
Usa Docker Model Runner como modelo fundacional.

Uso:
1. Inicia el servidor MCP: python mcp_server.py
2. En otra terminal: python agent.py
"""

import os
import asyncio

from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

load_dotenv()

MODEL_BASE_URL = os.getenv("MODEL_BASE_URL", "http://localhost:12434/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "ai/gemma3n:latest")
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000/mcp")


class MCPAgent:
    """Agente que usa un servidor MCP remoto para buscar en DuckDuckGo."""

    def __init__(self):
        self.session: ClientSession | None = None
        self.llm = ChatOpenAI(
            base_url=MODEL_BASE_URL,
            api_key="not-needed",
            model=MODEL_NAME,
            temperature=0.7,
        )

    async def search(self, query: str, max_results: int = 5) -> str:
        """Ejecuta una búsqueda usando el servidor MCP remoto."""
        async with streamablehttp_client(MCP_SERVER_URL) as (read, write, _):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.call_tool(
                    "search",
                    arguments={"query": query, "max_results": max_results}
                )
                return result.content[0].text if result.content else "Sin resultados"

    async def chat(self, user_input: str) -> str:
        """Procesa el input del usuario y decide si buscar."""
        system_prompt = """Eres un asistente útil con acceso a búsqueda en internet.

Cuando el usuario haga preguntas que requieran información actualizada o específica,
indica que necesitas buscar usando el formato: [BUSCAR: tu consulta de búsqueda]

Después de recibir los resultados, proporciona una respuesta clara y concisa.
Si la pregunta es general o conversacional, responde directamente sin buscar."""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_input)
        ]

        response = self.llm.invoke(messages)
        response_text = response.content

        if "[BUSCAR:" in response_text:
            start = response_text.find("[BUSCAR:") + 8
            end = response_text.find("]", start)
            if end > start:
                search_query = response_text[start:end].strip()
                print(f"\n🔍 Buscando: {search_query}")

                search_results = await self.search(search_query)
                print("📄 Resultados obtenidos\n")

                messages.append(response)
                messages.append(HumanMessage(
                    content=f"Resultados de búsqueda:\n{search_results}\n\nAhora responde la pregunta original basándote en estos resultados."
                ))

                final_response = self.llm.invoke(messages)
                return final_response.content

        return response_text


async def main():
    """Loop principal del agente."""
    agent = MCPAgent()

    print("=" * 50)
    print("🤖 Agente LangChain + MCP DuckDuckGo (remoto)")
    print(f"📡 Modelo: {MODEL_NAME}")
    print(f"🔗 LLM URL: {MODEL_BASE_URL}")
    print(f"🌐 MCP URL: {MCP_SERVER_URL}")
    print("=" * 50)
    print("Escribe 'salir' para terminar\n")

    while True:
        try:
            user_input = input("Tú: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ["salir", "exit", "quit"]:
                print("👋 ¡Hasta luego!")
                break

            response = await agent.chat(user_input)
            print(f"\nAsistente: {response}\n")

        except KeyboardInterrupt:
            print("\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


if __name__ == "__main__":
    asyncio.run(main())
