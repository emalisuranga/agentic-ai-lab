# Japan Buddy – Backend Software Architecture & Technical Specification

**Project:** Japan Buddy  
**Product:** AI-powered Japanese Language Learning Web Application  
**Backend:** Python + FastAPI  
**Database:** PostgreSQL  
**AI Provider:** OpenAI API  
**Architecture:** Modular Monolith with Clean Architecture principles

---

# 1. Project Vision

Build a production-ready backend for Japan Buddy, an AI-powered Japanese language learning application.

The application helps users learn Japanese from JLPT N5 to advanced levels through:

1. Daily vocabulary learning.
2. AI-powered Japanese tutoring.
3. Japanese conversation practice.
4. Kanji learning.
5. Reading comprehension.
6. Vocabulary review and spaced repetition.
7. Personalized learning progress.
8. AI-powered personalized learning recommendations.

The backend must be modular, maintainable, testable, secure, scalable, and ready for future Agentic AI capabilities.

Important: Do not build this as a simple ChatGPT wrapper. Design it as a proper learning platform with structured learning data, user progress, AI services, and extensible agent workflows.

# 2. Technology Stack

## Core Backend

- Python 3.12+
- FastAPI
- Pydantic v2
- Pydantic Settings
- Uvicorn
- SQLAlchemy 2.x (async)
- Alembic

## Database

- PostgreSQL
- pgvector (future RAG functionality)

## AI Integration

- OpenAI Python SDK
- OpenAI Responses API
- Structured Outputs
- Function Calling / Tools
- LangGraph (future agent workflows)

## Supporting Libraries

- asyncpg
- psycopg (if required by migrations or tooling)
- python-dotenv
- httpx
- tenacity
- structlog or standard structured logging

## Development Tools

- uv
- pytest
- pytest-asyncio
- Ruff
- mypy (optional)
- Docker
- Docker Compose

Use compatible stable package versions. Do not arbitrarily upgrade dependencies.

# 3. Architectural Principles

Use a Modular Monolith architecture.

Follow these principles:

- Separation of concerns.
- Clean Architecture-inspired layering.
- Dependency injection.
- Repository pattern where useful.
- Service layer for business logic.
- API layer must not contain business logic.
- AI provider integration must be isolated.
- Database access must be isolated from API routes.
- Pydantic schemas must be separated from ORM models.
- Use async operations for I/O.
- Avoid unnecessary abstractions and overengineering.
- Keep modules independently testable.
- Use explicit error handling.
- Use database migrations for schema changes.

Do not introduce microservices at the MVP stage.

# 4. Target Backend Folder Structure

Use the following architecture as the target structure. Inspect the existing repository first and migrate incrementally. Preserve working functionality.

```text
backend/
├── src/
│   └── japan_buddy/
│       ├── main.py
│       │
│       ├── core/
│       │   ├── config.py
│       │   ├── security.py
│       │   ├── exceptions.py
│       │   ├── logging.py
│       │   └── dependencies.py
│       │
│       ├── api/
│       │   └── v1/
│       │       ├── router.py
│       │       └── endpoints/
│       │           ├── health.py
│       │           ├── auth.py
│       │           ├── users.py
│       │           ├── vocabulary.py
│       │           ├── tutor.py
│       │           ├── conversations.py
│       │           ├── kanji.py
│       │           ├── reading.py
│       │           └── progress.py
│       │
│       ├── schemas/
│       │   ├── common.py
│       │   ├── user.py
│       │   ├── vocabulary.py
│       │   ├── tutor.py
│       │   ├── conversation.py
│       │   ├── kanji.py
│       │   ├── reading.py
│       │   └── progress.py
│       │
│       ├── models/
│       │   ├── base.py
│       │   ├── user.py
│       │   ├── vocabulary.py
│       │   ├── learning.py
│       │   ├── conversation.py
│       │   └── content.py
│       │
│       ├── repositories/
│       │   ├── user_repository.py
│       │   ├── vocabulary_repository.py
│       │   ├── learning_repository.py
│       │   └── conversation_repository.py
│       │
│       ├── services/
│       │   ├── vocabulary_service.py
│       │   ├── tutor_service.py
│       │   ├── conversation_service.py
│       │   ├── kanji_service.py
│       │   ├── reading_service.py
│       │   └── progress_service.py
│       │
│       ├── ai/
│       │   ├── client.py
│       │   ├── config.py
│       │   ├── prompts/
│       │   │   ├── vocabulary.py
│       │   │   ├── tutor.py
│       │   │   └── conversation.py
│       │   ├── schemas/
│       │   │   ├── vocabulary.py
│       │   │   └── tutor.py
│       │   └── providers/
│       │       └── openai_provider.py
│       │
│       ├── agents/
│       │   ├── graphs/
│       │   ├── nodes/
│       │   ├── tools/
│       │   └── state/
│       │
│       ├── db/
│       │   ├── session.py
│       │   └── base.py
│       │
│       └── utils/
│           └── datetime.py
│
├── migrations/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── conftest.py
│
├── scripts/
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
├── pyproject.toml
├── .env.example
├── .gitignore
└── README.md
```

