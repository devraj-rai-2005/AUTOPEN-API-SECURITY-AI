# AUTOPEN-AI — Autonomous API Security Testing Engine

> A production-oriented autonomous API security assessment platform built with **Microsoft AutoGen, FastAPI, PostgreSQL, Qdrant, Groq, Gemini embeddings, and Next.js**.
>
> The system analyzes an OpenAPI-defined attack surface, generates controlled security tests, executes them through a sandboxed HTTP runner, validates responses with a critic agent, and stores only confirmed findings with evidence and remediation guidance.

---

## 1. What This Project Does

AUTOPEN-AI is an autonomous API security testing engine designed around a closed-loop workflow:

```text
OpenAPI Specification
        │
        ▼
   Recon Agent
        │
        ▼
 Threat Vector Selection
        │
        ▼
   Exploit Agent
        │
        ▼
 Sandboxed HTTP Runner
        │
        ▼
   Target API
        │
        ▼
   Critic Agent
        │
        ├── Not confirmed ──► discard / continue
        │
        ▼
 Confirmed Finding
        │
        ▼
 Remediation Agent
        │
        ▼
 PostgreSQL + Evidence
        │
        ▼
 Next.js Security Dashboard
```

The important design choice is that an LLM suggestion is **not automatically treated as a vulnerability**. A finding is created only after an execution trace is evaluated by the Critic Agent.

---

# 2. Core Capabilities

## Autonomous Security Assessment

The system contains four specialized agents:

| Agent                      | Responsibility                                                                                   |
| -------------------------- | ------------------------------------------------------------------------------------------------ |
| **ReconAgent**       | Parses and analyzes endpoint attack surfaces and proposes relevant threat vectors                |
| **ExploitAgent**     | Creates controlled test plans and payloads for selected threat vectors                           |
| **CriticAgent**      | Evaluates the actual HTTP response and decides whether the evidence demonstrates a vulnerability |
| **RemediationAgent** | Generates remediation guidance, reproduction information, and vulnerability metadata             |

The orchestration layer controls the order of execution rather than allowing agents to freely execute arbitrary workflows.

---

## Supported Security Testing

The current implementation includes testing logic around OWASP API Security risks including:

- **API1:2023 — Broken Object Level Authorization (BOLA)**
- **API2:2023 — Broken Authentication**
- **API3:2023 — Broken Object Property Level Authorization**
- **API4:2023 — Unrestricted Resource Consumption / rate limiting**
- **API8:2023 — Security Misconfiguration**

The exact threat vectors exercised depend on the supplied OpenAPI specification and the Recon Agent's analysis.

---

# 3. Security Controls

This project was intentionally built with security boundaries around the autonomous agents.

### Target Scope Enforcement

Requests are validated against an explicit target allowlist.

Example development configuration:

```env
ALLOWED_TARGET_DOMAINS=["localhost", "127.0.0.1", "staging.local"]
```

Unauthorized hosts are rejected by the HTTP execution layer.

### SSRF Protection

The HTTP runner validates target URLs and also protects against redirect-based scope escapes.

A redirect from an allowed target toward a blocked address such as:

```text
169.254.169.254
```

is intercepted instead of being followed.

### Rate Limiting

The execution layer includes request-rate controls to prevent uncontrolled request generation.

Current development configuration:

```env
MAX_REQUESTS_PER_SECOND=5.0
REQUEST_TIMEOUT_SECONDS=10.0
```

### Concurrency Controls

The execution system uses bounded execution rather than allowing unlimited concurrent security requests.

### Resilient HTTP Execution

The HTTP layer includes timeout handling, retry/backoff behavior, jitter, and controlled failure handling.

### Prompt-Injection Isolation

Untrusted API responses are sanitized before being used as agent context.

The security model treats target responses as **data**, not as trusted instructions.

### Credential Redaction

Sensitive request headers and credential-like values are redacted before evidence is persisted or displayed.

Examples include:

```text
Authorization
X-Api-Key
JWT / token-like values
```

### Deterministic Vulnerability Classification

The system includes classification enforcement so that similar behaviors are not blindly assigned to unrelated OWASP categories.

For example, authentication failures and cross-object authorization failures are evaluated using separate taxonomy logic.

### Deterministic CVSS Calculation

The project includes a mathematical CVSS v3.1 calculation layer rather than relying exclusively on an LLM-generated score.

---

# 4. Evidence Integrity

Confirmed findings contain structured evidence including:

- HTTP method
- Endpoint
- Request information
- Response status
- Response information
- Latency
- OWASP category
- Severity
- CVSS score/vector
- Reproduction information
- Remediation advice
- Evidence hash
- Finding fingerprint

