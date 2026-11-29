# PLOTLINE
### AI-Powered Story & World Intelligence

> Imagine it. Write it. Visualize it. Explore it.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-Authentication-3FCF8E?logo=supabase)
![LangGraph](https://img.shields.io/badge/LangGraph-Orchestration-orange)
![Groq](https://img.shields.io/badge/Groq-LLM_Inference-F55036)
![Status](https://img.shields.io/badge/Status-Active_Development-yellow)

---

## Overview

PLOTLINE is an AI-powered narrative intelligence platform
designed to help writers build, understand, visualize and
maintain complex fictional universes.

Unlike traditional writing applications, PLOTLINE transforms
unstructured narrative text into structured, evidence-backed
character profiles, entities and relationships.

The project combines large language models, graph-based AI
orchestration, deterministic validation and entity resolution
to create a foundation for intelligent fictional world
management.

The long-term vision is to integrate knowledge graphs,
GraphRAG, narrative consistency checking, timeline generation
and AI-powered visual storytelling into a unified platform.

---

## Problem Statement

Writing complex fictional stories introduces several challenges:

- Managing large numbers of characters.
- Tracking relationships across multiple chapters.
- Maintaining narrative consistency.
- Remembering character attributes and motivations.
- Organizing fictional locations and organizations.
- Identifying contradictions in evolving storylines.
- Retrieving relevant information from long narratives.

PLOTLINE aims to solve these problems using AI-driven
narrative understanding and structured knowledge representation.

---

## Core Features

### Implemented

- Secure user authentication using Supabase Auth and JWT.
- Story and chapter management through REST APIs.
- PostgreSQL-backed persistent story storage.
- Chapter revision tracking.
- AI-powered character extraction.
- Physical appearance and personality extraction.
- Location and organization extraction.
- Typed relationship extraction.
- Structured LLM responses using Pydantic.
- Exact textual evidence verification.
- Explicit and inferred fact classification.
- Parallel AI execution using LangGraph.
- Unicode-aware entity name normalization.
- Fuzzy similarity matching using RapidFuzz.
- Duplicate entity detection.
- Canonical entity resolution.
- Relationship reconciliation and deduplication.
- Revision-level extraction provenance.
- Stage-wise AI performance tracking.
- Centralized validation warnings.
- Interactive Swagger API documentation.

### Planned

- Persistent Neo4j knowledge graphs.
- Cross-chapter entity resolution.
- Vector embeddings and semantic retrieval.
- Hybrid GraphRAG.
- Narrative contradiction detection.
- Event extraction and timeline generation.
- AI-assisted story continuation.
- AI-generated character portraits.
- Interactive relationship visualization.
- Rich-text story editor.
- React and TypeScript frontend.
- Comprehensive automated AI evaluation.
- Docker, CI/CD and cloud deployment.

---

## System Architecture

```mermaid
flowchart TD
    A[Client / Swagger API] --> B[FastAPI REST API]
    B --> C[Supabase JWT Authentication]
    C --> D[PostgreSQL]
    D --> E[Chapter Revision Snapshot]
    E --> F[LangGraph Workflow]

    F --> G[Character Extraction]
    F --> H[Entity and Relationship Extraction]

    G --> I[Groq GPT-OSS-120B]
    H --> J[Groq GPT-OSS-120B]

    I --> K[Pydantic and Evidence Validation]
    J --> L[Pydantic and Evidence Validation]

    L --> M[Entity Resolution]
    M --> N[RapidFuzz Similarity Matching]
    N --> O[Relationship Reconciliation]

    K --> P[Aggregation Node]
    O --> P

    P --> Q[Unified Intelligence API Response]

    Q -. Planned .-> R[Neo4j Knowledge Graph]
    R -. Planned .-> S[Hybrid GraphRAG]
    S -. Planned .-> T[React Frontend]
```

The backend follows a modular monolithic architecture with
separation of API routes, business logic, database access,
validation schemas, prompts and AI workflows.

---

## Technology Stack

| Layer | Technology | Status |
|---|---|---|
| Programming Language | Python 3.12 | Implemented |
| Backend Framework | FastAPI | Implemented |
| API Server | Uvicorn | Implemented |
| Relational Database | PostgreSQL | Implemented |
| Authentication | Supabase Auth, JWT | Implemented |
| ORM | SQLAlchemy | Implemented |
| Database Migrations | Alembic | Implemented |
| Data Validation | Pydantic | Implemented |
| LLM Inference | Groq | Implemented |
| Language Model | GPT-OSS-120B | Implemented |
| AI Orchestration | LangGraph | Implemented |
| Entity Matching | RapidFuzz | Implemented |
| Graph Database | Neo4j | Planned |
| Graph Query Language | Cypher | Planned |
| Vector Database | ChromaDB | Planned |
| Embeddings | Sentence Transformers | Planned |
| Retrieval Architecture | Hybrid GraphRAG | Planned |
| Image Generation | FLUX.1-schnell | Planned |
| Frontend | React, TypeScript, Vite | Planned |
| UI Styling | Tailwind CSS | Planned |
| Graph Visualization | React Flow | Planned |
| Rich Text Editor | Tiptap | Planned |
| Containerization | Docker | Planned |
| CI/CD | GitHub Actions | Planned |

---

## AI Intelligence Pipeline

### 1. Character Extraction

The character extraction engine identifies information such as:

- Character names and aliases.
- Age and gender when supported.
- Narrative roles and occupations.
- Physical appearance.
- Personality traits.
- Motivations and abilities.
- Character status and location.
- Supporting narrative evidence.

Unknown attributes remain null or empty instead of requiring
the model to invent missing information.

### 2. Entity and Relationship Extraction

The relationship extraction engine identifies multiple
categories of fictional entities:

- Characters
- Locations
- Organizations
- Factions
- Objects

Relationships are represented using a controlled ontology,
including:

- LOVES
- SIBLING_OF
- PARENT_OF
- FRIEND_OF
- ENEMY_OF
- BELONGS_TO
- BETRAYED
- TRAVELLED_TO
- LEADS
- SERVES
- PROTECTS
- ALLIED_WITH

Each relationship includes source and target entities,
supporting evidence, temporal status and a model-generated
confidence score.

### 3. Evidence Verification

Extracted supporting quotations are checked against the
original chapter content.

The validation pipeline can:

- Reject quotations not present in the source narrative.
- Reject relationships with missing entity references.
- Detect duplicate relationship records.
- Remove unintended self-referencing relationships.
- Generate diagnostic warnings.

Exact quotation verification reduces fabricated evidence,
but does not guarantee that every extracted claim is
semantically correct.

### 4. Entity Resolution

PLOTLINE combines deterministic normalization with fuzzy
string similarity to identify potential duplicate entities.

The resolution pipeline includes:

- Unicode normalization.
- Case normalization.
- Whitespace and punctuation normalization.
- Character title removal for candidate matching.
- Alias comparison.
- Weighted RapidFuzz similarity.
- Canonical entity mapping.
- Review decisions for uncertain matches.

Potential fuzzy and alias matches are preserved separately
rather than automatically merged.

Current entity resolution operates on a single chapter's
extracted entity collection. Persistent cross-chapter
identity resolution is planned.

### 5. Relationship Reconciliation

Following entity resolution, relationship endpoints are
rewritten to reference canonical entities.

The reconciliation layer also removes duplicate edges,
preserves relationship direction and retains supporting
quotations.

---

## LangGraph Workflow

```mermaid
flowchart TD
    A([START]) --> B[Character Extraction]
    A --> C[Relationship Extraction]

    C --> D[Entity Resolution]
    D --> E[Relationship Reconciliation]

    B --> F[Aggregation]
    E --> F

    F --> G([END])
```

Character and relationship extraction execute concurrently.

Each node writes to independent workflow state fields,
while the aggregation node waits for the required branches
to complete.

This architecture improves modularity and provides a
foundation for future retries, conditional routing,
checkpointing and graph persistence.

---

## Preliminary Performance Results

The following results were recorded during local testing
using a sample fantasy story chapter.

| Metric | Result |
|---|---:|
| Expected Characters | 4 |
| Identified Characters | 4 |
| Expected Entities | 7 |
| Resolved Entities | 7 |
| Relationships in Latest Test | 6/7 |
| Sequential Processing Time | 14.697 seconds |
| Parallel Processing Time | 10.209 seconds |
| Observed Latency Reduction | 30.54% |
| Observed Speedup | 1.44x |
| Entity Resolution Time | 2 milliseconds |

The latest test rejected one expected relationship because
its supporting quotation did not exactly match the source.

These are preliminary single-sample development results,
not comprehensive or statistically controlled benchmarks.

A larger evaluation dataset and repeated performance
measurements are planned.

---

## Project Structure

```text
Plotline/
|
|-- backend/
|   |-- app/
|   |   |-- api/
|   |   |   `-- routes/
|   |   |       |-- auth.py
|   |   |       |-- health.py
|   |   |       |-- stories.py
|   |   |       |-- chapters.py
|   |   |       `-- analysis.py
|   |   |
|   |   |-- database/
|   |   |-- models/
|   |   |-- repositories/
|   |   |-- schemas/
|   |   |-- security/
|   |   |
|   |   |-- prompts/
|   |   |   |-- extraction.py
|   |   |   `-- relationships.py
|   |   |
|   |   |-- services/
|   |   |   |-- story_service.py
|   |   |   |-- chapter_service.py
|   |   |   |-- groq_service.py
|   |   |   |-- extraction_service.py
|   |   |   |-- relationship_service.py
|   |   |   |-- entity_resolution_service.py
|   |   |   |-- reconciliation_service.py
|   |   |   `-- analysis_service.py
|   |   |
|   |   |-- utils/
|   |   |   |-- name_normalizer.py
|   |   |   `-- name_similarity.py
|   |   |
|   |   |-- workflows/
|   |   |   |-- state.py
|   |   |   |-- nodes.py
|   |   |   `-- analysis_graph.py
|   |   |
|   |   |-- config.py
|   |   `-- main.py
|   |
|   |-- alembic/
|   |-- alembic.ini
|   |-- requirements.txt
|   |-- test_reconciliation.py
|   `-- .env.example
|
|-- .gitignore
`-- README.md
```

---

## Database Architecture

PLOTLINE currently uses PostgreSQL for persistent application
data.

### Core Database Models

- **Story:** User-owned fictional universe and metadata.
- **Chapter:** Narrative content associated with a story.
- **ChapterRevision:** Historical snapshots of chapter content.

```mermaid
erDiagram
    USER ||--o{ STORY : owns
    STORY ||--o{ CHAPTER : contains
    CHAPTER ||--o{ CHAPTER_REVISION : maintains
```

User identity is managed through Supabase Authentication.

Chapter revisions provide provenance for AI extraction,
allowing analysis results to reference the exact version
of the narrative that was processed.

---

## Getting Started

### Prerequisites

- Python 3.12
- Git
- Supabase account
- PostgreSQL database
- Groq API key

### Clone the Repository

```bash
git clone https://github.com/Saumya-singh2101/Plotline.git
cd Plotline/backend
```

### Create a Virtual Environment

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Environment Configuration

Create a `.env` file inside the backend directory using
`.env.example` as a reference.

```env
APP_NAME=Plotline
APP_VERSION=0.1.0
APP_ENV=development
DEBUG=True

SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_api_key
DATABASE_URL=your_postgresql_connection_string

GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Use valid credentials and a database connection string
compatible with your Supabase configuration.

Never commit the `.env` file or expose API keys,
database passwords or authentication tokens.

### Run Database Migrations

```bash
alembic upgrade head
```

### Start the Backend

```bash
python -m uvicorn app.main:app --reload
```

### API Documentation

After starting the server:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

---

## API Overview

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/v1/health | Health check |
| POST | /api/v1/auth/register | Register a user |
| POST | /api/v1/auth/login | Authenticate user |
| GET | /api/v1/auth/me | Current user |
| POST | /api/v1/auth/refresh | Refresh authentication |
| POST | /api/v1/stories | Create a story |
| GET | /api/v1/stories | Retrieve stories |
| POST | /api/v1/stories/{story_id}/chapters | Create chapter |
| GET | /api/v1/stories/{story_id}/chapters | Retrieve chapters |
| POST | /api/v1/chapters/{chapter_id}/analyze | Run AI analysis |

Additional CRUD and revision endpoints are available
through the generated Swagger documentation.

---

## Example Narrative Intelligence

### Input

```text
Aurora was the princess of Avalon.
She secretly loved Damien, a royal knight.
Her brother Kael betrayed Avalon and joined the Crimson Order.
King Alexander was the father of Aurora and Kael.
Kael travelled to the Shadow Kingdom.
```

### Illustrative Knowledge Graph

```mermaid
graph LR
    Aurora -->|LOVES| Damien
    Aurora -->|SIBLING_OF| Kael
    Alexander[King Alexander] -->|PARENT_OF| Aurora
    Alexander -->|PARENT_OF| Kael
    Kael -->|BETRAYED| Avalon
    Kael -->|BELONGS_TO| Crimson[Crimson Order]
    Kael -->|TRAVELLED_TO| Shadow[Shadow Kingdom]
```

This example illustrates the intended structured
representation of a narrative.

The actual extraction output depends on the supplied
chapter and the model's inference results.

---

## Testing

Run the deterministic relationship reconciliation test:

```bash
python test_reconciliation.py
```

Test application imports:

```bash
python -c "from app.main import app; print('Application loaded successfully')"
```

Additional unit tests, authentication tests, integration
tests and AI evaluation benchmarks are planned.

---

## Security

- JWT-based authentication.
- User-scoped story and chapter retrieval.
- Environment-based secret management.
- Database Row Level Security enabled.
- Structured request and response validation.
- Controlled AI provider error responses.
- Database transaction release before AI inference.

Production security hardening, comprehensive authorization
testing, global rate limiting and deployment configuration
remain ongoing work.

---

## Engineering Challenges

The development process involves addressing practical
software engineering and AI reliability challenges:

- PostgreSQL connectivity and connection pooling.
- Database migrations.
- Authentication and token handling.
- Structured LLM response validation.
- Fabricated supporting evidence.
- Entity duplication.
- Relationship directionality.
- Parallel workflow synchronization.
- Extraction quality and latency trade-offs.
- Preserving narrative revision provenance.

---

## Development Roadmap

### Phase 1 — Backend Foundation

- [x] Module 1: FastAPI Project Setup
- [x] Module 2: Supabase and PostgreSQL
- [x] Module 3: Authentication and JWT
- [x] Module 4: Database Models and Migrations
- [x] Module 5: Story and Chapter CRUD
- [x] Module 6: Chapter Revision Tracking

### Phase 2 — Narrative Intelligence

- [x] Module 7: Character Extraction
- [x] Module 8: Relationship Extraction
- [x] Module 9: LangGraph Orchestration
- [x] Module 10: Entity Resolution

### Phase 3 — Knowledge Intelligence

- [ ] Module 11: Neo4j Knowledge Graph
- [ ] Module 12: Vector Embeddings and ChromaDB
- [ ] Module 13: Hybrid GraphRAG
- [ ] Module 14: Contradiction Detection
- [ ] Module 15: Event Extraction and Timeline Generation

### Phase 4 — Generative AI and User Experience

- [ ] Module 16: AI Story Generation
- [ ] Module 17: AI Character Image Generation
- [ ] Module 18: React Frontend

### Phase 5 — Production Engineering

- [ ] Module 19: Automated Testing and AI Benchmarking
- [ ] Module 20: Docker, CI/CD and Deployment

**Current milestone: 10 of 20 modules implemented.**

Completed modules have their core functionality implemented.
Comprehensive testing and production hardening are ongoing.

---

## Future Vision

PLOTLINE aims to evolve into a complete narrative operating
system for writers, combining:

- Intelligent story editing.
- Interactive fictional world exploration.
- Persistent knowledge graphs.
- Context-aware AI assistance.
- Narrative consistency analysis.
- AI-powered character visualization.
- Evidence-backed fictional world intelligence.

---

## Author

**Saumya Singh**

- GitHub: [Saumya-singh2101](https://github.com/Saumya-singh2101)

---

## Project Status

PLOTLINE is currently under active development.

This project explores the intersection of software
engineering, large language models, knowledge graphs,
information retrieval and generative AI.

---

**PLOTLINE — Imagine it. Write it. Visualize it. Explore it.**