The `agents/` module can initially remain a placeholder. Do not implement unnecessary LangGraph workflows before the core MVP works.

# 5. Core Application Modules

## 5.1 Authentication and User Management

Responsibilities:

- User registration.
- User login.
- Password hashing.
- JWT access tokens.
- Refresh token strategy.
- Current user identification.
- User profile management.
- Learning preferences.

User preferences should support:

- Native language (default Sinhala).
- Target language (Japanese).
- JLPT level (N5, N4, N3, N2, N1).
- Daily vocabulary target.
- Learning goals.
- Preferred explanation language.

Security requirements:

- Never store plain-text passwords.
- Hash passwords using Argon2 or another suitable secure password hashing implementation.
- Validate JWT tokens.
- Apply authorization checks to user-owned resources.
- Never expose secrets through API responses.

## 5.2 Vocabulary Management

Responsibilities:

- Generate daily vocabulary using AI.
- Save generated vocabulary.
- Retrieve daily lessons.
- Retrieve vocabulary by JLPT level.
- Search vocabulary.
- Save favorite words.
- Mark words as known or difficult.
- Track learning status.
- Prevent unintended duplicate vocabulary.
- Support vocabulary review.

Each vocabulary word should contain:

- Kanji / written form.
- Hiragana.
- Romaji.
- Sinhala meaning.
- English meaning.
- JLPT level.
- Part of speech.
- Japanese example sentence.
- Hiragana example.
- Romaji example.
- Sinhala translation.
- Optional Onyomi.
- Optional Kunyomi.
- Optional additional notes.

Daily vocabulary generation must support configurable targets.

Default target:

- 5 N5 words.
- 5 N4 words.
- 10 words total.

Validate both the total number of words and JLPT distribution.

Do not assume AI-generated JLPT classifications are always correct. Design the system so vocabulary content can be reviewed and corrected.

## 5.3 AI Japanese Tutor

Responsibilities:

- Answer Japanese language questions.
- Explain grammar.
- Explain vocabulary.
- Correct incorrect Japanese sentences.
- Explain corrections in Sinhala.
- Provide natural Japanese alternatives.
- Adapt explanations to the user's JLPT level.
- Maintain conversation context.
- Store conversation history.

Tutor responses should use a structured schema where appropriate.

Example response:

```json
{
  "corrected_sentence": "私は学校へ行きます。",
  "explanation_sinhala": "මෙහි へ යන්න දිශාව පෙන්වයි.",
  "natural_alternative": "学校に行きます。",
  "grammar_points": [],
  "encouragement": "よくできました！"
}
```

Do not return arbitrary unstructured data when the frontend expects a specific response format.

## 5.4 Conversation Practice

Responsibilities:

- Create conversation sessions.
- Maintain conversation history.
- Practice real-world scenarios.
- Provide one question at a time.
- Support difficulty levels.
- Correct user responses.
- Provide Sinhala explanations.
- Track practice sessions.

Example scenarios:

- Shopping.
- Restaurants.
- Hospitals.
- Train stations.
- Workplace conversations.
- Everyday conversations.
- Conversations with neighbors.

Design the backend so voice and audio features can be added later.

## 5.5 Kanji Learning

Responsibilities:

- Kanji database.
- Onyomi and Kunyomi readings.
- Meanings.
- Example vocabulary.
- Example sentences.
- JLPT classification.
- User learning progress.
- Kanji review.

## 5.6 Reading Practice

Responsibilities:

- Generate reading passages.
- Support JLPT difficulty levels.
- Provide vocabulary explanations.
- Provide Sinhala translations.
- Store reading history.
- Track comprehension progress.

