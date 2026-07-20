from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from typing import Any

from .openproject import OpenProjectClient


@dataclass(frozen=True, slots=True)
class Attachment:
    id: int
    name: str
    href: str
    content_type: str
    digest: str


@dataclass(frozen=True, slots=True)
class PreparedTask:
    work_package_id: int
    subject: str
    description: str
    comments: tuple[str, ...]
    attachments: tuple[Attachment, ...]
    metadata: dict[str, Any]
    questions: tuple[str, ...]
    prompt: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _raw(value: Any) -> str:
    return str(value.get("raw", "")) if isinstance(value, dict) else ""


def _deduplicate_attachments(items: list[dict[str, Any]]) -> tuple[Attachment, ...]:
    unique: dict[str, Attachment] = {}
    for item in items:
        links = item.get("_links", {})
        href = str(links.get("downloadLocation", links.get("self", {})).get("href", ""))
        name = str(item.get("fileName", item.get("name", "attachment")))
        digest = str(item.get("digest", "")) or hashlib.sha256(f"{name}\0{href}".encode()).hexdigest()
        unique.setdefault(
            digest,
            Attachment(int(item.get("id", 0)), name, href, str(item.get("contentType", "")), digest),
        )
    return tuple(unique.values())


def questions_for(type_name: str, description: str, attachments: tuple[Attachment, ...]) -> tuple[str, ...]:
    questions: list[str] = []
    normalized = description.lower()
    if "objetivo" not in normalized:
        questions.append("¿Cuál es el objetivo observable de esta tarea?")
    if "criterios de aceptacion" not in normalized and "criterios de aceptación" not in normalized:
        questions.append("¿Qué criterios de aceptación deben cumplirse?")
    if type_name in {"Feature", "Task"} and "repository:" not in normalized:
        questions.append("¿Qué repositorio y rama base deben utilizarse?")
    if "referencia visual" in normalized and not attachments:
        questions.append("La tarea menciona una referencia visual: ¿puedes adjuntarla?")
    return tuple(questions)


def deterministic_prompt(
    *, subject: str, type_name: str, description: str, comments: tuple[str, ...],
    attachments: tuple[Attachment, ...], metadata: dict[str, Any], questions: tuple[str, ...]
) -> str:
    sections = [
        "# Trabajo preparado por Arrels Pixel Office",
        f"## Tarea\n{subject}",
        f"## Tipo\n{type_name}",
        f"## Metadatos\n```json\n{json.dumps(metadata, ensure_ascii=False, sort_keys=True, indent=2)}\n```",
        f"## Descripción\n{description or '(sin descripción)'}",
        "## Comentarios\n" + ("\n\n".join(comments) if comments else "(sin comentarios)"),
        "## Adjuntos\n" + ("\n".join(f"- {a.name}: {a.href}" for a in attachments) if attachments else "(sin adjuntos)"),
    ]
    if questions:
        sections.append("## Información pendiente\n" + "\n".join(f"- {q}" for q in questions))
    sections.append(
        "## Instrucciones\nImplementa únicamente el alcance descrito. Conserva los cambios existentes, "
        "ejecuta las pruebas pertinentes y prepara cambios revisables sin hacer merge automático."
    )
    return "\n\n".join(sections).strip() + "\n"


class TaskPreparer:
    def __init__(self, client: OpenProjectClient):
        self.client = client

    async def prepare(self, work_package_id: int) -> PreparedTask:
        context = await self.client.work_package_context(work_package_id)
        package = context["work_package"]
        links = package.get("_links", {})
        description = _raw(package.get("description"))
        comments = tuple(
            text for item in context["activities"] if (text := _raw(item.get("comment")))
        )
        attachments = _deduplicate_attachments(context["attachments"])
        type_name = str(links.get("type", {}).get("title", "Task"))
        metadata = {
            "id": int(package["id"]),
            "type": type_name,
            "status": links.get("status", {}).get("title"),
            "sprint": links.get("sprint", {}).get("title"),
            "assignee": links.get("assignee", {}).get("title"),
            "lockVersion": int(package.get("lockVersion", 0)),
        }
        questions = questions_for(type_name, description, attachments)
        prompt = deterministic_prompt(
            subject=str(package["subject"]), type_name=type_name, description=description,
            comments=comments, attachments=attachments, metadata=metadata, questions=questions,
        )
        return PreparedTask(
            int(package["id"]), str(package["subject"]), description, comments,
            attachments, metadata, questions, prompt,
        )
