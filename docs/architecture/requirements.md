# LifeOS AI — Functional and Non-Functional Requirements

**Document:** System Requirements
**Version:** 1.0
**Phase:** 3.1 — System Architecture and Database Design
**Architecture direction:** Modular Monolith + Independent Python AI Service
**Cost constraint:** Zero additional software, API, hosting, or subscription costs

---

## 1. Purpose

This document defines the functional and non-functional requirements of LifeOS AI.

It will act as the foundation for:
- System architecture and component design
- Database design
- REST API design
- Application development
- Testing and validation

## 2. Product Scope

LifeOS AI is a personal AI operating system that helps users:
- Organize tasks and deadlines.
- Plan daily activities.
- Search and understand personal documents.
- Retain and retrieve useful personal context.
- Research information.
- Automate repetitive workflows with user approval.
- Understand productivity patterns.

The system will be implemented incrementally. Authentication, task management, and a basic AI planner are the initial working application objectives.

## 3. Functional Requirements

### 3.1 User and Authentication Management

| ID | Requirement | Priority |
|---|---|---|
| FR-001 | The system shall allow a user to register an account. | MVP |
| FR-002 | The system shall allow a registered user to log in. | MVP |
| FR-003 | The system shall securely store password hashes, not plaintext passwords. | MVP |
| FR-004 | The system shall authenticate requests to protected endpoints. | MVP |
| FR-005 | The system shall allow users to access and manage only their own private data. | MVP |
| FR-006 | The system shall support role-based authorization where required. | Later |

### 3.2 Task Management

| ID | Requirement | Priority |
|---|---|---|
| FR-007 | The user shall be able to create a task. | MVP |
| FR-008 | The user shall be able to view their tasks. | MVP |
| FR-009 | The user shall be able to update a task. | MVP |
| FR-010 | The user shall be able to delete a task. | MVP |
| FR-011 | The user shall be able to update task status. | MVP |
| FR-012 | A task shall support a title, description, priority, status and due date. | MVP |
| FR-013 | The user shall be able to filter and paginate tasks. | MVP |

### 3.3 Intelligent Daily Planner

| ID | Requirement | Priority |
|---|---|---|
| FR-014 | The user shall be able to submit a task request in natural language. | MVP |
| FR-015 | The AI service shall extract a task title and relevant task details. | MVP |
| FR-016 | The AI service shall suggest a deadline when one can be identified. | MVP |
| FR-017 | The AI service shall suggest task priority. | MVP |
| FR-018 | The system shall display AI-generated task suggestions before saving them. | MVP |
| FR-019 | The user shall be able to approve or edit suggestions before task creation. | MVP |
| FR-020 | The planner shall support daily and weekly summaries. | Later |
| FR-021 | The planner shall suggest schedules and rescheduling options. | Later |
| FR-022 | The system shall estimate task completion time. | Later |

### 3.4 Personal Knowledge Brain

| ID | Requirement | Priority |
|---|---|---|
| FR-023 | The user shall be able to upload PDF, DOCX and TXT documents. | Later |
| FR-024 | The system shall extract text from supported documents. | Later |
| FR-025 | The system shall split extracted text into chunks. | Later |
| FR-026 | The system shall generate and store document embeddings. | Later |
| FR-027 | The user shall be able to search documents using natural language. | Later |
| FR-028 | The user shall be able to ask questions about their documents. | Later |
| FR-029 | Answers shall include references to supporting document sources. | Later |
| FR-030 | The user shall not be able to retrieve another user's private documents. | Later |

### 3.5 Personal AI Memory

| ID | Requirement | Priority |
|---|---|---|
| FR-031 | The system shall store conversation history. | Later |
| FR-032 | The system shall identify useful user preferences from conversations. | Later |
| FR-033 | The system shall store short-term and long-term memories. | Later |
| FR-034 | The system shall retrieve relevant memories when needed. | Later |
| FR-035 | The user shall be able to inspect and delete stored memories. | Later |
| FR-036 | Memory retrieval shall enforce user-level isolation. | Later |

### 3.6 Research Assistant and Automation

| ID | Requirement | Priority |
|---|---|---|
| FR-037 | The research assistant shall break complex questions into smaller research tasks. | Later |
| FR-038 | The research assistant shall summarize gathered evidence. | Later |
| FR-039 | Research reports shall include references to their sources. | Later |
| FR-040 | The system shall convert meeting notes into suggested tasks. | Later |
| FR-041 | The system shall request user approval before executing sensitive actions. | Later |
| FR-042 | The system shall maintain AI agent execution history. | Later |

### 3.7 Productivity Analytics and AI Engineering Lab

| ID | Requirement | Priority |
|---|---|---|
| FR-043 | The system shall analyze task completion history. | Later |
| FR-044 | The system shall identify productivity patterns. | Later |
| FR-045 | The system shall support task delay and completion-time prediction experiments. | Later |
| FR-046 | The engineering lab shall support model comparison and benchmarking. | Later |
| FR-047 | The engineering lab shall support RAG and agent evaluation experiments. | Later |
| FR-048 | The system shall record relevant AI evaluation results. | Later |

