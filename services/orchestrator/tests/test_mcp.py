import sys

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


@pytest.mark.asyncio
async def test_stdio_server_exposes_expected_tools():
    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-m", "arrels_orchestrator.server"],
    )
    async with stdio_client(parameters) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            names = {tool.name for tool in (await session.list_tools()).tools}

    assert {
        "iniciar_jornada",
        "preparar_tarea",
        "publicar_resultado",
        "completar_tarea",
        "crear_pull_request",
        "procesar_correcciones",
    }.issubset(names)