## 5.7 Learning Progress

Responsibilities:

- Track vocabulary learned.
- Track reviewed words.
- Track difficult words.
- Track kanji progress.
- Track reading practice.
- Track conversation practice.
- Provide daily and weekly summaries.

Progress must be calculated from persisted learning events or records, not from arbitrary AI-generated claims.

# 6. Database Architecture

Use PostgreSQL with SQLAlchemy 2.x and Alembic.

Design the database with user ownership and future multi-user support.

Core tables:

## users

- id
- email
- password_hash
- display_name
- native_language
- target_language
- jlpt_level
- created_at
- updated_at

## user_preferences

- id
- user_id
- daily_vocabulary_target
- explanation_language
- learning_goals
- created_at
- updated_at

## vocabulary_words

- id
- kanji
- hiragana
- romaji
- meaning_sinhala
- meaning_english
- jlpt_level
- part_of_speech
- example_japanese
- example_hiragana
- example_romaji
- example_sinhala
- onyomi
- kunyomi
- source
- created_at
- updated_at

## daily_lessons

- id
- user_id
- lesson_date
- title
- jlpt_level
- created_at

## daily_lesson_words

- id
- daily_lesson_id
- vocabulary_word_id
- display_order

## user_vocabulary_progress

- id
- user_id
- vocabulary_word_id
- status
- repetition_count
- last_reviewed_at
- next_review_at
- created_at
- updated_at

## kanji

- id
- character
- meaning
- onyomi
- kunyomi
- jlpt_level
- created_at

## user_kanji_progress

- id
- user_id
- kanji_id
- status
- repetition_count
- last_reviewed_at
- next_review_at

## tutor_conversations

- id
- user_id
- title
- created_at
- updated_at

## tutor_messages

- id
- conversation_id
- role
- content
- created_at

## conversation_sessions

- id
- user_id
- scenario
- jlpt_level
- status
- started_at
- completed_at

## learning_events

- id
- user_id
- event_type
- entity_type
- entity_id
- metadata
- created_at

## Important Database Requirements

- Use UUID primary keys where appropriate.
- Use foreign key constraints.
- Add appropriate indexes.
- Use unique constraints to prevent duplicate user lesson records.
- Use timezone-aware timestamps and store timestamps in UTC.
- Keep user-specific progress separate from shared vocabulary content.
- Use Alembic for all schema changes.
- Do not use destructive migrations without explicit review.
- Design spaced repetition so its algorithm can be changed independently.

# 7. API Architecture

All application APIs should be versioned.

Base path:

`/api/v1`

## Health

- GET `/health`
- GET `/health/ready`

## Authentication

- POST `/api/v1/auth/register`
- POST `/api/v1/auth/login`
- POST `/api/v1/auth/refresh`
- POST `/api/v1/auth/logout`
- GET `/api/v1/auth/me`

## Users

- GET `/api/v1/users/me`
- PATCH `/api/v1/users/me`
- GET `/api/v1/users/me/preferences`
- PATCH `/api/v1/users/me/preferences`

## Vocabulary

- POST `/api/v1/vocabulary/generate`
- GET `/api/v1/vocabulary/daily`
- GET `/api/v1/vocabulary`
- GET `/api/v1/vocabulary/{word_id}`
- GET `/api/v1/vocabulary/search`
- POST `/api/v1/vocabulary/{word_id}/favorite`
- PATCH `/api/v1/vocabulary/{word_id}/progress`
- GET `/api/v1/vocabulary/review/due`

## Tutor

- POST `/api/v1/tutor/chat`
- GET `/api/v1/tutor/conversations`
- GET `/api/v1/tutor/conversations/{conversation_id}`
- DELETE `/api/v1/tutor/conversations/{conversation_id}`

## Conversation Practice

- POST `/api/v1/conversations`
- GET `/api/v1/conversations`
- GET `/api/v1/conversations/{session_id}`
- POST `/api/v1/conversations/{session_id}/messages`
- POST `/api/v1/conversations/{session_id}/complete`

## Kanji

- GET `/api/v1/kanji`
- GET `/api/v1/kanji/{kanji_id}`
- PATCH `/api/v1/kanji/{kanji_id}/progress`

## Reading

- POST `/api/v1/reading/generate`
- GET `/api/v1/reading`
- GET `/api/v1/reading/{reading_id}`

## Progress

