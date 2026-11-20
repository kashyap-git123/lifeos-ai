# LifeOS AI — REST API Contracts

## 1. Purpose

This document defines how the LifeOS AI frontend, Java backend, and Python AI service communicate.

The API contract establishes:
- Endpoint URLs.
- HTTP methods.
- Request formats.
- Response formats.
- Validation rules.
- HTTP status codes.
- Authentication and authorization requirements.

The Java Spring Boot backend is the main application API. The Python FastAPI service provides internal AI capabilities.

## 2. API Architecture

```mermaid
flowchart TD
    U[User] --> FE[Next.js Frontend]
    FE -->|REST API| JAVA[Spring Boot Backend]

    JAVA --> AUTH[Authentication Module]
    JAVA --> TASK[Task Management Module]
    JAVA --> AI[AI Service Client]

    AI -->|Internal REST API| PY[Python FastAPI Service]

    JAVA --> DB[(PostgreSQL)]
    PY --> LLM[Ollama Local LLM]
```

### Responsibilities

| Component | Responsibility |
|---|---|
| Next.js | Sends requests and displays responses |
| Spring Boot | Authentication, authorization, validation, and business logic |
| FastAPI | AI interpretation and other AI operations |
| PostgreSQL | Persistent application data |
| Ollama | Local language model inference |

The frontend communicates with Java. It must not directly call internal Python endpoints.

## 3. API Conventions

### 3.1 Base URLs

| Service | Base URL |
|---|---|
| Java backend | `/api/v1` |
| Python internal service | `/internal/v1` |

During local development, the Java backend will use its configured internal address to communicate with FastAPI.

### 3.2 HTTP Methods

| Method | Purpose |
|---|---|
| GET | Retrieve data |
| POST | Create a resource or execute an operation |
| PUT | Replace a resource |
| PATCH | Partially update a resource |
| DELETE | Delete a resource |

### 3.3 Authentication

Protected Java API endpoints require:

```http
Authorization: Bearer <access_token>
```

Registration and login are public endpoints.

The Java backend validates the access token and determines the authenticated user.

The frontend must never be trusted to provide the identity of the authenticated user.

### 3.4 Common Response Format

Successful response example:

```json
{
  "success": true,
  "message": "Request completed successfully",
  "data": {
    "id": 101
  },
  "timestamp": "2026-11-20T10:30:00Z"
}
```

Error response example:

```json
{
  "success": false,
  "message": "Validation failed",
  "errors": [
    {
      "field": "email",
      "message": "Email format is invalid"
    }
  ],
  "timestamp": "2026-11-20T10:30:00Z"
}
```

The `data` field contains the endpoint-specific response.

### 3.5 Date and Time Format

Use ISO 8601 timestamps with timezone information.

Example:

```text
2026-11-20T10:30:00Z
```

The backend stores timestamps consistently using PostgreSQL `TIMESTAMP WITH TIME ZONE`.

## 4. Authentication APIs

### 4.1 Register User

**Endpoint**

```http
POST /api/v1/auth/register
```

Authentication: Not required.

Request:

```json
{
  "fullName": "John Doe",
  "email": "john@example.com",
  "password": "ExamplePassword123!"
}
```

Successful response — `201 Created`:

```json
{
  "success": true,
  "message": "Registration successful",
  "data": {
    "id": 101,
    "fullName": "John Doe",
    "email": "john@example.com"
  },
  "timestamp": "2026-11-20T10:30:00Z"
}
```

Validation:
- Full name is required.
- Email must be valid.
- Email must be unique.
- Password must satisfy the configured password policy.
- Password must be securely hashed before storage.

### 4.2 Login User

**Endpoint**

```http
POST /api/v1/auth/login
```

Authentication: Not required.

Request:

```json
{
  "email": "john@example.com",
  "password": "ExamplePassword123!"
}
```

Successful response — `200 OK`:

```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "accessToken": "<jwt-access-token>",
    "tokenType": "Bearer",
    "expiresIn": 900,
    "user": {
      "id": 101,
      "fullName": "John Doe",
      "email": "john@example.com",
      "roles": ["USER"]
    }
  },
  "timestamp": "2026-11-20T10:30:00Z"
}
```

`expiresIn` is the token lifetime in seconds. The example uses 900 seconds; the actual value will be configured in the backend.

Security:
- Never return the password or password hash.
- Return a generic authentication failure message.
- Never log passwords or access tokens.

### 4.3 Get Current User

**Endpoint**

```http
GET /api/v1/users/me
```

Authentication: Required.

Successful response — `200 OK`:

```json
{
  "success": true,
  "message": "User profile retrieved",
  "data": {
    "id": 101,
    "fullName": "John Doe",
    "email": "john@example.com",
    "roles": ["USER"]
  },
  "timestamp": "2026-11-20T10:30:00Z"
}
```

The user ID comes from the authenticated identity, not from a frontend-supplied ID.

## 5. Task Management APIs

All task endpoints require authentication.

