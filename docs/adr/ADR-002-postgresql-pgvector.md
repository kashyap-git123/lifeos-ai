# ADR-002: PostgreSQL with pgvector

## Status
Accepted

## Context
LifeOS AI needs relational storage for users, roles, tasks, documents, conversations, and other application data.

Future AI capabilities also require vector embeddings for semantic search and Retrieval-Augmented Generation (RAG).

Maintaining separate relational and vector databases initially would add operational complexity.

## Decision
Use PostgreSQL as the primary database and pgvector as the extension for vector storage and similarity search.

## Alternatives Considered
1. PostgreSQL without vector support.
2. PostgreSQL with pgvector.
3. Separate relational and vector databases.
4. Dedicated external vector database.

## Consequences

### Benefits
- Relational and vector data can be managed in one database.
- Supports standard SQL queries and relationships.
- Reduces infrastructure complexity.
- Suitable for the initial application and RAG implementation.

### Trade-offs
- Vector performance must be evaluated as data grows.
- Embedding dimensions and indexing strategies require careful design.
- Database resource usage must be monitored.

## Implementation
- PostgreSQL running locally through Docker.
- pgvector extension enabled when vector functionality is introduced.
- Database migrations will manage schema changes.
- User-level access restrictions must apply to document and embedding retrieval.

## Review Conditions
Evaluate dedicated vector infrastructure only if measured workload or scaling requirements justify it.