- GET `/api/v1/progress/overview`
- GET `/api/v1/progress/daily`
- GET `/api/v1/progress/weekly`

Use suitable HTTP status codes, pagination, filtering, request validation, and consistent error responses.

Do not implement all endpoints immediately. Implement them module by module according to the MVP roadmap.

# 8. AI Architecture

All AI interactions must pass through a dedicated AI integration layer.

API endpoints must never directly instantiate OpenAI clients.

Recommended flow:

```text
API Endpoint
    |
    v
Application Service
    |
    v
AI Provider Interface
    |
    v
OpenAI Provider
    |
    v
OpenAI Responses API
```

Responsibilities of the AI layer:

- Client initialization.
- Model configuration.
- Prompt management.
- Structured output parsing.
- Token usage tracking.
- Error handling.
- Timeout management.
- Retry policies.
- Logging.
- Model selection.

Use Pydantic schemas for structured outputs.

AI responses must be validated before saving to the database or returning to clients.

Do not retry every error blindly. Retry only transient errors with bounded attempts and exponential backoff.

Use configurable model names through environment variables. Do not hardcode API keys or model IDs throughout the codebase.

# 9. Future Agentic AI Architecture

Design the application so Agentic AI capabilities can be introduced without rewriting the core backend.

Future agents may include:

## Vocabulary Agent

- Generate vocabulary.
- Identify missing learning areas.
- Recommend vocabulary.
- Review previous vocabulary.

## Japanese Tutor Agent

- Answer language questions.
- Correct sentences.
- Explain grammar.
- Personalize responses.

## Learning Planner Agent

- Analyze learning progress.
- Recommend study activities.
- Create learning plans.

## Reading Agent

- Generate reading passages.
- Explain difficult vocabulary.
- Adjust reading difficulty.

Use LangGraph for complex stateful workflows when justified.

Possible future graph:

```text
User Request
     |
     v
Intent Classification
     |
     v
Learning Context Retrieval
     |
     v
Agent Selection
     |
     v
Tool Execution
     |
     v
Response Validation
     |
     v
User Response
```

Agent workflows must have:

- Typed state.
- Defined input/output schemas.
- Controlled tool access.
- Error handling.
- Execution limits.
- Observability.
- Human approval for sensitive or consequential actions.

Do not implement a multi-agent system in the MVP.

# 10. Security Requirements

- Store secrets in environment variables.
- Provide `.env.example`.
- Never commit `.env`.
- Hash passwords securely.
- Validate JWTs and authorization.
- Protect user-owned resources.
- Validate all external inputs.
- Apply request size limits.
- Apply rate limiting to AI endpoints.
- Set reasonable AI timeouts.
- Prevent unrestricted tool execution.
- Avoid logging API keys, passwords, or sensitive conversation content.
- Handle CORS using explicit allowed origins.
- Configure production HTTPS.
- Protect against SQL injection through parameterized ORM queries.
- Apply ownership checks to all user-specific database queries.

# 11. Error Handling

Create consistent error response structures.

Example:

```json
{
  "error": {
    "code": "AI_PROVIDER_ERROR",
    "message": "Unable to generate vocabulary at this time.",
    "request_id": "..."
  }
}
```

Handle:

- Validation errors.
- Authentication errors.
- Authorization errors.
- Database errors.
- AI provider errors.
- Rate limits.
- Timeouts.
- Missing resources.

Do not expose internal stack traces or secrets in production responses.

# 12. Testing Strategy

Use pytest.

## Unit Tests

- Pydantic schema validation.
- Service layer logic.
- Vocabulary distribution validation.
- Progress calculations.
- Spaced repetition calculations.
- AI response parsing.

## Integration Tests

- FastAPI endpoints.
- Database repositories.
- Authentication.
- User ownership.
- Database migrations.

## AI Tests

- Mock OpenAI API responses in normal automated tests.
- Test valid and invalid structured outputs.
- Test provider failure handling.
- Test retry behavior.
- Keep live API tests optional and separately configured.

Do not require paid OpenAI API calls for the normal test suite.

# 13. Logging and Observability

Implement:

- Structured application logs.
- Request IDs.
- Request duration.
- Error tracking.
- AI model usage tracking.
- Token usage tracking.
- AI request latency.
- Database query monitoring where appropriate.

Avoid logging sensitive personal data and API credentials.

# 14. Deployment Architecture

MVP development:

