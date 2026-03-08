# EVGG: Executable & Verifiable Generative AI Governance

A production-grade system for enforcing AI governance policies in higher education institutions, combining **Policy-as-Code**, **Verified RAG**, and **Privacy-Preserving Audit Trails**.

## Quick Start (5 minutes)

### Prerequisites

- Docker & Docker Compose
- Node 20+ (for local frontend development)
- Python 3.11+ (for local backend development)
- pnpm (for Node packages)

### Run Everything with One Command

```bash
docker-compose up
```

This will start:
- PostgreSQL database (port 5432)
- Elasticsearch (port 9200) — optional, for policy search
- Redis (port 6379) — optional, for caching
- Backend API (port 8000) — Python/FastAPI
- Frontend (port 3000) — Next.js 14

**Wait ~30 seconds** for services to initialize. Then:

```bash
# Test API
curl http://localhost:8000/health

# Open frontend
open http://localhost:3000
```

## Docker: how to run + common pitfalls

1) Copy envs: `cp .env.example .env` and set DATABASE_URL/JWT_SECRET/OPENAI_API_KEY as needed.
2) Build & start: `docker compose up -d --build` (or `make up`).
3) Logs: `docker compose logs -f backend frontend`.
4) Health: backend http://localhost:8000/health, frontend http://localhost:3000.
5) Ports: free 3000/8000 locally; Postgres/Elasticsearch/Redis start with healthchecks.
6) Dev vs prod: Compose runs production (no bind mounts). For local hot-reload, run native pnpm/uvicorn.

---

## Development Setup (Local)

### 1. Install Dependencies

**Frontend:**
```bash
cd frontend
pnpm install
```

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -e .
```

### 2. Create .env Files

**backend/.env:**
```bash
DATABASE_URL=postgresql://user:password@localhost:5432/evgg
OPENAI_API_KEY=sk-your-key
ELASTICSEARCH_URL=http://localhost:9200
JWT_SECRET=your-secret-key
DEBUG=true
```

**frontend/.env.local:**
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_LMS_API_URL=http://localhost:3001
```

### 3. Start Services

