# ADR-004: REST Communication Between Java and Python

## Status
Accepted

## Context
LifeOS AI uses Java Spring Boot for core application functionality and Python FastAPI for AI capabilities.

The two services need a communication mechanism.

The initial application does not require a complex distributed messaging architecture.

## Decision
Use synchronous REST APIs for initial communication between Java and Python.

The Java backend will call the Python AI service when an AI operation is required.

The Java backend remains responsible for authentication, authorization, business validation, and persistent task creation.

## Alternatives Considered
1. REST APIs.
2. Message queues.
3. Kafka-based event-driven communication.
4. Direct database-based communication.

## Consequences

### Benefits
- Simple communication model.
- Easy to test using HTTP tools.
- Clear API contracts.
- Suitable for initial AI operations.
- Easier debugging during development.

### Trade-offs
- Java requests may wait for AI processing.
- Service availability affects synchronous AI operations.
- Timeouts, retries, and error handling are required.

## Implementation
- Java Spring Boot HTTP client.
- Python FastAPI endpoints.
- Internal service authentication.
- Request validation and response validation.
- Configurable connection and response timeouts.
- Appropriate error handling when the AI service is unavailable.

## Security
- Frontend requests go through Java.
- Internal Python endpoints are not public application endpoints.
- Java provides trusted authenticated user context.
- Never trust arbitrary user identifiers from frontend requests.

## Review Conditions
Consider asynchronous messaging or Kafka when measured workloads require background processing, decoupling, or event-driven workflows.