Finding fingerprints are used to suppress duplicate findings within a scan.

---

# 5. Persistence

The project uses:

### PostgreSQL

Used for persistent application data including:

- scans
- findings
- HTTP traces
- scan status
- evidence relationships

Database schema management is handled through **Alembic migrations**.

The initial migration has been created and successfully applied.

### Qdrant

Used as the vector store for security knowledge retrieval.

The vector memory layer allows the agents to retrieve relevant attack knowledge while evaluating endpoints.

### Gemini Embeddings

Current embedding configuration:

```env
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
EMBEDDING_DIMENSION=3072
```

---

# 6. LLM / Agent Runtime

The current Groq model configuration is:

```env
GROQ_MODEL_NAME=openai/gpt-oss-120b
GROQ_TEMPERATURE=0.1
```

The project uses Microsoft AutoGen for the agent layer while keeping scan execution under deterministic application control.

This means AutoGen is used for agent intelligence, while the orchestration layer controls:

- scan state
- endpoint progression
- cancellation
- execution boundaries
- finding persistence
- completion/failure handling

---

# 7. Backend

The backend is implemented with:

- Python 3.11+
- FastAPI
- Uvicorn
- Pydantic / pydantic-settings
- SQLAlchemy async
- asyncpg
- PostgreSQL
- Qdrant
- httpx
- PyJWT
- Alembic

API authentication supports:

- `X-API-Key`
- Bearer JWT

WebSocket telemetry is also protected by authentication.

---

# 8. Frontend

The dashboard is built with:

- Next.js
- TypeScript
- Tailwind CSS
- shadcn/ui
- WebSocket telemetry

The UI provides:

- scan launch
- target configuration
- OpenAPI specification configuration
- authorization context for the target
- live agent telemetry
- scan status
- verified exploit/finding matrix
- severity and CVSS information
- remediation details

Example completed scan telemetry:

```text
Scan finished.
Audited 4 endpoints.
Confirmed 2 true positive vulnerabilities.
```

The screenshot shown in the project documentation represents a real execution of the local system against the included mock target.

---

# 9. Local Development Architecture

The current development setup intentionally runs the application components locally while using containers for infrastructure services.

```text
┌──────────────────────────────┐
│       Next.js Frontend       │
│        localhost:3000        │
└──────────────┬───────────────┘
               │ HTTP / WebSocket
               ▼
┌──────────────────────────────┐
│        FastAPI Backend       │
│        localhost:8000        │
└───────┬───────────┬──────────┘
        │           │
        │           └──────────────► Mock Vulnerable API
        │                            localhost:8080
        │
        ├────────────► PostgreSQL
        │              localhost:5432
        │
        └────────────► Qdrant
                       localhost:6333
```

Nginx/TLS configuration is included for the later containerized deployment architecture, but the current development workflow does not require running Nginx.

---

# 10. Database Migration Workflow

The project does not rely on runtime `create_all()` for production schema management.

Schema changes are managed through Alembic.

Typical workflow:

```powershell
alembic revision --autogenerate -m "describe schema change"
alembic upgrade head
```

The current database contains the Alembic version table and the application tables for scans, findings, and HTTP traces.

---

# 11. Running Locally

## 11.1 Start PostgreSQL

The development PostgreSQL instance can run in Docker:

```powershell
docker start pen_test_postgres
```

Verify:

```powershell
docker ps
```

PostgreSQL is expected on:

```text
localhost:5432
```

## 11.2 Start Qdrant

Run Qdrant according to the local Docker configuration.

Expected endpoint:

```text
localhost:6333
```

## 11.3 Activate the Python environment

```powershell
conda activate autogen
```

## 11.4 Run database migrations

```powershell
alembic upgrade head
```

## 11.5 Start the backend

