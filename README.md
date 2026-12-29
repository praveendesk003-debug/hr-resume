# HR Resume

**A privacy-first resume workspace that turns career evidence into role-specific, reviewable applications.**

HR Resume is an original resume-builder project for people teams and HR professionals. It keeps career facts structured, connects achievement claims to evidence, and compiles a tailored resume brief against a target role. Every recommendation is explainable; the app never invents experience or silently rewrites a user's history.

![HR Resume workspace placeholder](docs/assets/workspace-placeholder.svg)

## What makes this an upgraded resume builder

Most builders focus on page styling. HR Resume treats the resume as a versioned evidence model: achievements, skills, and source material are stored separately from presentation. A role brief creates a requirement matrix that shows which claims support each requirement, how strong the match is, and where evidence is missing. The user stays in control of every claim.

## Who it helps and what problem it solves

Job seekers and HR practitioners often maintain several resume versions while trying to map real work to changing role requirements. Document editors make this repetitive and difficult to audit. Keyword tools can encourage stuffing or unsupported claims. HR Resume provides a traceable workflow: maintain a source profile once, compare it to a role, review gaps, and export only after a human approves the content.

## Features

### MVP scaffold

- Structured profile with roles, skills, achievements, and evidence references
- Role requirement matrix with deterministic match scores and evidence explanations
- Coverage and confidence summary plus explicit gaps
- Basic ATS hygiene checks for contact details and long bullets
- Local SQLite persistence; demo profile and role scenario
- API-first boundaries with an editable browser demo

### Stretch features

- Resume and cover-letter template system with deterministic PDF/DOCX export
- Version history and side-by-side diffs for each target role
- Import from DOCX/PDF/JSON Resume with a human-confirmation review queue
- Skills taxonomy, multilingual content, and accessibility-first template gallery
- Optional local model for rewrite suggestions, always requiring claim-level approval
- Encrypted sync, team review, and self-hosted deployment profiles

### Non-goals

- Fabricating credentials, metrics, or employment history
- Ranking people or making hiring decisions
- Guaranteeing ATS passage or employment outcomes
- Uploading resumes to third-party AI services by default

## Core mechanism

For each job requirement, the compiler ranks source achievements using transparent signals: normalized skill overlap, lexical coverage, and evidence strength. It returns the selected claim, matching terms, evidence references, and score. Missing matches remain gaps. The score is a review aid, not a probability of hiring or a semantic truth claim. A later version can add human feedback and calibrated matching without hiding the underlying signals.

## Architecture

```mermaid
flowchart LR
  UI[Browser workspace] --> API[FastAPI application]
  API --> VAL[Pydantic validation]
  VAL --> COMP[Role matching compiler]
  VAL --> STORE[Profile repository]
  STORE --> DB[(SQLite local database)]
  COMP --> MATRIX[Requirement evidence matrix]
  MATRIX --> UI
  UI --> HUMAN[Human edits and approval]
  HUMAN --> EXPORT[PDF / DOCX export, planned]
```

The MVP is a single-process service with a local SQLite volume. `Compiler` has no database or web dependency, so it can be tested and later moved into a worker or browser-only package. Persistence is behind a repository module to support PostgreSQL or encrypted sync later.

## Stack and tradeoffs

- **Python 3.12 + FastAPI + Pydantic:** typed API, approachable domain logic, and a low-friction local demo. Tradeoff: a TypeScript client and service may be preferable once the editor grows.
- **SQLite:** zero-service local persistence and an easy portable demo. Tradeoff: single-writer scaling; production multi-user sync will need a server database.
- **Plain HTML/CSS/JS:** keeps the scaffold small and inspectable. Replace it with a component system when the editor workflow is validated.
- **Deterministic matching:** every score can be inspected and reproduced. It will miss semantic matches; optional embeddings are a future, evaluated extension.

## Quick start

Requirements: Docker Desktop with Compose.

```sh
cp .env.example .env
docker compose up --build
```

