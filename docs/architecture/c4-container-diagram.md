# LifeOS AI — C4 Container Diagram

## 1. Purpose

The C4 Container Diagram opens the LifeOS AI software system and shows its major applications, services, data stores, and communication paths.

A C4 container represents an independently deployable application or data store. It does not necessarily mean a Docker container.

## 2. Container Architecture Diagram

```mermaid
C4Container
    title LifeOS AI - C4 Container Diagram

    Person(user, "LifeOS AI User", "Uses LifeOS AI through a web browser.")

    System_Boundary(lifeos, "LifeOS AI System") {

        Container(web, "Web Frontend", "Next.js, React, TypeScript", "Provides the user interface and communicates with the Java backend.")

        Container(api, "Core Backend", "Java 21, Spring Boot", "Manages authentication, authorization, tasks, user data and business rules.")

        Container(ai, "AI Service", "Python, FastAPI", "Handles LLM integration, RAG, AI memory, agents and machine learning.")

        ContainerDb(db, "Application Database", "PostgreSQL + pgvector", "Stores users, tasks, documents metadata, conversations, memories and vector embeddings.")

        Container(llm, "Local LLM Runtime", "Ollama", "Runs local language models and generates AI responses.")

        Container(storage, "File Storage", "Local filesystem / Docker volume", "Stores uploaded documents and related files.")
    }

    Rel(user, web, "Uses", "HTTPS / Browser")
    Rel(web, api, "Sends API requests", "REST / JSON")
    Rel(api, ai, "Requests AI processing", "REST / JSON")
    Rel(api, db, "Reads and writes application data", "SQL")
    Rel(ai, db, "Stores and retrieves embeddings and AI data", "SQL / pgvector")
    Rel(ai, llm, "Sends prompts and receives responses", "HTTP API")
    Rel(api, storage, "Stores and retrieves uploaded files", "File I/O")
```

## 3. Container Responsibilities

### 3.1 Web Frontend

**Technology:** Next.js, React and TypeScript

Responsibilities:
- Display the LifeOS AI dashboard.
- Provide registration and login screens.
- Display tasks and task details.
- Accept natural-language task input.
- Display AI-generated suggestions.
- Communicate with the Java backend.

### 3.2 Core Backend

**Technology:** Java 21 and Spring Boot

Responsibilities:
- Handle user authentication.
- Enforce authorization.
- Manage users and tasks.
- Validate incoming requests.
- Apply application business rules.
- Manage document metadata.
- Communicate with the Python AI service.
- Persist application data.

### 3.3 AI Service

**Technology:** Python and FastAPI

Responsibilities:
- Integrate local language models.
- Process natural-language requests.
- Extract structured task information.
- Implement RAG pipelines.
- Implement AI memory.
- Implement AI agents.
- Perform machine learning operations.
- Evaluate AI outputs.

The AI service receives trusted user context from the Java backend. It must not blindly trust user identifiers supplied by the frontend.

### 3.4 Application Database

**Technology:** PostgreSQL and pgvector

Responsibilities:
- Store user information.
- Store tasks and deadlines.
- Store document metadata.
- Store conversations and messages.
- Store personal memories.
- Store document chunks and vector embeddings.

### 3.5 Local LLM Runtime

**Technology:** Ollama

Responsibilities:
- Load local language models.
- Accept prompts from the Python AI service.
- Generate model responses.
- Avoid mandatory dependence on paid external AI APIs.

### 3.6 File Storage

**Technology:** Local filesystem or Docker volume

Responsibilities:
- Store uploaded PDF files.
- Store uploaded DOCX files.
- Store uploaded TXT files.
- Provide file access to authorized application components.

## 4. Communication Flow

### Normal application request

1. User interacts with the Next.js frontend.
2. Frontend sends an HTTP request to Spring Boot.
3. Spring Boot authenticates and authorizes the request.
4. Spring Boot executes business logic.
5. Spring Boot reads or writes data in PostgreSQL.
6. Spring Boot returns the response to the frontend.

### AI-powered request

1. User submits a natural-language request.
2. Frontend sends the request to Spring Boot.
3. Spring Boot validates the authenticated user.
4. Spring Boot sends the AI request and trusted user context to FastAPI.
5. FastAPI processes the request.
6. FastAPI communicates with Ollama if model inference is required.
7. FastAPI returns structured output to Spring Boot.
8. Spring Boot validates and returns the result to the frontend.
9. User reviews and approves the suggested task.
10. Spring Boot saves the approved task in PostgreSQL.

## 5. Architecture and Security Rules

1. The frontend must not connect directly to PostgreSQL.
2. The frontend must not directly invoke privileged AI operations.
3. Spring Boot is the authority for application authentication and authorization.
4. FastAPI must only accept AI requests through an authenticated and trusted backend-to-backend boundary.
5. All database queries involving private data must enforce user-level isolation.
6. AI-generated task suggestions must not automatically become confirmed tasks without the required user approval.
7. Local LLM inference should be used for the zero-cost implementation.

## 6. Deployment Note

The containers and data stores will initially run locally using Docker Compose.

Ollama may run as a local runtime outside Docker if that is more practical for the available hardware.

The diagram represents logical architecture. Actual Docker deployment decisions will be documented during the deployment phase.

## 7. Phase 3.3 Acceptance Checklist

- [ ] Understand what a C4 container represents.
- [ ] Identify all major application containers.
- [ ] Document each container's responsibility.
- [ ] Show frontend-to-backend communication.
- [ ] Show backend-to-AI communication.
- [ ] Show database and LLM interactions.
- [ ] Document security boundaries.
- [ ] Save as `docs/architecture/c4-container-diagram.md`.
- [ ] Verify Mermaid rendering.