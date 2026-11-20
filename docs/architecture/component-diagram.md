# LifeOS AI — Component Architecture Diagram

## 1. Purpose

This document describes the internal logical components of the Java Spring Boot backend and Python FastAPI AI service.

The purpose is to separate responsibilities, improve maintainability, and define how internal components communicate.

The components shown here are logical modules. They do not represent separate microservices.

## 2. Overall Component Diagram

```mermaid
flowchart TB
    UI[Next.js Frontend]

    subgraph JAVA["Java Spring Boot — Core Backend"]
        API[REST API Controllers]

        AUTH[Authentication and Authorization]
        USER[User Management]
        TASK[Task Management]
        DOC[Document Management]
        CHAT[Conversation Management]

        AICLIENT[AI Service Client]

        TASKCTRL[Task Controller]
        TASKSERVICE[Task Service]
        TASKVALID[Task Validation]
        TASKREPO[Task Repository]

        API --> AUTH
        API --> USER
        API --> TASKCTRL
        API --> DOC
        API --> CHAT

        TASKCTRL --> TASKVALID
        TASKCTRL --> TASKSERVICE
        TASKSERVICE --> TASKREPO
        TASKSERVICE --> AICLIENT
    end

    subgraph PYTHON["Python FastAPI — AI Service"]
        AIR[AI API Router]
        ORCH[AI Orchestrator]

        LLM[LLM Adapter]
        RAG[RAG Pipeline]
        MEMORY[Memory Service]
        AGENT[Agent Service]
        ML[Machine Learning Service]
        EMBED[Embedding Service]

        AIR --> ORCH
        ORCH --> LLM
        ORCH --> RAG
        ORCH --> MEMORY
        ORCH --> AGENT
        ORCH --> ML

        RAG --> EMBED
        MEMORY --> EMBED
    end

    DB[(PostgreSQL + pgvector)]
    OLLAMA[Ollama Local Runtime]
    FS[Local File Storage]

    UI --> API
    AICLIENT --> AIR

    TASKREPO --> DB
    AUTH --> DB
    USER --> DB
    DOC --> DB
    CHAT --> DB

    DOC --> FS

    LLM --> OLLAMA
    RAG --> DB
    MEMORY --> DB
    EMBED --> DB
```

## 3. Java Backend Component Responsibilities

### 3.1 REST API Controllers

Responsibilities:
- Receive frontend HTTP requests.
- Validate request structure.
- Invoke application services.
- Return appropriate HTTP responses.

Controllers should not contain complex business logic.

### 3.2 Authentication and Authorization

Responsibilities:
- Authenticate users.
- Validate access credentials.
- Enforce permissions.
- Establish trusted user context.
- Protect private resources.

### 3.3 User Management

Responsibilities:
- Manage user profiles.
- Retrieve user information.
- Update account details.
- Apply user-specific business rules.

### 3.4 Task Management

Responsibilities:
- Create tasks.
- Retrieve tasks.
- Update task details.
- Delete tasks.
- Update task status.
- Filter and paginate tasks.

### 3.5 Document Management

Responsibilities:
- Accept document upload requests.
- Validate supported file types.
- Store document metadata.
- Coordinate local file storage.
- Enforce document ownership.

### 3.6 Conversation Management

Responsibilities:
- Create conversations.
- Store conversation metadata.
- Retrieve conversation history.
- Associate conversations with users.

### 3.7 AI Service Client

Responsibilities:
- Communicate with Python FastAPI.
- Send validated AI requests.
- Handle service communication errors.
- Process structured AI responses.

### 3.8 Task Controller, Service, Validation and Repository

These components illustrate the internal structure of the task module.

| Component | Responsibility |
|---|---|
| Task Controller | Receives task API requests |
| Task Service | Contains task business logic |
| Task Validation | Validates incoming task data |
| Task Repository | Reads and writes task records |

## 4. Python AI Service Component Responsibilities

### 4.1 AI API Router

Responsibilities:
- Expose AI-related endpoints.
- Validate incoming request schemas.
- Route requests to the AI orchestrator.

### 4.2 AI Orchestrator

Responsibilities:
- Coordinate AI workflows.
- Select appropriate AI capabilities.
- Manage the execution sequence.
- Combine results from AI components.

### 4.3 LLM Adapter

Responsibilities:
- Communicate with Ollama.
- Prepare model requests.
- Receive generated responses.
- Normalize model output.

### 4.4 RAG Pipeline

Responsibilities:
- Process document retrieval requests.
- Retrieve relevant document chunks.
- Prepare context for LLM prompts.
- Support source references in generated answers.

### 4.5 Memory Service

Responsibilities:
- Store useful memories.
- Retrieve relevant memories.
- Manage memory categories.
- Support memory updates and deletion.

### 4.6 Agent Service

Responsibilities:
- Coordinate AI agent workflows.
- Execute permitted tools.
- Maintain execution state.
- Support human approval workflows.

### 4.7 Machine Learning Service

Responsibilities:
- Prepare productivity data.
- Perform prediction operations.
- Estimate task completion time.
- Identify productivity patterns.

### 4.8 Embedding Service

Responsibilities:
- Convert text into vector embeddings.
- Support document semantic search.
- Support semantic memory retrieval.

## 5. Important Communication Boundaries

1. The frontend communicates with Java Spring Boot.
2. Java communicates with Python FastAPI through REST APIs.
3. Java owns core authentication and authorization.
4. Python receives trusted user context from Java.
5. Private data retrieval must enforce user-level isolation.
6. AI-generated suggestions must be validated before becoming application records.
7. The LLM adapter communicates with Ollama.
8. Database access must follow clear ownership and authorization rules.

## 6. Architectural Design Principles

- Keep controllers thin.
- Put business logic in services.
- Keep persistence logic in repositories.
- Separate AI orchestration from model communication.
- Avoid unnecessary direct dependencies between components.
- Define clear request and response contracts.
- Keep the architecture modular so selected components can be extracted into services later.

## 7. Implementation Note

The diagram is a logical target architecture, not a claim that all components have already been implemented.

During implementation, some logical components may initially be combined into fewer classes or modules. We will introduce additional separation when it provides a practical benefit.

The initial implementation remains a Java modular monolith plus an independent Python AI service.

## 8. Phase 3.4 Acceptance Checklist

- [ ] Understand logical components.
- [ ] Identify Java backend components.
- [ ] Identify Python AI service components.
- [ ] Understand controller, service, validation and repository responsibilities.
- [ ] Understand the AI orchestrator and its components.
- [ ] Understand communication boundaries.
- [ ] Save as `docs/architecture/component-diagram.md`.
- [ ] Verify the Mermaid diagram renders correctly.