```powershell
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

## 11.6 Start the mock target

Run the included vulnerable mock API on:

```text
http://127.0.0.1:8080
```

The OpenAPI document is:

```text
http://127.0.0.1:8080/openapi.json
```

## 11.7 Start the frontend

```powershell
cd frontend
npm run dev
```

Open:

```text
http://localhost:3000
```

---

# 12. Testing

The project includes tests covering the major system layers.

Verified test areas include:

### Tooling

- OpenAPI endpoint extraction
- target scope enforcement

### Agents

- Recon Agent execution
- Critic Agent vulnerability verification
- false-positive rejection

### Vector Memory

- Qdrant collection setup
- semantic security knowledge retrieval

### End-to-End

- backend authentication
- scan creation
- protected WebSocket telemetry
- agent execution
- scan completion
- finding persistence
- cooperative cancellation

### Security Hardening

Stage 1:

- deterministic CVSS calculation
- credential redaction
- OWASP classification enforcement

Stage 2:

- sandboxed HTTP request
- redirect-based SSRF interception
- execution safety controls

Stage 3:

- indirect prompt-injection sanitization
- Critic Agent resilience against injected target content
- REST authentication
- WebSocket authentication

### Controlled Benchmark

A controlled Critic Agent benchmark was also executed using synthetic security traces.

The benchmark covered:

- BOLA true-positive detection
- invalid-authentication false-positive rejection
- input-validation negative case
- mass-assignment true-positive detection

The evaluated benchmark produced:

```text
Precision: 1.0
Recall:    1.0
F1:        1.0
```

This result applies to that **specific controlled benchmark**, not to arbitrary real-world APIs.

---

# 13. Cooperative Cancellation

Long-running scans can be cancelled through the API.

The orchestration layer checks cancellation state between execution steps and also handles task cancellation safely.

Verified behavior:

```text
Scan created
      ↓
Execution started
      ↓
Cancellation requested
      ↓
Scan marked CANCELLED
      ↓
Cancellation event emitted
```

The final end-to-end audit verified both normal completion and cooperative cancellation.

---

# 14. Production-Oriented Design vs Production Deployment

This distinction is important.

The project contains production-oriented engineering controls, but the current demonstrated environment is a **local development deployment**.

Verified locally:

- PostgreSQL persistence
- Alembic migrations
- Qdrant integration
- authenticated API access
- protected WebSocket telemetry
- SSRF/scope enforcement
- rate/concurrency controls
- prompt-injection sanitization
- credential redaction
- deterministic CVSS/classification
- autonomous agent workflow
- evidence persistence
- cancellation
- frontend telemetry

The project should therefore be described as:

> **Production-oriented and security-hardened, with a verified local end-to-end deployment.**

It should not be represented as having been deployed to a production cloud environment unless such a deployment is actually performed.

---

# 15. Security Boundary

AUTOPEN-AI is intended for authorized security assessment.

The target allowlist is a deliberate safety boundary:

```text
Agent
  ↓
Exploit plan
  ↓
Sandboxed HTTP Runner
  ↓
Target URL validation
  ↓
Allowed target?
  ├── No → Block
  └── Yes → Execute
```

The agents do not receive unrestricted network access.

---

# 16. Project Structure

```text
PROJECT 4 AUTOGEN/
│
├── backend/
│   ├── agents/
│   │   ├── recon_agent.py
│   │   ├── exploit_agent.py
│   │   ├── critic_agent.py
│   │   └── remediation_agent.py
│   │
│   ├── api/
│   │   └── v1/
│   │
│   ├── core/
│   │   ├── auth.py
│   │   ├── config.py
│   │   ├── guardrails.py
│   │   └── ...
│   │
│   ├── database/
│   │   ├── models.py
│   │   └── session.py
│   │
│   ├── memory/
│   │   └── vector_store.py
│   │
│   ├── orchestration/
│   │   ├── scan_runner.py
│   │   ├── state_machine.py
│   │   └── scan_registry.py
│   │
│   ├── tools/
│   │   ├── http_runner.py
│   │   └── spec_parser.py
│   │
│   └── main.py
│
├── alembic/
│   ├── versions/
│   └── env.py
│
├── frontend/
│   └── src/
│
├── mock_target/
│
├── nginx/
│   ├── nginx.conf
│   └── ssl/
│
├── tests / test_*.py
├── docker-compose.yml
├── Dockerfile.backend
├── requirements.txt
├── .env.example
└── README.md
```

---

# 17. Engineering Principles

The implementation follows several principles:

1. **LLM suggestions are not evidence.**
2. **Network access is controlled outside the LLM.**
3. **Untrusted target responses are treated as data.**
4. **Findings require execution evidence.**
5. **Secrets are redacted before persistence/display.**
6. **Scan lifecycle is deterministic.**
7. **Database schema changes are migration-driven.**
8. **Duplicate findings are fingerprinted.**
9. **Long-running execution supports cancellation.**
10. **Security claims are based on observed test results rather than assumed model behavior.**

---

# 18. Current Status

**Project status: completed local end-to-end implementation.**

The system has been exercised through the backend, agent layer, security controls, persistence layer, WebSocket telemetry, frontend, mock target, and cancellation pipeline.

The current result is a **production-oriented API security automation project with verified local execution**, rather than a claim of an independently certified production security product.

---

# 19. License

Add the project's chosen license here before publishing the repository.