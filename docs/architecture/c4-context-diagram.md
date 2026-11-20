# LifeOS AI — C4 System Context Diagram

## 1. Purpose

This diagram presents LifeOS AI from an external perspective. It shows the primary user, the LifeOS AI software system, and its external dependencies.

It deliberately does not show internal Java modules, Python components, or frontend implementation details. Those belong in lower-level architecture diagrams.

## 2. System Context Diagram

```mermaid
C4Context
    title LifeOS AI - System Context Diagram

    Person(user, "LifeOS AI User", "Uses LifeOS AI to manage tasks, documents, knowledge and productivity.")

    System(lifeos, "LifeOS AI", "Personal AI operating system for intelligent planning, knowledge management and productivity assistance.")

    System_Ext(postgres, "PostgreSQL + pgvector", "Stores application records and vector embeddings.")
    System_Ext(ollama, "Ollama", "Runs local language models for AI-powered functionality.")
    System_Ext(storage, "Local File Storage", "Stores uploaded documents and related files.")

    Rel(user, lifeos, "Uses through a web browser")
    Rel(lifeos, postgres, "Reads and writes application data and embeddings")
    Rel(lifeos, ollama, "Sends prompts and receives generated responses")
    Rel(lifeos, storage, "Stores and retrieves uploaded files")
```

## 3. Actors and Systems

| Element | Type | Responsibility |
|---|---|---|
| LifeOS AI User | Person | Uses the application |
| LifeOS AI | Software System | Provides personal productivity and AI capabilities |
| PostgreSQL + pgvector | External dependency | Stores relational records and vector embeddings |
| Ollama | External dependency | Runs local LLMs |
| Local File Storage | External dependency | Stores uploaded documents |

## 4. Relationship Explanation

1. The user interacts with LifeOS AI through a web browser.
2. LifeOS AI reads and writes application information in PostgreSQL.
3. LifeOS AI sends AI prompts to Ollama and receives generated responses.
4. LifeOS AI stores and retrieves uploaded files using local file storage.

## 5. Architecture Boundary

LifeOS AI is treated as one software system in this diagram.

Its internal implementation will consist of:
- Next.js frontend
- Java Spring Boot backend
- Python FastAPI AI service

These internal components will be explained in the C4 Container Diagram.

## 6. Important Design Notes

- Ollama is intended to run locally.
- PostgreSQL and pgvector are intended to run using local infrastructure.
- File storage will initially use a local directory or Docker volume.
- The Java backend remains responsible for core authentication and authorization.
- The diagram represents the planned architecture, not an already deployed system.

## 7. Phase 3.2 Acceptance Checklist

- [ ] Understand the purpose of a C4 Context Diagram.
- [ ] Identify the primary user.
- [ ] Identify the LifeOS AI software system.
- [ ] Identify external dependencies.
- [ ] Create the Mermaid diagram.
- [ ] Save this document as `docs/architecture/c4-context-diagram.md`.
- [ ] Verify the diagram renders correctly.Test-Path .\docs\architecture\c4-context-diagram.md