**Backend:**
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
pnpm dev  # http://localhost:3000
```

**Database:**
```bash
# Start just Postgres + Redis + ES (recommended for development)
docker-compose up postgres redis elasticsearch
```

---

## Project Structure

```
evgg/
├── frontend/                      # Next.js 14 app
│   ├── src/
│   │   ├── components/           # React components
│   │   ├── lib/
│   │   │   ├── schemas/          # Zod validation schemas
│   │   │   └── __tests__/        # Unit tests
│   │   └── pages/                # Next.js pages
│   ├── package.json
│   ├── tsconfig.json             # Strict TypeScript config
│   ├── .eslintrc.json            # ESLint strict config
│   └── Dockerfile
│
├── backend/                        # Python/FastAPI app
│   ├── app/
│   │   ├── main.py               # FastAPI entry point
│   │   ├── config.py             # Settings from .env
│   │   ├── schemas/              # Pydantic models (policy, request/response)
│   │   ├── services/             # Business logic
│   │   │   ├── policy_decision_engine.py      # Core enforcement logic
│   │   │   ├── conflict_detection.py          # Conflict detection
│   │   │   └── privacy_ledger.py              # Privacy-preserving logging
│   │   ├── routers/              # API endpoints
│   │   │   ├── enforcement.py    # POST /api/v1/policy/{evaluate,ask}
│   │   │   └── audit.py          # POST /api/v1/audit/log
│   │   └── db/                   # Database (Prisma models, migrations)
│   ├── tests/                    # pytest unit/integration tests
│   ├── pyproject.toml            # Python config (dependencies, pytest)
│   ├── Dockerfile
│   └── prisma/
│       ├── schema.prisma         # Database schema
│       └── migrations/           # Prisma migrations
│
├── docker-compose.yml             # One-command infrastructure
├── package.json                   # Monorepo root (pnpm workspaces)
└── SPEC_IMPLEMENTATION_MAP.md     # Implementation status tracking
```

---

## Core APIs

### 1. Policy Evaluation

**POST /api/v1/policy/evaluate**

Evaluate whether an action is allowed by policy.

**Request:**
```json
{
  "policy_id": "CS101_2026_Spring",
  "context": {
    "student_id_hash": "sha256hash...",
    "course_id": "CS101",
    "assessment_id": "assign_1",
    "assessment_type": "assignment",
    "submission_time": "2026-01-26T14:35:00Z",
    "ai_use_requested": true,
    "role": "student"
  },
  "action": "submit_assignment"
}
```

**Response:**
```json
{
  "decision": "ALLOW",
  "confidence": 0.98,
  "obligations": [
    {
      "type": "disclosure",
      "description": "Disclose AI use",
      "required": true,
      "details": {
        "prompt": "Describe which AI tools you used...",
        "field_name": "ai_disclosure",
        "visible_to_instructor": true
      }
    }
  ],
  "trace": {
    "evaluated_at": "2026-01-26T14:35:00Z",
    "policy_version": "1.0.0",
    "matched_rules": [...],
    "conflict_detected": false
  }
}
```

### 2. AI Use Logging

**POST /api/v1/audit/log**

Log AI use with privacy-preserving measures (no PII stored).

**Request:**
```json
{
  "student_id_hash": "sha256hash...",
  "course_id": "CS101",
  "assessment_id": "assign_1",
  "assessment_type": "assignment",
  "ai_used": true,
  "ai_tool_category": "llm",
  "disclosure_text_hash": "sha256hash...",
  "logging_level": "standard"
}
```

**Response:**
```json
{
  "logged": true,
  "logged_at": "2026-01-26T14:35:00Z",
  "aggregate_updated": false
}
```

### 3. Student Dashboard

**GET /api/v1/audit/student-dashboard/{student_id_hash}/{course_id}**

Retrieve pseudonymized aggregate AI use data for a course.

**Response:**
```json
[
  {
    "assessment_id": "assign_1",
    "assessment_type": "assignment",
    "ai_used_count": 15,
    "ai_not_used_count": 35,
    "hidden_due_to_threshold": false,
    "ai_use_summary": "15 students disclosed AI use; 35 did not."
  }
]
```

---

## Testing

### Frontend Tests (Vitest + RTL)

```bash
cd frontend

# Run tests
pnpm test

# Watch mode
pnpm test --watch

# With UI
pnpm test:ui
```

### Backend Tests (Pytest)

```bash
cd backend

# Run all tests
pytest

# Specific file
pytest tests/test_policy_decision_engine.py

