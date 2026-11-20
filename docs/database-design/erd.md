# LifeOS AI — Database Entity Relationship Design

## 1. Purpose

This document defines the planned database structure for LifeOS AI.

The database uses PostgreSQL. The architecture will later use the pgvector extension to store and search AI embeddings.

The schema will be implemented incrementally. The first implementation focuses on users, roles, and tasks. Other entities will be introduced when their corresponding application features are developed.

## 2. Database Design Principles

1. Use relational tables for structured application data.
2. Give each table a primary key.
3. Use foreign keys to maintain relationships.
4. Store timestamps for important records.
5. Enforce user-level data isolation.
6. Avoid storing passwords in plain text.
7. Store password hashes only.
8. Use indexes for frequently searched fields.
9. Use pgvector for future embedding storage.
10. Introduce advanced entities only when required by their feature.

## 3. Entity Overview

| Entity | Purpose | Implementation |
|---|---|---|
| users | User account details | Initial |
| roles | Available application roles | Initial |
| user_roles | Maps users to roles | Initial |
| tasks | User tasks and deadlines | Initial |
| documents | Uploaded document metadata | Future |
| document_chunks | Extracted document text chunks | Future |
| embeddings | Vector representations | Future |
| conversations | Conversation records | Future |
| messages | Individual conversation messages | Future |
| memories | Stored personal memories | Future |
| agent_runs | AI agent execution history | Future |
| automation_jobs | Automation definitions | Future |
| audit_logs | Security and activity records | Future |

## 4. Initial ER Diagram

```mermaid
erDiagram
    USERS ||--o{ USER_ROLES : has
    ROLES ||--o{ USER_ROLES : assigned_to
    USERS ||--o{ TASKS : creates

    USERS {
        bigint id PK
        varchar email UK
        varchar password_hash
        varchar full_name
        boolean enabled
        timestamp created_at
        timestamp updated_at
    }

    ROLES {
        bigint id PK
        varchar name UK
        varchar description
    }

    USER_ROLES {
        bigint user_id PK, FK
        bigint role_id PK, FK
    }

    TASKS {
        bigint id PK
        bigint user_id FK
        varchar title
        text description
        varchar status
        varchar priority
        timestamp due_at
        timestamp completed_at
        timestamp created_at
        timestamp updated_at
    }
```

## 5. Initial Entity Definitions

### 5.1 USERS

Stores registered user account information.

| Column | Type | Constraint | Description |
|---|---|---|---|
| id | BIGINT | Primary Key | Unique user identifier |
| email | VARCHAR(255) | Unique, Not Null | User email |
| password_hash | VARCHAR(255) | Not Null | Secure password hash |
| full_name | VARCHAR(150) | Not Null | User's display name |
| enabled | BOOLEAN | Not Null | Account enabled status |
| created_at | TIMESTAMP WITH TIME ZONE | Not Null | Creation timestamp |
| updated_at | TIMESTAMP WITH TIME ZONE | Not Null | Last update timestamp |

### 5.2 ROLES

Stores available application roles.

| Column | Type | Constraint | Description |
|---|---|---|---|
| id | BIGINT | Primary Key | Unique role identifier |
| name | VARCHAR(50) | Unique, Not Null | Role name |
| description | VARCHAR(255) | Optional | Role description |

Initial role examples:
- USER
- ADMIN

### 5.3 USER_ROLES

Connects users and roles.

A user can have multiple roles, and a role can belong to multiple users.

| Column | Type | Constraint | Description |
|---|---|---|---|
| user_id | BIGINT | PK, FK | References users.id |
| role_id | BIGINT | PK, FK | References roles.id |

The combination of user_id and role_id is the composite primary key.

### 5.4 TASKS

Stores tasks created by users.

| Column | Type | Constraint | Description |
|---|---|---|---|
| id | BIGINT | Primary Key | Unique task identifier |
| user_id | BIGINT | Foreign Key, Not Null | Task owner |
| title | VARCHAR(255) | Not Null | Task title |
| description | TEXT | Optional | Task details |
| status | VARCHAR(30) | Not Null | Current task status |
| priority | VARCHAR(30) | Not Null | Task priority |
| due_at | TIMESTAMP WITH TIME ZONE | Optional | Task deadline |
| completed_at | TIMESTAMP WITH TIME ZONE | Optional | Completion timestamp |
| created_at | TIMESTAMP WITH TIME ZONE | Not Null | Creation timestamp |
| updated_at | TIMESTAMP WITH TIME ZONE | Not Null | Last update timestamp |

Initial task statuses:
- TODO
- IN_PROGRESS
- COMPLETED
- CANCELLED

Initial priorities:
- LOW
- MEDIUM
- HIGH
- URGENT

## 6. Relationships and Cardinality

### Users and Roles

- One user can have multiple roles.
- One role can be assigned to multiple users.
- USER_ROLES implements this many-to-many relationship.

### Users and Tasks

- One user can create multiple tasks.
- Each task belongs to exactly one user.
- A task cannot exist without an owner.

## 7. Future Database Extensions

These entities will be designed in detail when their respective features are implemented.

### Knowledge Brain

- documents: uploaded document metadata.
- document_chunks: extracted text chunks belonging to documents.
- embeddings: vector representations of text chunks.

### AI Conversations and Memory

- conversations: conversation records owned by users.
- messages: messages belonging to conversations.
- memories: stored personal memories owned by users.

### Agents and Automation

- agent_runs: records of AI agent executions.
- automation_jobs: user-configured automation definitions.

### Security and Auditing

- audit_logs: records important security and application activities.

Every user-owned entity must have a clear ownership relationship. Document retrieval and AI memory retrieval must enforce authenticated user permissions.

## 8. Data Security Rules

1. Passwords must never be stored in plain text.
2. Email addresses must be unique.
3. Every task must reference a valid user.
4. Users must only access their own tasks.
5. Future documents and memories must enforce ownership.
6. AI services must receive trusted user context from the Java backend.
7. Never trust a user ID supplied directly by the frontend as proof of authorization.

## 9. Indexing Strategy

Initial indexes to consider:

- Unique index on users.email.
- Index on tasks.user_id.
- Index on tasks.status.
- Index on tasks.due_at.

Additional indexes will be introduced based on actual query patterns.

## 10. Database Implementation Strategy

The database will be implemented using PostgreSQL and managed through database migration scripts.

Initial implementation:
1. Create users table.
2. Create roles table.
3. Create user_roles table.
4. Create tasks table.
5. Add primary and foreign key constraints.
6. Add unique constraints and indexes.
7. Verify relationships using SQL queries.

Future implementation:
- Add document and vector tables.
- Add conversation and memory tables.
- Add agent and automation tables.
- Add audit logging.

## 11. Design Status

- [x] Initial entities identified.
- [x] Initial relationships defined.
- [x] Initial ER diagram documented.
- [x] Future entities identified.
- [ ] SQL schema implementation.
- [ ] Database migration scripts.
- [ ] Database integration tests.

**Note:** This document describes the logical database design. Actual SQL table creation will happen during the backend and database implementation phases.