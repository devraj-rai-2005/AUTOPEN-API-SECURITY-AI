
# 🛠️ AUTOPEN-AI — Implementation & Run Guide

This document explains how to install, configure, run, test, and validate the AUTOPEN-AI platform.

---

# 1. Prerequisites

Install:

* Python 3.11+
* Node.js 20+
* npm
* Docker Desktop
* Git

Recommended:

```text
Windows 10/11
Python 3.11
Node.js 20+
Docker Desktop
Conda
```

---

# 2. Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd "PROJECT 4 AUTOGEN"
```

---

# 3. Create Python Environment

Using Conda:

```bash
conda create -n autogen python=3.11
conda activate autogen
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

---

# 4. Configure Environment Variables

Create:

```text
.env
```

from:

```text
.env.example
```

Required variables:

```env
PROJECT_NAME="Autonomous API Pen-Testing Engine"

ENVIRONMENT=development

GROQ_API_KEY=your_groq_api_key
GROQ_MODEL_NAME=openai/gpt-oss-120b

GEMINI_API_KEY=your_gemini_api_key
GEMINI_EMBEDDING_MODEL=text-embedding-004
EMBEDDING_DIMENSION=3072

SYSTEM_API_KEY=your_secure_system_api_key
JWT_SECRET_KEY=your_secure_jwt_secret

DATABASE_URL=sqlite+aiosqlite:///./pen_test.db

QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION_NAME=api_vuln_knowledge

ALLOWED_TARGET_DOMAINS=["localhost","127.0.0.1"]

MAX_REQUESTS_PER_SECOND=5.0
REQUEST_TIMEOUT_SECONDS=10.0
```

Never commit `.env` to Git.

---

# 5. Start Qdrant

For local development:

```bash
docker run -d \
  --name pen_test_qdrant \
  -p 6333:6333 \
  -v qdrant_storage:/qdrant/storage \
  qdrant/qdrant:v1.11.0
```

Verify:

```text
http://localhost:6333
```

---

# 6. Start the Mock Vulnerable API

Open Terminal 1:

```bash
conda activate autogen
```

From the project root:

```bash
uvicorn mock_target.main:app --host 127.0.0.1 --port 8080
```

The mock target should now be available at:

```text
http://127.0.0.1:8080
```

This target exists for controlled security testing.

---

# 7. Start the Backend

Open Terminal 2:

```bash
conda activate autogen
```

Run:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Development mode may also use:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

Backend:

```text
http://localhost:8000
```

API documentation:

```text
http://localhost:8000/docs
```

Health endpoint:

```text
http://localhost:8000/health
```

---

# 8. Start the Frontend

Open Terminal 3.

```bash
cd frontend
npm install
npm run dev
```

Frontend:

```text
http://localhost:3000
```

---

# 9. Local Architecture

When running locally:

```text
                 Browser
                    │
                    ▼
             Next.js :3000
                    │
                    ▼
             FastAPI :8000
                    │
        ┌───────────┼───────────┐
        │           │           │
        ▼           ▼           ▼
     Qdrant     Mock API     SQLite
     :6333       :8080
```

The backend should use:

```text
http://127.0.0.1:8080
```

as the target URL during local testing.

Do not use:

```text
http://mock_target:8080
```

when the backend is running directly on the host.

`mock_target` is a Docker Compose service hostname and is intended for container-to-container communication.

---

# 10. Run Individual Tests

Run tool tests:

```bash
python test_tools.py
```

Run agent tests:

```bash
python test_agents.py
```

Run vector-memory tests:

```bash
python test_vector_memory.py
```

Run E2E:

```bash
python test_e2e_scan.py
```

Run security guardrail tests:

```bash
python test_security_guardrails.py
```

Run hardening Stage 1:

```bash
python test_hardening_stage1.py
```

Run hardening Stage 2:

```bash
python test_hardening_stage2.py
```

Run hardening Stage 3:

```bash
python test_hardening_stage3.py
```

Run the final production-oriented E2E:

```bash
python test_final_production_e2e.py
```

---

# 11. Final E2E Test

Before running:

### Terminal 1

```bash
uvicorn mock_target.main:app --host 127.0.0.1 --port 8080
```

### Terminal 2

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

### Terminal 3

```bash
python test_final_production_e2e.py
```

The test validates:

```text
Authentication
      ↓
Scan Creation
      ↓
WebSocket Authentication
      ↓
Recon
      ↓
Exploit
      ↓
HTTP Execution
      ↓
Critic
      ↓
Finding / Remediation
      ↓
Persistence
      ↓
Completion
      ↓
Cancellation
```

Expected final output:

```text
PRODUCTION AUDIT VERIFICATION: ALL 5 CHECKS PASSED.
```

---

# 12. Docker Deployment

For the complete self-contained stack:

```bash
docker compose up --build -d
```

Check running containers:

```bash
docker compose ps
```

Expected services:

```text
pen_test_qdrant
pen_test_mock_target
pen_test_backend
pen_test_frontend
```

---

# 13. Docker Logs

Backend:

```bash
docker compose logs -f backend
```

Frontend:

