# ADR-001: Modular Monolith with Separate AI Service

## Status
Accepted

## Context
LifeOS AI requires traditional application functionality and AI capabilities.

The Java backend will manage authentication, authorization, users, tasks, and business rules. The Python service will manage LLM integration, RAG, memory, agents, and machine learning.

Starting with many independent microservices would introduce unnecessary complexity.

## Decision
Use a modular monolith for the Java Spring Boot application and a separate Python FastAPI service for AI functionality.

The Java application will organize business functionality into modules with clear responsibilities.

The Python AI service will remain independently deployable.

## Alternatives Considered
1. Entire application in Java.
2. Entire application in Python.
3. Multiple independent microservices from the beginning.
4. Java modular monolith with a separate Python AI service.

## Consequences

### Benefits
- Clear separation of application and AI responsibilities.
- Java demonstrates enterprise backend engineering.
- Python provides access to the AI and ML ecosystem.
- Easier initial development than a large microservices architecture.
- Future services can be extracted when necessary.

### Trade-offs
- Two backend applications must be maintained.
- Communication between services requires additional handling.
- Both services need testing and deployment configuration.

## Implementation
- Java 21 and Spring Boot.
- Python and FastAPI.
- REST communication.
- Docker Compose for local execution.

## Review Conditions
Reconsider service boundaries when application complexity, scaling requirements, or independent deployment needs justify it.