# AI Business Automation – LLM Agent (FastAPI + LangGraph + Gemini)

Free-text business request -> LLM extraction -> validation -> (human approval) -> agent executes action.

## High-level architecture

![High-level architecture for AI Business Automation](docs/architecture.svg)

The React Request Desk sends requests to FastAPI, which runs the LangGraph workflow. The workflow extracts structured fields, applies deterministic validation and approval rules, then runs the matching business action. Requests that need approval pause until a decision is submitted from the UI. Gemini is optional: without an API key the app uses its local mock extractor and summary. Request IDs and graph checkpoints currently use in-memory development adapters. Invalid requests return validation errors; rejected approvals end without running an action.

## Repository layout

```text
.github/workflows/       Build workflow
src/ai_business_automation/
  api/v1/endpoints/   HTTP endpoints and versioned router
  core/               Environment-backed application configuration
  repositories/       Request persistence adapter
  schemas/            API inputs and structured business request
  services/           Request orchestration and Gemini integration
  tools/              Business action adapters
  workflows/          LangGraph definition and state
  main.py             FastAPI application and static UI mounting
frontend/src/
  app/                React application shell
  features/request-desk/
    api/               Request Desk API functions
    components/        Request card and workflow components
    pages/             Request Desk page and UI state
  shared/api/          Shared HTTP client
  styles/              Global styles
docs/                  Architecture and project documentation
sample_docs/           Example business requests
scripts/               Local run and build helpers
tests/                 Automated test suite location
Dockerfile             Multi-stage production image
docker-compose.yml     Local container deployment
pyproject.toml         Python package and dependency metadata
Makefile               Common development and deployment commands
```

The canonical endpoints use `/api/v1`; the original unversioned paths remain as compatibility aliases.

## Key ideas
- **Extraction**: Gemini returns a Pydantic `BusinessRequest` (structured output), never free text.
- **Validation**: deterministic Python rules (don't trust the LLM for policy). Edit `validate_node` in `workflows/request_graph.py`.
- **Human-in-the-loop**: `interrupt()` pauses the graph; `POST /api/v1/requests/{id}/decision` resumes it. State survives via checkpointer.
- **Business actions**: `tools/business_actions.py` maps request types to handlers. Replace demo handlers with ERP/CRM/email integrations.

## Run

Install and start the backend from the repository root:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .
uvicorn ai_business_automation.main:app --reload --app-dir src
```

Copy `.env.example` to `.env` and set `GEMINI_API_KEY` to enable Gemini. Leaving it empty starts the local mock mode.

Start the React development server in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal (normally http://127.0.0.1:5173). Vite proxies API calls to FastAPI on port 8000. For a containerized deployment, copy `.env.example` to `.env` and run `docker compose up --build`; the app and built UI are served on port 8000. The API docs are at http://localhost:8000/docs.

## Next steps (production)
1. PostgreSQL-backed request repository and LangGraph checkpointer (replace the in-memory adapters).
2. Auth (JWT/SSO) + roles: only managers can approve.
3. Async execution (Celery/RQ) and webhooks/Slack/email for approval notifications.
4. LLM tool-calling agent inside `execute` for multi-step processes.
5. Observability (LangSmith), retries, audit log, rate limits.
