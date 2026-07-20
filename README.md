# arrels-pixel-office
A reusable pixel-art office that turns OpenProject tasks into interactive AI-assisted development workflows.

The visual office and its MCP orchestrator share this repository while remaining separate applications. See [docs/BACKLOG.md](docs/BACKLOG.md).

## Visual office

The React, TypeScript, Vite and Phaser application lives in `apps/office`. It renders the configured workers and their task states, starts a workday only on explicit request, and provides panels for questions, deduplicated attachments and deterministic prompts.

Requirements:

- Node.js 20.19+, 22.12+ or 24+
- pnpm 11

Install and start the local development server from the repository root:

```powershell
pnpm install
pnpm dev
```

The office is then available at `http://127.0.0.1:5173`. Production and type checks use:

```powershell
pnpm typecheck
pnpm build
pnpm preview
```

Run the interface tests with `pnpm test`. They cover the primary workflow and an automated accessibility scan.

## Orchestrator service

The Python service lives in `services/orchestrator`. Create its isolated environment and run the tests with:

```powershell
cd services/orchestrator
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m pytest
```

Available entry points are `arrels-mcp` for MCP over standard input/output, `arrels-http` for the local office bridge at `http://127.0.0.1:8765`, and `arrels-workday` for a one-shot diagnostic. If an editable install predates a newly added entry point, rerun the installation command. The office Vite server proxies `/orchestrator` to this local bridge, so the browser never receives the OpenProject or GitHub tokens.

Start the complete local system in two terminals:

```powershell
cd services/orchestrator
.\.venv\Scripts\arrels-http.exe
```

```powershell
pnpm dev
```

The MCP server exposes `iniciar_jornada`, `preparar_tarea`, `publicar_resultado`, `completar_tarea`, `crear_pull_request` and `procesar_correcciones`. It does not poll OpenProject, install webhooks, call Anthropic, or merge pull requests.

## Local OpenProject connection

The local `.env` contains the dedicated `arrels-pixel-office` API token and is ignored by Git. Copy `.env.example` and adapt the project, sprint, status, supported types, workers and database path when reusing the office:

```dotenv
OPENPROJECT_URL=http://localhost:8080
OPENPROJECT_API_TOKEN=
```

Never commit, log or paste the real token into chat. API clients should send it as a Bearer token:

```text
Authorization: Bearer <OPENPROJECT_API_TOKEN>
```

The connection and a real one-shot workday query have been verified against the local OpenProject instance.

## GitHub pull requests

`ARRELS_GITHUB_REPOSITORIES` is a comma-separated allowlist in `owner/repository:base-branch` format. `ARRELS_WORKSPACE_ROOT` must contain the permitted local checkouts. A `GITHUB_TOKEN` with access to the target repository is required only when `crear_pull_request` is invoked.

For every work package the orchestrator uses a deterministic `arrels/wp-<id>-<slug>` branch, commits and pushes the prepared changes, opens a reviewable pull request, and publishes its URL in OpenProject. It never performs a merge. Corrections reuse the saved branch and pull request.

## Verification

```powershell
pnpm test
pnpm typecheck
pnpm build
cd services/orchestrator
.\.venv\Scripts\python.exe -m pytest
```

The Python suite uses simulated OpenProject and GitHub APIs and also initializes the server through an official MCP client over standard input/output, so credentials are not needed for regression testing.