# Verbose with coverage
pytest -v --cov=app tests/
```

---

## Key Features

### 1. Policy-as-Code Enforcement
- Define policies in JSON/YAML with structured schema
- Automatic conflict detection (scope overlaps, contradictory decisions)
- Runtime evaluation with p99 <200ms latency target
- Explainable traces (which rules matched, why decision was made)

### 2. Privacy-Preserving Logging
- **Zero PII**: Only hashed student IDs, course/assessment IDs
- **Timestamps binned to 1-hour granularity** to prevent re-identification
- **Per-course salt** for student ID hashing
- **Aggregation thresholds** (e.g., hide counts if <5 students)
- **Student-facing view**: "5+ students used AI" (not per-individual)

### 3. Verified RAG (Coming Soon)
- Multi-stage verification pipeline:
  1. Citation matching — verify cited clauses exist and quotes are verbatim
  2. Entailment checking — confirm answer logically follows from policy text
  3. Uncertainty labeling — flag ambiguous/low-confidence claims
- Target: >90% citation correctness, <10% hallucination rate

### 4. Scalability & Production-Ready
- PostgreSQL for persistent storage
- Elasticsearch (optional) for full-text policy search
- Redis (optional) for caching decisions
- Docker Compose for single-command deployment
- Type-safe end-to-end (TypeScript + Pydantic)
- Comprehensive test coverage (unit + integration)

---

## Configuration

### Environment Variables

See `.env.example` files in `frontend/` and `backend/`.

**Critical settings:**
- `DATABASE_URL` — PostgreSQL connection string
- `OPENAI_API_KEY` — For RAG (optional for MVP)
- `JWT_SECRET` — Sign tokens (change in production)
- `DEBUG` — Enable debug logging (set to false in production)

---

## Development Workflow

### Adding a New Policy

1. Create a JSON policy file or use the admin UI
2. POST to `/api/v1/policy/upload`
3. Automatic validation + conflict detection
4. Query with `/api/v1/policy/evaluate`

### Example Policy (JSON)

```json
{
  "metadata": {
    "policy_id": "CS101_2026_Spring",
    "institution": "University of Chennai",
    "course_id": "CS101",
    "term": "2026_Spring",
    "version": "1.0.0",
    "author": "prof@university.edu",
    "created_at": "2026-01-26T00:00:00Z",
    "updated_at": "2026-01-26T00:00:00Z",
    "description": "AI use policy for CS101",
    "conflict_strategy": "deny_wins"
  },
  "rules": [
    {
      "rule_id": "allow_brainstorm",
      "name": "Allow AI for brainstorming",
      "description": "Students may use AI tools for initial idea generation",
      "scope": {
        "assessment_type": ["assignment"],
        "role": "student",
        "submission_time": null,
        "course_context": "take_home",
        "accessibility_accommodation": null
      },
      "conditions": {
        "ai_use_requested": true,
        "submission_method": null,
        "prior_warnings": null
      },
      "decision": "ALLOW",
      "obligations": [
        {
          "type": "disclosure",
          "description": "Disclose which AI tools were used",
          "required": true,
          "details": {
            "prompt": "List the AI tools you used and describe their role",
            "field_name": "ai_tools_used",
            "visible_to_instructor": true
          }
        }
      ],
      "priority": 1,
      "effective_from": null,
      "effective_until": null
    }
  ],
  "policy_narrative": {
    "overview": "This policy balances AI tool access with transparency",
    "faq": [
      {
        "question": "Can I use ChatGPT for my assignment?",
        "answer": "Yes, for brainstorming, but you must disclose it.",
        "source_rule_ids": ["allow_brainstorm"]
      }
    ],
    "exceptions": "Students with accessibility accommodations may use AI for all phases",
    "appeals_process": "Contact the Dean of Academics"
  }
}
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `docker-compose up` fails | Ensure Docker daemon is running; check `docker ps` |
| Database connection error | Verify `DATABASE_URL` in `.env`; ensure Postgres is healthy |
| Port already in use | Change port in `docker-compose.yml` or kill existing process |
| `pnpm install` fails | Delete `node_modules` and `pnpm-lock.yaml`; retry |
| Tests fail locally | Ensure PostgreSQL is running; check `DATABASE_URL` |
| Type errors in frontend | Run `pnpm type-check`; ensure `tsconfig.json` is strict |

---

## Monitoring & Logs

### Backend Logs

```bash
# If running in docker-compose:
docker-compose logs -f backend

# If running locally:
# Logs output to console (configured via logging in app/main.py)
```

### Database Health

```bash
# Check Postgres
docker-compose exec postgres pg_isready -U user

# Check Elasticsearch
curl http://localhost:9200/_cluster/health
```

---

## Production Deployment

### Prerequisites

- Managed PostgreSQL (AWS RDS, Google Cloud SQL, etc.)
- Secrets manager (AWS Secrets Manager, HashiCorp Vault, etc.)
- Container registry (Docker Hub, ECR, GCR, etc.)
- Kubernetes or managed container platform

### Steps

1. **Build & push images:**
   ```bash
   docker build -t your-registry/evgg-backend:latest backend/
   docker build -t your-registry/evgg-frontend:latest frontend/
   docker push your-registry/evgg-backend:latest
   docker push your-registry/evgg-frontend:latest
   ```

2. **Set up environment:**
   - Use secrets manager for `JWT_SECRET`, `OPENAI_API_KEY`, `DATABASE_URL`
   - Enable HTTPS/TLS
   - Configure CORS origins (not `*`)

3. **Deploy to Kubernetes** (example):
   ```bash
   kubectl apply -f k8s/deployment.yaml
   ```