Open http://localhost:8000. API docs are at http://localhost:8000/docs. Click **Load demo**, add or edit requirements, then run **Check role fit**.

Local development:

```sh
cd services/api
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -e '.[dev]'
HR_RESUME_DB=./hr-resume.sqlite3 uvicorn hrresume.main:app --reload
```

## API

- `GET /healthz` — liveness
- `GET /readyz` — storage readiness
- `GET /api/v1/demo` — sample profile and role
- `POST /api/v1/profiles` — create or replace a profile by ID
- `GET /api/v1/profiles/{profile_id}` — retrieve a profile
- `POST /api/v1/profiles/{profile_id}/compile` — compile against a role brief

Example request body for compile:

```json
{
  "title": "People Operations Lead",
  "requirements": [
    {"label": "Build scalable onboarding", "skills": ["onboarding", "process design"]},
    {"label": "Use workforce analytics", "skills": ["people analytics", "SQL"]}
  ]
}
```

## Demo scenario

The seeded profile belongs to a fictional People Operations Lead. It includes onboarding and workforce analytics achievements, each with a source label. The role brief requests onboarding design, HRIS reporting, and employee relations. The matrix should show supported and partially supported requirements, cite the source claim, and mark unsupported areas as gaps rather than generating claims.

Screenshot placeholder: `docs/assets/workspace-placeholder.svg`. Replace it with a real capture after launching the app.

## Data model

`profiles(id TEXT PRIMARY KEY, payload_json TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL)`. The JSON payload is schema-validated and contains `full_name`, `headline`, `email`, `location`, `skills[]`, `experience[]`, `achievements[]`, and `education[]`. Achievements have stable IDs, text, skill tags, and evidence references. Evidence has a type, label, and optional URL. No resume content is sent to a remote service in the MVP.

## Security and privacy

- Local SQLite by default; do not expose the service publicly without authentication and TLS.
- Validate IDs, URLs, email, skill tags, and payload sizes at the API edge.
- Store only user-supplied career facts. Never store credentials, government IDs, or unnecessary sensitive personal data.
- `.env` and local database files are git-ignored. Back up and delete local data deliberately.
- Any future AI integration must be opt-in, disclose provider/data flow, support redaction, and require approval before accepting edits.
- For hosted use, add per-user authorization, encryption at rest, export/delete controls, audit logging, rate limits, and tenant-isolation tests.

## Failure modes and limitations

- Token matching misses synonyms and context; use the explanation to spot false negatives.
- A high match score does not prove a claim is accurate; users must verify source evidence.
- User-entered evidence may be incomplete or biased; missing records are not proof that work did not happen.
- SQLite is not a multi-instance database; horizontal scale requires a migration.
- No binary document export in this scaffold; browser output is a preview of the evidence matrix.
- ATS behavior varies widely; checks are hygiene hints, not a compatibility guarantee.

## Evaluation plan

Build a consented, redacted benchmark of role requirements and expert-labeled supporting claims. Measure requirement top-1/top-3 recall, unsupported-claim rate, evidence coverage, explanation usefulness, and p50/p95 compile latency across profile sizes. Compare lexical-only matching with the explicit skill taxonomy. Test perturbations: synonym substitutions, irrelevant keyword stuffing, missing evidence, reordered input, and duplicated claims. Require deterministic outputs and a zero fabricated-claim rate in all tests.

## Roadmap

1. MVP: profile store, evidence compiler, demo UI, tests, and container setup.
2. Structured editor: experience/education forms, save state, accessible keyboard flows.
3. Export: versioned templates and deterministic PDF/DOCX rendering.
4. Import: parse common formats into a review queue; never auto-accept uncertain fields.
5. Tailoring: reusable role versions, change diffs, and user-approved suggestions.
6. Privacy and scale: encryption, auth, PostgreSQL adapter, retention, and deployment guide.

## License

MIT. See [LICENSE](LICENSE).