```bash
docker compose logs -f frontend
```

Mock target:

```bash
docker compose logs -f mock_target
```

Qdrant:

```bash
docker compose logs -f qdrant
```

All services:

```bash
docker compose logs -f
```

---

# 14. Docker Health Verification

Check:

```bash
docker compose ps
```

The backend should eventually report:

```text
healthy
```

Verify the backend:

```text
http://localhost:8000/health
```

Verify frontend:

```text
http://localhost:3000
```

Verify mock target:

```text
http://localhost:8080
```

---

# 15. Production Docker Environment

Before running the Compose stack, create a `.env` file in the project root.

Example:

```env
GROQ_API_KEY=your_real_groq_key
GEMINI_API_KEY=your_real_gemini_key

SYSTEM_API_KEY=generate_a_strong_random_key
JWT_SECRET_KEY=generate_a_long_random_secret
```

The Compose file runs the backend with:

```text
ENVIRONMENT=production
```

This is intentional.

Production mode verifies that authentication and WebSocket security controls are actually enforced.

---

# 16. Docker Service Communication

Inside Docker Compose:

```text
backend → qdrant:6333
backend → mock_target:8080
```

Therefore:

```env
QDRANT_HOST=qdrant
```

and:

```text
mock_target
```

is a valid internal Docker hostname.

From the browser/host:

```text
localhost:8000
localhost:8080
localhost:3000
```

are used.

---

# 17. Stop the System

Stop containers:

```bash
docker compose down
```

Stop and remove volumes:

```bash
docker compose down -v
```

⚠️ Removing volumes deletes persisted Docker data including the local Qdrant/backend volume data.

---

# 18. Troubleshooting

## Backend cannot connect to mock target

Local execution:

```text
http://127.0.0.1:8080
```

Docker execution:

```text
http://mock_target:8080
```

Do not mix the two networking models.

---

## Qdrant connection failure

Check:

```bash
docker ps
```

Verify Qdrant:

```text
http://localhost:6333
```

---

## Database column missing

If using the local development SQLite database and the schema changed during development, the local database may contain an older schema.

For disposable local development data:

1. Stop the backend.
2. Remove the local SQLite database.
3. Restart the backend.
4. Allow the application to recreate the development schema.

For real production environments, use database migrations rather than deleting the database.

---

## WebSocket authentication failure

Development:

```env
ENVIRONMENT=development
```

Production:

```env
ENVIRONMENT=production
SYSTEM_API_KEY=<secure-key>
```

The production WebSocket requires authentication.

---

## Groq model error

Ensure:

```env
GROQ_MODEL_NAME=openai/gpt-oss-120b
```

Do not use the deprecated model configuration that previously produced a model-not-found error.

---

# 19. Recommended Development Workflow

Use this sequence:

```text
1. Modify code
       ↓
2. Run unit/tool tests
       ↓
3. Run agent tests
       ↓
4. Run security tests
       ↓
5. Run hardening tests
       ↓
6. Run E2E
       ↓
7. Run final production E2E
       ↓
8. Build Docker image
       ↓
9. Start Docker Compose
       ↓
10. Validate complete Docker stack
```

---

# 20. Security Rules

Only test targets that you own or have explicit authorization to test.

Do not remove or bypass:

```text
Scope Enforcement
SSRF Protection
Authentication
Rate Limiting
Prompt Injection Protection
Execution Timeouts
Cancellation Controls
```

These controls are part of the platform architecture.

---

# 21. Production Deployment Roadmap

The included Compose environment is designed for reproducible self-contained deployment and validation.

For an actual internet-facing production deployment, add:

```text
PostgreSQL
Alembic
HTTPS/WSS
Reverse Proxy
Secret Manager
Centralized Logging
Metrics
Backups
CI/CD
Container Security Scanning
```

The core autonomous security-testing architecture does not need to change.

---

# 22. Final Validation Checklist

Before declaring a release:

```text
[ ] Environment variables configured
[ ] Secrets not committed
[ ] Unit tests passing
[ ] Agent tests passing
[ ] Vector memory tests passing
[ ] Security guardrails passing
[ ] Hardening Stage 1 passing
[ ] Hardening Stage 2 passing
[ ] Hardening Stage 3 passing
[ ] Final E2E passing
[ ] Docker build passing
[ ] Docker services healthy
[ ] Frontend accessible
[ ] Backend health check passing
[ ] WebSocket authentication passing
[ ] Mock target reachable
[ ] Complete scan successfully executed
```

---

# ✅ Expected Final State

A successful implementation should provide:

```text
Frontend
   │
   ▼
Authenticated FastAPI API
   │
   ▼
Deterministic Scan Orchestrator
   │
   ├── ReconAgent
   ├── ExploitAgent
   ├── CriticAgent
   └── RemediationAgent
          │
          ▼
   Security Sandbox
          │
          ▼
   Authorized API Target
          │
          ▼
   Evidence + Findings
          │
          ├── CVSS
          ├── OWASP Classification
          ├── Evidence Hash
          ├── Deduplication
          └── Remediation
```

**Implementation Status: E2E validated and ready for Docker production-oriented validation.**