4. **Monitor:**
   - Set up logging (CloudWatch, Stackdriver, ELK)
   - Set up monitoring/alerting (Prometheus, DataDog, New Relic)
   - Health check endpoints: `GET /health`, `GET /api/v1/policy/{policy_id}`

---

## Architecture

```
┌─────────────┐
│  Frontend   │ (Next.js 14 + React + TypeScript)
│  (port 3000)│
└──────┬──────┘
       │ HTTP/JSON
       ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Backend API (FastAPI)                        │
│                      (port 8000)                                │
├─────────────────────────────────────────────────────────────────┤
│ ┌──────────────────┐  ┌────────────────────┐  ┌──────────────┐ │
│ │ Enforcement API  │  │  Audit Log API     │  │  RAG Q&A API │ │
│ │ /api/v1/policy/  │  │ /api/v1/audit/log  │  │  (coming)    │ │
│ │ evaluate         │  │                    │  │              │ │
│ └────────┬─────────┘  └────────┬───────────┘  └──────────────┘ │
│          │                     │                                │
│          ▼                     ▼                                │
│ ┌────────────────────────────────────┐                         │
│ │      Policy Decision Engine        │                         │
│ │  • Rule evaluation (scope/         │                         │
│ │    conditions matching)            │                         │
│ │  • Conflict detection              │                         │
│ │  • Obligation derivation           │                         │
│ │  • Trace generation                │                         │
│ └────────────────┬───────────────────┘                         │
│                  │                                              │
│ ┌────────────────▼──────────┐  ┌──────────────────────────┐   │
│ │ Privacy Ledger Service    │  │ Conflict Detection       │   │
│ │  • Student ID hashing     │  │  • Scope overlap check   │   │
│ │  • Timestamp binning      │  │  • Decision contradiction│   │
│ │  • Aggregation thresholds │  │  • Rule priority resolve │   │
│ │  • Dashboard generation   │  │                          │   │
│ └────────────────┬──────────┘  └──────────────────────────┘   │
│                  │                                              │
└──────────────────┼──────────────────────────────────────────────┘
                   │
       ┌───────────┴───────────┬──────────────────┐
       ▼                       ▼                  ▼
   ┌────────┐           ┌───────────┐      ┌──────────┐
   │Postgres│           │ElasticSearch│    │Redis     │
   │Database│           │(optional)   │    │(optional)│
   └────────┘           └───────────┘      └──────────┘
```

---

## Key Files & Modules

| File | Purpose |
|------|---------|
| [backend/app/schemas/policy.py](backend/app/schemas/policy.py) | Pydantic models for all policy-related schemas |
| [backend/app/services/policy_decision_engine.py](backend/app/services/policy_decision_engine.py) | Core enforcement logic: `f(policy, context, action) → decision` |
| [backend/app/services/conflict_detection.py](backend/app/services/conflict_detection.py) | Detects policy conflicts (scope overlaps, contradictions) |
| [backend/app/services/privacy_ledger.py](backend/app/services/privacy_ledger.py) | Privacy-preserving logging (hashing, binning, aggregation) |
| [backend/app/routers/enforcement.py](backend/app/routers/enforcement.py) | API: `POST /api/v1/policy/evaluate`, `POST /api/v1/policy/ask` |
| [backend/app/routers/audit.py](backend/app/routers/audit.py) | API: `POST /api/v1/audit/log`, `GET /api/v1/audit/student-dashboard` |
| [frontend/src/lib/schemas/policy.ts](frontend/src/lib/schemas/policy.ts) | Zod validation schemas (mirrors Pydantic schemas) |
| [backend/prisma/schema.prisma](backend/prisma/schema.prisma) | Database schema (Prisma ORM) |
| [docker-compose.yml](docker-compose.yml) | Infrastructure: Postgres, Redis, Elasticsearch, Backend, Frontend |

---

## Contributing

1. Create a branch: `git checkout -b feature/my-feature`
2. Make changes, ensuring tests pass: `pnpm test` (frontend), `pytest` (backend)
3. Run linting: `pnpm lint` (frontend), `ruff check app/` (backend)
4. Submit PR with clear description

---

## License

MIT

---

**Version**: 1.0.0  
**Last Updated**: 2026-01-26  
**Contact**: research@example.edu