## 4. Non-Functional Requirements

The following are proposed engineering requirements based on the project's security, architecture and zero-cost constraints. Numeric targets are initial project targets, not measured performance claims.

### 4.1 Security

| ID | Requirement |
|---|---|
| NFR-001 | Passwords must be securely hashed. |
| NFR-002 | Protected APIs must validate authentication. |
| NFR-003 | Every user-owned resource must be checked against the authenticated user. |
| NFR-004 | The Python AI service must receive trusted, validated user context from the Java backend. |
| NFR-005 | The system must validate uploaded file types and sizes. |
| NFR-006 | Secrets and credentials must not be committed to Git. |
| NFR-007 | Sensitive agent actions must require user approval. |
| NFR-008 | Important security and activity events should be auditable. |

### 4.2 Performance

| ID | Requirement |
|---|---|
| NFR-009 | Normal application APIs should target a response time below 1 second under local development conditions, excluding AI inference and large file processing. |
| NFR-010 | AI operations must expose processing status or useful error information when they take longer than normal API requests. |
| NFR-011 | Database queries should use appropriate indexes as the data model grows. |
| NFR-012 | Resource-intensive AI workloads should be controlled to support the available local hardware. |

### 4.3 Reliability and Data Integrity

| ID | Requirement |
|---|---|
| NFR-013 | The application must validate data before persisting it. |
| NFR-014 | Failed operations must return meaningful error responses. |
| NFR-015 | Task creation and updates must preserve data consistency. |
| NFR-016 | Persistent application data must support local backup and recovery procedures. |
| NFR-017 | The application should handle temporary AI service unavailability without corrupting core task data. |

### 4.4 Maintainability and Scalability

| ID | Requirement |
|---|---|
| NFR-018 | The Java backend must use clearly separated application modules and responsibilities. |
| NFR-019 | AI functionality must be isolated in the Python AI service. |
| NFR-020 | Java-to-Python communication must use documented REST contracts. |
| NFR-021 | The codebase must include automated tests for important behavior. |
| NFR-022 | The architecture should allow selected modules to be extracted into independent services later. |
| NFR-023 | API and database changes must be documented. |

### 4.5 Usability and Compatibility

| ID | Requirement |
|---|---|
| NFR-024 | The user interface should be responsive on desktop and mobile-sized screens. |
| NFR-025 | Important actions should provide clear success and error feedback. |
| NFR-026 | AI-generated suggestions must be distinguishable from user-confirmed data. |
| NFR-027 | The initial application should support modern browsers. |

### 4.6 Cost and Deployment Constraints

| ID | Requirement |
|---|---|
| NFR-028 | Required application functionality must not depend on paid AI APIs. |
| NFR-029 | The application must be developable and runnable using local infrastructure and free/open-source software. |
| NFR-030 | The initial multi-component environment must support Docker Compose. |
| NFR-031 | Optional external free-tier services must be assessed for limits and conditions before use. |
| NFR-032 | The project must not require paid hosting, a paid domain, or a paid subscription. |

## 5. Initial MVP Scope

The first usable version will focus on:

1. User registration and login.
2. Secure user-level data isolation.
3. Task creation, viewing, updating and deletion.
4. Task status, priority and due date.
5. Natural-language task interpretation.
6. AI task suggestions with user approval.
7. Basic responsive dashboard.

Document RAG, personal memory, agents, research, machine learning and advanced AI engineering experiments will be implemented in later phases.

## 6. Architecture Constraints

| ID | Constraint |
|---|---|
| AC-001 | Next.js and TypeScript will provide the frontend. |
| AC-002 | Java 21 and Spring Boot will provide the core backend. |
| AC-003 | The Java backend will initially use a modular monolith architecture. |
| AC-004 | Python and FastAPI will provide an independent AI service. |
| AC-005 | Java will be responsible for core authentication and authorization. |
| AC-006 | Java will communicate with Python using REST APIs initially. |
| AC-007 | PostgreSQL will store persistent application data. |
| AC-008 | PostgreSQL with pgvector will support vector storage and similarity search. |
| AC-009 | Local LLM inference will be preferred to avoid paid AI API dependencies. |
| AC-010 | Docker Compose will be used for initial local deployment. |

## 7. Acceptance Criteria for Phase 3.1

Phase 3.1 is complete when:

- [ ] Functional requirements have been documented.
- [ ] Non-functional requirements have been documented.
- [ ] MVP and later-phase scope are distinguishable.
- [ ] Architecture constraints are documented.
- [ ] Requirements document is saved in `docs/architecture/requirements.md`.
- [ ] The document is committed to GitHub.

## 8. Document Status

**Status:** Initial draft — ready for architecture design.

Requirements may be refined as the architecture, database schema and API contracts are developed.