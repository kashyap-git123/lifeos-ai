# LifeOS AI — Deployment Architecture Diagram

## 1. Purpose

This document describes where the LifeOS AI application components will run and how they communicate in the initial local deployment.

The deployment will use Docker Desktop and Docker Compose on Windows 11 with WSL2.

The architecture is designed for local development and demonstration without additional hosting or subscription costs.

## 2. Deployment Architecture

```mermaid
flowchart TB
    USER["User Browser"]

    subgraph WINDOWS["Windows 11 Development Machine"]

        subgraph DOCKER["Docker Desktop - Docker Compose"]

            NGINX["Nginx Reverse Proxy<br/>Port 80"]

            subgraph APP["Application Containers"]
                FRONTEND["Next.js Frontend"]
                JAVA["Spring Boot Backend"]
                PYTHON["FastAPI AI Service"]
            end

            DB[("PostgreSQL + pgvector<br/>Database Container")]

            FILES[("Persistent File Storage<br/>Docker Volume")]

            DBVOL[("Persistent Database Volume")]

            NGINX --> FRONTEND
            NGINX --> JAVA

            JAVA --> PYTHON
            JAVA --> DB
            PYTHON --> DB

            JAVA --> FILES
            DB --> DBVOL
        end

        subgraph HOST["Windows Host Runtime"]
            OLLAMA["Ollama Local LLM Runtime"]
            MODELS[("Local Model Files")]
            OLLAMA --> MODELS
        end

        PYTHON -->|"HTTP API through host gateway"| OLLAMA
    end

    USER -->|"HTTP - localhost:80"| NGINX
```

## 3. Deployment Components

### 3.1 Windows 11 Host

The development machine provides:
- Operating system.
- Docker Desktop.
- WSL2 integration.
- Ollama local runtime.
- Project source code.
- Persistent local data.

### 3.2 Docker Desktop

Docker Desktop runs the application containers through its Docker Engine.

Docker Compose will manage:
- Container startup.
- Service networking.
- Environment configuration.
- Persistent volumes.
- Application dependencies.

### 3.3 Nginx Reverse Proxy

Responsibilities:
- Receive browser requests.
- Route frontend requests to Next.js.
- Route API requests to Spring Boot.
- Provide a single local application entry point.

The planned local entry point is:

`http://localhost`

### 3.4 Next.js Frontend Container

Responsibilities:
- Serve the LifeOS AI interface.
- Display the dashboard.
- Communicate with the Java backend.
- Present task and AI results.

### 3.5 Spring Boot Backend Container

Responsibilities:
- Handle business APIs.
- Authenticate users.
- Enforce authorization.
- Manage tasks and application data.
- Communicate with FastAPI.
- Manage document metadata and file operations.

### 3.6 FastAPI AI Service Container

Responsibilities:
- Process AI requests.
- Communicate with Ollama.
- Execute AI workflows.
- Implement RAG and memory capabilities.
- Perform AI processing and model operations.

### 3.7 PostgreSQL Container

Responsibilities:
- Store application records.
- Store user and task information.
- Store document metadata.
- Store conversations and memories.
- Store vector embeddings using pgvector.

### 3.8 Persistent Volumes

Persistent volumes ensure that important data remains available when containers are stopped or recreated.

Initial storage requirements:
- PostgreSQL data volume.
- Uploaded document storage volume.
- Local model storage managed by Ollama.

## 4. Network Communication

| Source | Destination | Communication |
|---|---|---|
| Browser | Nginx | HTTP |
| Nginx | Next.js | Internal HTTP |
| Nginx | Spring Boot | Internal HTTP |
| Spring Boot | FastAPI | Internal HTTP |
| Spring Boot | PostgreSQL | PostgreSQL protocol |
| FastAPI | PostgreSQL | PostgreSQL protocol |
| FastAPI | Ollama | HTTP API |
| Spring Boot | File Storage | Local file I/O |

Only the required application entry point should be exposed to the browser.

PostgreSQL and FastAPI should not be exposed publicly.

The database port may be mapped to localhost during development if needed, but should not be exposed to the public internet.

## 5. Ollama Deployment Decision

Ollama will initially run directly on the Windows host.

Reasons:
- Keeps the local model runtime separate from application containers.
- Allows Docker containers to access the local model service.
- Avoids unnecessary complexity in model deployment.

The FastAPI container can reach a host service using:

`host.docker.internal`

The exact Ollama endpoint and connectivity configuration will be verified during Phase 8.

## 6. Resource Management

The local environment must be managed carefully.

Engineering rules:
- Avoid running every resource-intensive service simultaneously.
- Use one local language model at a time.
- Prefer smaller quantized models.
- Run embeddings on CPU initially.
- Start monitoring components only when required.
- Keep database and application data in persistent volumes.
- Avoid unnecessary Kubernetes deployment on the development machine.

## 7. Security Considerations

1. Only Nginx should be the normal public application entry point.
2. PostgreSQL should remain on a private Docker network.
3. FastAPI should accept trusted requests from the Java backend.
4. Ollama should remain a local runtime and should not be publicly exposed.
5. Secrets should be supplied through environment configuration.
6. Persistent volumes should not be committed to Git.
7. Public demo access should be temporary and explicitly controlled.

## 8. Deployment Scope

Initial deployment:

- Windows 11.
- Docker Desktop with WSL2.
- Docker Compose.
- Nginx.
- Next.js.
- Spring Boot.
- FastAPI.
- PostgreSQL with pgvector.
- Local Ollama runtime.

Later deployment experiments may include:
- Cloudflare Quick Tunnel.
- Monitoring and observability.
- Container health checks.
- CI/CD.
- Kubernetes fundamentals.
- Microservices extraction.

These later capabilities are not prerequisites for the initial local deployment.

## 9. Important Architecture Note

This diagram represents the planned logical deployment.

The actual Docker Compose configuration, ports, health checks, networks and volume definitions will be implemented during the deployment phase.

The local deployment is intended for development and demonstration, not guaranteed 24/7 production availability.

## 10. Phase 3.5 Acceptance Checklist

- [ ] Understand the difference between component and deployment diagrams.
- [ ] Identify the Windows host.
- [ ] Identify Docker application containers.
- [ ] Identify persistent data volumes.
- [ ] Understand Nginx routing.
- [ ] Understand Java-to-Python communication.
- [ ] Understand container-to-host Ollama communication.
- [ ] Save as `docs/architecture/deployment-diagram.md`.
- [ ] Verify Mermaid rendering.