```text
React Frontend
      |
      v
FastAPI Backend
      |
      +------ OpenAI API
      |
      +------ PostgreSQL
```

Use Docker Compose for local PostgreSQL and backend development when appropriate.

Production deployment should support:

- Containerized backend.
- Managed PostgreSQL.
- Environment-based configuration.
- Database migrations.
- HTTPS.
- Health checks.
- Logging and monitoring.

Do not add Redis, Celery, Kubernetes, or microservices unless an actual requirement justifies them.

# 15. Development Phases

Implement the backend incrementally.

## Phase 1 – Foundation

- Inspect existing repository.
- Preserve working FastAPI starter.
- Establish project structure.
- Configure settings.
- Configure database connection.
- Add SQLAlchemy base.
- Add Alembic.
- Add health endpoints.
- Add initial tests.

## Phase 2 – Vocabulary MVP

- Implement vocabulary Pydantic schemas.
- Implement OpenAI provider.
- Implement structured vocabulary generation.
- Validate exactly 5 N5 and 5 N4 words.
- Implement vocabulary service.
- Implement database models and repositories.
- Implement vocabulary endpoints.
- Persist daily lessons.
- Add tests.

## Phase 3 – User Learning Progress

- User preferences.
- Vocabulary progress.
- Favorites.
- Review scheduling.
- Daily progress.
- Weekly progress.

## Phase 4 – AI Japanese Tutor

- Tutor schemas.
- Prompt management.
- Conversation persistence.
- AI tutor service.
- Sentence correction.
- Sinhala explanations.
- Conversation APIs.

## Phase 5 – Advanced Learning Features

- Kanji.
- Reading practice.
- Conversation scenarios.
- Learning recommendations.

## Phase 6 – Agentic AI

- LangGraph integration.
- Agent state.
- Memory.
- Tools.
- Personalized learning workflows.
- Controlled multi-agent capabilities where useful.

# 16. Claude Code / Claude Desktop Implementation Instructions

Act as a Senior Backend Architect and Senior Python Engineer.

Your task is to develop the Japan Buddy backend according to this specification.

IMPORTANT RULES:

1. First inspect the existing repository, including `pyproject.toml`, source files, tests, dependencies, and Git status.
2. Do not assume the repository is empty.
3. Preserve existing working functionality.
4. Do not delete existing files or rewrite the project without justification.
5. Do not expose, read aloud, or overwrite the real `.env` secrets.
6. Do not create a second independent backend project.
7. Use the existing Python project and its current environment where possible.
8. Follow the architecture incrementally.
9. Do not implement all modules in one large code-generation step.
10. Start with Phase 1, then implement Phase 2 after Phase 1 is verified.
11. Before significant structural changes, explain the proposed changes and their impact.
12. Use type hints and clear naming.
13. Write meaningful docstrings where useful.
14. Add tests for each implemented feature.
15. Run pytest and Ruff after each implementation stage.
16. Fix errors before moving to the next phase.
17. Keep README.md updated with setup and execution instructions.
18. Keep `.env.example` updated without real secrets.
19. Use Alembic migrations for database schema changes.
20. Do not add unnecessary dependencies.
21. Avoid overengineering.
22. Do not implement LangGraph or multi-agent features until their development phase.
23. Do not silently change API contracts or database schemas.
24. Explain architectural decisions and trade-offs.
25. Maintain a professional, production-oriented codebase.

## Current Repository Context

The existing project is located at:

`~/Projects/agentic-ai-lab`

Current source structure:

```text
src/
└── agentic_ai_lab/
    ├── __init__.py
    └── main.py
```

Existing dependencies include:

- FastAPI
- OpenAI
- Pydantic
- python-dotenv
- LangGraph
- LangChain OpenAI
- Uvicorn
- pytest
- Ruff

The current Python project uses Python 3.12.

The repository already has a `.env` file. Never print or expose its contents.

## First Task

Do not immediately start generating the entire backend.

First:

1. Inspect the current repository.
2. Report the current architecture and existing implementation.
3. Compare the current implementation with the proposed target architecture.
4. Identify missing components.
5. Propose a safe Phase 1 implementation plan.
6. Identify dependencies that need to be added, changed, or removed.
7. Wait for approval before performing major structural changes.

The final goal is a clean, reliable, maintainable Japan Buddy backend that can support a professional AI-powered Japanese learning platform and future Agentic AI capabilities.