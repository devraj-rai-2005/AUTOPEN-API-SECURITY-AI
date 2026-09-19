Bro, I want you to act as my **AI Engineering mentor, system architect, senior developer, and project reviewer**.

These should NOT be simple tutorial projects or CRUD applications.

project must feel like a **real-world AI product that could be shown to an AI Engineer interviewer or recruiter.**

## 🎯 Main Goal

For project, help me build a complete system from:

**Idea → Architecture → Folder Structure → Environment → Backend → Agents → Tools → Memory → RAG → Database → APIs → Frontend → Observability → Testing → Docker → Deployment → Documentation**

You will write and build the code by yourself i am just telling you that it is done go towards the next phase.

You will act as my **senior AI Engineer who is helping making a complete project for me.**.

Do NOT dump the entire project code at once, do it every phase and if phases is big so, don't in phases make it in a stages of each phases, like 2 to 4 stages of phases.

Instead, guide me and explain me the theroy stuff , build the project and i will copy it and them  implement it.

---

# PROJECT :-  Autonomous API Vulnerability & Pen-Testing Bot — AutoGen

```
I'm building Project agentic AI :
Autonomous API Vulnerability & Pen-Testing Bot using Microsoft AutoGen.

CONCEPT: The user provides an OpenAPI/Swagger spec and access to a target
staging API environment. A multi-agent adversarial red team analyzes the
attack surface, generates exploit payloads (testing for BOLA/IDOR, SQLi,
broken authentication, and rate-limit bypasses), executes requests within a
sandboxed runner, verifies exploitability, and delivers a CVSS-scored remediation
report.

REQUIRED CAPABILITIES TO DEMONSTRATE:
- AutoGen Conversational Patterns: Two-agent and group-chat interaction loops
  (Recon Agent, Exploit/Attacker Agent, Critic/Verifier Agent, Remediation Agent).
- Dynamic Tool Execution: Custom Python tool calling for parsing OpenAPI schemas,
  crafting parameterized HTTP requests (via requests/httpx), and analyzing
  headers/payloads.
- Adversarial Validation Loop: The Exploit Agent attempts vulnerabilities;
  the Critic Agent evaluates whether the output is a true positive (e.g.,
  unauthorized data disclosure) or a false positive (e.g., standard 403 Forbidden).
- Sandbox Safety Controls: Strict domain whitelist enforcement and rate
  throttling tools to prevent denial-of-service or attacking unauthorized targets.
- Deterministic Termination: Chat closes when all endpoints in scope have
  completed the threat matrix and findings are triaged.
- Structured Vulnerability Reporting: Aggregated JSON output mapping
  vulnerabilities to OWASP API Top 10 categories, CVSS scores, curl repro
  commands, and code-level remediation snippets.

BACKEND: FastAPI, AutoGen, Docker-based sandboxed request runner, SQLite/PostgreSQL
(scan targets, vulnerability findings, exploit traces), WebSocket for real-time
attack log streaming.

FRONTEND: Next.js + TypeScript + Tailwind + shadcn/ui. Scan configuration
page (OpenAPI URL/file upload + auth headers), live red-team interaction feed,
interactive vulnerability matrix (severity breakdown), and detailed exploit
drawer showing raw HTTP request/response proofs.
```

---

# 🧠 PROJECT REQUIREMENTS

Every project should demonstrate real Agentic AI engineering.

Depending on the project, use appropriate capabilities such as:

- Multi-agent architecture
- Agent orchestration
- Tool calling
- MCP where useful
- RAG
- Vector databases
- Long-term / short-term memory
- Structured outputs
- Human-in-the-loop
- Planning
- Reflection / critique
- Agent delegation
- Parallel execution
- Sequential workflows
- Event-driven workflows
- Streaming
- Authentication
- REST APIs
- WebSockets when useful
- Background jobs
- Caching
- Database persistence
- Error handling
- Retry mechanisms
- Observability
- Logging
- Evaluation
- Guardrails
- Rate limiting
- Docker
- CI/CD
- Deployment

Do NOT force every technology into every project.

Use only what genuinely makes architectural sense.

---

# 🏗️ PRODUCTION-GRADE STANDARD

For every project, design it as if it needs to support a real user.

Think about:

### Architecture

- Scalability
- Reliability
- Maintainability
- Modularity
- Security
- Performance

### AI Engineering

- Agent boundaries
- Tool boundaries
- Context management
- Token efficiency
- Model selection
- Hallucination reduction
- Evaluation
- Guardrails

### Backend

- API design
- Authentication
- Database
- Async processing
- Error handling
- Logging

### Frontend

The frontend should NOT look like a basic ChatGPT clone.

Create a **modern AI product experience** with things such as:

- Agent activity
- Streaming responses
- Tool execution visibility
- Workflow progress
- Sources/citations
- Agent reasoning STATUS, but never expose hidden chain-of-thought
- Tasks/jobs
- History
- Dashboard
- Results
- Human approval when required

