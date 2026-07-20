from __future__ import annotations

from mcp.server.fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from .config import Settings
from .openproject import OpenProjectClient
from .queue import WorkQueue
from .preparation import TaskPreparer
from .workday import WorkdayService
from .github import GitHubClient, RepositoryPolicy


mcp = FastMCP(
    "Arrels Pixel Office",
    instructions="Consulta OpenProject solo cuando Maria inicia una jornada y prepara trabajo revisable.",
    host="127.0.0.1",
    port=8765,
    stateless_http=True,
    json_response=True,
)


async def _start_workday() -> dict:
    settings = Settings.from_env()
    queue = WorkQueue(settings.database_path)
    try:
        async with OpenProjectClient(settings.openproject_url, settings.openproject_api_token) as client:
            return await WorkdayService(settings, client, queue).start()
    finally:
        queue.close()


@mcp.tool()
async def iniciar_jornada() -> dict:
    """Consulta una vez el sprint configurado y asigna como máximo una tarea a cada trabajador libre."""
    return await _start_workday()


@mcp.tool()
async def preparar_tarea(work_package_id: int) -> dict:
    """Lee contexto, comentarios y adjuntos y devuelve preguntas mínimas y un prompt determinista."""
    settings = Settings.from_env()
    async with OpenProjectClient(settings.openproject_url, settings.openproject_api_token) as client:
        return (await TaskPreparer(client).prepare(work_package_id)).to_dict()


@mcp.tool()
async def publicar_resultado(work_package_id: int, resumen: str, url: str | None = None) -> dict:
    """Publica en OpenProject un resultado trazable preparado por la oficina."""
    settings = Settings.from_env()
    text = f"## Resultado de Arrels Pixel Office\n\n{resumen.strip()}"
    if url:
        text += f"\n\nEnlace revisable: {url}"
    async with OpenProjectClient(settings.openproject_url, settings.openproject_api_token) as client:
        activity = await client.comment(work_package_id, text)
    return {"work_package_id": work_package_id, "activity_id": activity.get("id"), "published": True}


@mcp.tool()
async def completar_tarea(work_package_id: int) -> dict:
    """Marca una tarea terminada y reconsulta una sola vez cuando termina el lote activo."""
    settings = Settings.from_env()
    queue = WorkQueue(settings.database_path)
    try:
        queue.complete(work_package_id)
        if queue.active_count() > 0:
            return {"completed": work_package_id, "requeried": False, "active": [a.to_dict() for a in queue.active()]}
    finally:
        queue.close()
    result = await _start_workday()
    return {"completed": work_package_id, "requeried": True, **result}


@mcp.tool()
async def crear_pull_request(
    work_package_id: int, repository: str, title: str, resumen: str,
    commit_message: str, base_branch: str | None = None,
) -> dict:
    """Crea una rama, commit y PR revisable en un repositorio permitido; nunca hace merge."""
    settings = Settings.from_env()
    policy = RepositoryPolicy(settings.github_repositories, settings.workspace_root)
    client = GitHubClient(settings.github_token, policy)
    try:
        result = client.publish(
            repository=repository, work_package_id=work_package_id, title=title,
            body=resumen, commit_message=commit_message, base_branch=base_branch,
        )
    finally:
        client.close()
    queue = WorkQueue(settings.database_path)
    try:
        queue.save_pull_request(work_package_id, result["repository"], result["branch"], result["pr_url"], 0)
    finally:
        queue.close()
    async with OpenProjectClient(settings.openproject_url, settings.openproject_api_token) as openproject:
        await openproject.comment(
            work_package_id,
            f"## Pull request preparada\n\n[{result['repository']} · {result['branch']}]({result['pr_url']})\n\nPendiente de revisión; no se ha realizado merge.",
        )
    return result


@mcp.tool()
async def procesar_correcciones(work_package_id: int) -> dict:
    """Prepara comentarios nuevos para iterar sobre la misma rama y pull request existentes."""
    settings = Settings.from_env()
    queue = WorkQueue(settings.database_path)
    try:
        link = queue.pull_request(work_package_id)
    finally:
        queue.close()
    if link is None:
        raise RuntimeError("La tarea todavía no tiene una pull request vinculada")
    async with OpenProjectClient(settings.openproject_url, settings.openproject_api_token) as client:
        prepared = await TaskPreparer(client).prepare(work_package_id)
    return {"repository": link["repository"], "branch": link["branch"], "pr_url": link["pr_url"], "prepared": prepared.to_dict()}


@mcp.custom_route("/api/workday", methods=["POST"])
async def workday_route(_: Request) -> JSONResponse:
    try:
        return JSONResponse(await _start_workday())
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=502)


@mcp.custom_route("/api/config", methods=["GET"])
async def config_route(_: Request) -> JSONResponse:
    try:
        return JSONResponse(Settings.from_env().public_dict())
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=500)


@mcp.custom_route("/api/tasks/{work_package_id:int}/prepare", methods=["POST"])
async def prepare_route(request: Request) -> JSONResponse:
    try:
        settings = Settings.from_env()
        work_package_id = int(request.path_params["work_package_id"])
        async with OpenProjectClient(settings.openproject_url, settings.openproject_api_token) as client:
            prepared = await TaskPreparer(client).prepare(work_package_id)
        return JSONResponse(prepared.to_dict())
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=502)


@mcp.custom_route("/api/attachments/{attachment_id:int}/content", methods=["GET"])
async def attachment_route(request: Request) -> Response:
    try:
        settings = Settings.from_env()
        attachment_id = int(request.path_params["attachment_id"])
        async with OpenProjectClient(settings.openproject_url, settings.openproject_api_token) as client:
            content, content_type = await client.attachment_content(attachment_id)
        return Response(content, media_type=content_type, headers={"Cache-Control": "private, max-age=300"})
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=502)


def main() -> None:
    mcp.run(transport="stdio")


def main_http() -> None:
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
