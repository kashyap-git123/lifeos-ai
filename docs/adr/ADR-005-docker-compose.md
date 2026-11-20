# ADR-005: Docker Compose for Local Deployment

## Status
Accepted

## Context
LifeOS AI contains multiple application components:

- Next.js frontend.
- Java Spring Boot backend.
- Python FastAPI service.
- PostgreSQL with pgvector.
- Nginx reverse proxy.

Managing these components manually would make development and testing more difficult.

The project must avoid paid hosting and infrastructure.

## Decision
Use Docker and Docker Compose to package and run the application components locally.

Ollama will initially run directly on the Windows host rather than inside Docker.

## Alternatives Considered
1. Manual installation and execution of every component.
2. Docker Compose.
3. Kubernetes from the beginning.
4. Paid cloud infrastructure.

## Consequences

### Benefits
- Repeatable local environment.
- Consistent service configuration.
- Easier startup and shutdown.
- Persistent database and file volumes.
- No requirement for paid hosting.

### Trade-offs
- Docker consumes system resources.
- Container networking requires configuration.
- Local execution depends on the host computer.
- Public demo availability is not guaranteed.

## Implementation
- Docker Desktop with WSL2.
- Dockerfiles for application components.
- Docker Compose configuration.
- Persistent PostgreSQL and file-storage volumes.
- Internal Docker networking.
- Nginx reverse proxy.
- Cloudflare Quick Tunnel for optional temporary public demonstrations.

## Resource Considerations
The development environment has limited memory resources.

Run only the services required for the current development task. Avoid starting unnecessary monitoring systems, large models, and additional infrastructure simultaneously.

## Review Conditions
Consider Kubernetes and advanced deployment infrastructure only after the application works reliably through Docker Compose.

Docker Compose is the initial local deployment solution, not a claim of production high availability.