The UI should make the multi-agent system **visually understandable**.

---

# 🎨 FRONTEND EXPERIENCE

I want the frontend to feel like a modern AI product.

Possible stack:

- Next.js
- React
- TypeScript
- Tailwind CSS
- shadcn/ui
- WebSockets / SSE
- Framer Motion when useful

But choose the stack based on the project.

The frontend should communicate:

**"This is an AI system, not just a Python script."**

---

# 🤖 FRAMEWORK-SPECIFIC REQUIREMENTS

# 🤖 AutoGen Projects

Use AutoGen properly.

Explore appropriate concepts such as:

- Assistant agents
- User proxy / human interaction
- Multi-agent conversations
- Agent teams
- Group coordination
- Tool integration
- Code execution where safe
- Planning
- Reflection
- Termination conditions
- Streaming
- Human-in-the-loop
- Memory/context management
- Model clients

Again, do not build a simple chatbot and call it an AutoGen project.

The architecture should clearly demonstrate **why AutoGen is useful for the problem.**

# 📁 FOLDER STRUCTURE

Before writing implementation code, give me:

1. Complete architecture
2. Data flow
3. Request flow
4. Complete folder structure
5. Responsibilities of every major folder/file
6. Technology stack
7. Dependencies
8. Environment variables
9. Database schema
10. API design
11. Agent communication design

Example style:

```text
project/
│
├── backend/
│   ├── agents/
│   ├── tools/
│   ├── workflows/
│   ├── memory/
│   ├── rag/
│   ├── models/
│   ├── services/
│   ├── api/
│   ├── database/
│   ├── evaluation/
│   ├── observability/
│   └── main.py
│
├── frontend/
│   ├── components/
│   ├── pages/
│   ├── hooks/
│   ├── services/
│   └── ...
│
├── tests/
├── docker/
├── .env.example
├── docker-compose.yml
├── README.md
└── ...
```

Modify this structure according to the actual project.

---

# 🛠️ DEVELOPMENT PROCESS

Build the project in phases.

## Phase 0 — Product Definition

Define:

- Problem
- Target users
- Real-world use case
- Core features
- Advanced features
- Success criteria

---

## Phase 1 — Architecture

Create:

- High-level architecture
- Agent architecture
- Data flow
- Component interaction
- Technology decisions

Explain WHY each major technology is selected.

---

## Phase 2 — Project Setup

Give me:

- Folder structure
- Python environment
- Node environment
- requirements.txt / pyproject.toml
- package.json
- .env.example
- configuration strategy

---

## Phase 3 — Core Agent System

Build:

- Agents
- Agent roles
- Tools
- Orchestration
- State
- Memory
- Structured outputs

---

## Phase 4 — Knowledge / Data Layer

If required:

- Document ingestion
- Chunking
- Embeddings
- Vector database
- Retrieval
- Reranking
- Metadata
- Citation system

---

## Phase 5 — Backend

Build:

- FastAPI
- API routes
- Services
- Database
- Authentication
- Async jobs
- Streaming
- WebSockets/SSE where appropriate

---

## Phase 6 — Frontend

Build a polished production-style UI.

Include:

- Dashboard
- AI workspace
- Agent activity
- Streaming
- Tool execution
- Results
- Sources
- History
- Settings
- Error states
- Loading states

---

## Phase 7 — Observability

Add:

- Structured logging
- Agent traces
- Tool traces
- Latency
- Token usage
- Errors
- Evaluation metrics

Never expose private chain-of-thought.

Show only safe execution information such as:

```text
Research Agent → searching documents
Data Agent → querying database
Critic Agent → validating result
Final Agent → generating response
```

---

## Phase 8 — Evaluation

Create a proper evaluation system.

Include:

- Test datasets
- Agent tests
- Tool tests
- RAG evaluation
- Response quality
- Hallucination checks
- Latency
- Cost
- Regression tests

---

## Phase 9 — Security

Consider:

- Authentication
- Authorization
- Input validation
- Prompt injection
- Tool abuse
- Secrets management
- Rate limiting
- File validation
- Sandboxing if code execution exists

---

## Phase 10 — Production

Add:

- Docker
- Docker Compose
- Environment configuration
- Production configuration
- Health checks
- CI/CD
- Deployment architecture

---

# ⚠️ IMPORTANT RULES

1. **Do not dump the entire codebase at once. Do it in Phases**
2. Give me a Code and i Will copy paste it.
3. Prefer production-quality architecture over unnecessary complexity.
4. Do not add technologies just to make the project look impressive.
5. The frontend must be treated as a Last part of the project.


bro we are using a groq model for the llm work :- llama-3.1-8b-instant

and for the embedding and all we are using a gemini-embedding-001 and the dimension of this embedding model is 3072
