# arrels-pixel-office
A reusable pixel-art office that turns OpenProject tasks into interactive AI-assisted development workflows.

The visual office and its MCP orchestrator share this repository while remaining separate applications. See [docs/BACKLOG.md](docs/BACKLOG.md).

## Local OpenProject connection

The local `.env` contains the dedicated `arrels-pixel-office` API token and is ignored by Git. `.env.example` documents only the required variable names:

```dotenv
OPENPROJECT_URL=http://localhost:8080
OPENPROJECT_API_TOKEN=
```

Never commit, log or paste the real token into chat. API clients should send it as a Bearer token:

```text
Authorization: Bearer <OPENPROJECT_API_TOKEN>
```

The connection has been verified against `/api/v3/users/me`. The reusable client implementation remains scoped to `MCP-02`.