### 5.1 Create Task

**Endpoint**

```http
POST /api/v1/tasks
```

Request:

```json
{
  "title": "Complete Spring Boot assignment",
  "description": "Finish the REST API assignment",
  "priority": "HIGH",
  "dueAt": "2026-11-25T18:00:00Z"
}
```

The backend obtains the task owner from the authenticated user.

Successful response — `201 Created`:

```json
{
  "success": true,
  "message": "Task created successfully",
  "data": {
    "id": 501,
    "title": "Complete Spring Boot assignment",
    "description": "Finish the REST API assignment",
    "status": "TODO",
    "priority": "HIGH",
    "dueAt": "2026-11-25T18:00:00Z",
    "completedAt": null,
    "createdAt": "2026-11-20T10:30:00Z",
    "updatedAt": "2026-11-20T10:30:00Z"
  },
  "timestamp": "2026-11-20T10:30:00Z"
}
```

### 5.2 Get All Tasks

**Endpoint**

```http
GET /api/v1/tasks
```

Optional query parameters:

| Parameter | Example | Purpose |
|---|---|---|
| page | 0 | Page number |
| size | 10 | Page size |
| status | TODO | Filter by status |
| priority | HIGH | Filter by priority |
| sortBy | dueAt | Sort field |
| direction | ASC | Sort direction |

Example:

```http
GET /api/v1/tasks?page=0&size=10&status=TODO
```

Successful response — `200 OK`:

```json
{
  "success": true,
  "message": "Tasks retrieved successfully",
  "data": {
    "content": [
      {
        "id": 501,
        "title": "Complete Spring Boot assignment",
        "status": "TODO",
        "priority": "HIGH",
        "dueAt": "2026-11-25T18:00:00Z"
      }
    ],
    "page": 0,
    "size": 10,
    "totalElements": 1,
    "totalPages": 1
  },
  "timestamp": "2026-11-20T10:30:00Z"
}
```

Only tasks belonging to the authenticated user may be returned.

### 5.3 Get Task by ID

**Endpoint**

```http
GET /api/v1/tasks/{taskId}
```

Example:

```http
GET /api/v1/tasks/501
```

Successful response — `200 OK`.

The response contains the requested task.

If the task does not exist or belongs to another user, return `404 Not Found`.

### 5.4 Update Task

**Endpoint**

```http
PUT /api/v1/tasks/{taskId}
```

Request:

```json
{
  "title": "Complete advanced Spring Boot assignment",
  "description": "Finish API and testing",
  "priority": "URGENT",
  "dueAt": "2026-11-26T18:00:00Z",
  "status": "IN_PROGRESS"
}
```

Successful response — `200 OK`.

The backend must verify task ownership before updating it.

### 5.5 Partially Update Task

**Endpoint**

```http
PATCH /api/v1/tasks/{taskId}
```

Request:

```json
{
  "status": "COMPLETED"
}
```

Successful response — `200 OK`.

When a task is marked completed, the backend records `completedAt`.

### 5.6 Delete Task

**Endpoint**

```http
DELETE /api/v1/tasks/{taskId}
```

Successful response:

```http
204 No Content
```

The backend must verify ownership before deleting the task.

## 6. AI Task Interpretation API

This API allows users to describe tasks in natural language.

The Java backend coordinates the request and communicates with the Python AI service.

### 6.1 Public Java Endpoint

**Endpoint**

```http
POST /api/v1/ai/task-interpretations
```

Authentication: Required.

Request:

```json
{
  "text": "Remind me to finish my Spring Boot assignment by Friday and make it high priority"
}
```

Java backend responsibilities:
1. Validate the authenticated user.
2. Validate the input text.
3. Send the request to the Python AI service.
4. Validate the AI response.
5. Return task suggestions to the frontend.
6. Do not automatically create a task.

Successful response — `200 OK`:

```json
{
  "success": true,
  "message": "Task interpretation completed",
  "data": {
    "suggestions": [
      {
        "title": "Finish my Spring Boot assignment",
        "priority": "HIGH",
        "dueAt": "2026-11-27T23:59:00Z",
        "confidence": 0.91
      }
    ],
    "requiresConfirmation": true
  },
  "timestamp": "2026-11-20T10:30:00Z"
}
```

The date and confidence values are illustrative. Actual interpretations depend on the model output and configured timezone.

The frontend displays the suggestion and asks the user to confirm it.

After confirmation, the frontend uses:

```http
POST /api/v1/tasks
```

to create the actual task.

### 6.2 Internal Python Endpoint

**Endpoint**

```http
POST /internal/v1/tasks/interpret
```

This endpoint is for trusted backend-to-backend communication only.

Request:

```json
{
  "userContext": {
    "userId": 101
  },
  "text": "Finish my Spring Boot assignment by Friday"
}
```

Successful response:

```json
{
  "suggestions": [
    {
      "title": "Finish my Spring Boot assignment",
      "priority": "HIGH",
      "dueAt": "2026-