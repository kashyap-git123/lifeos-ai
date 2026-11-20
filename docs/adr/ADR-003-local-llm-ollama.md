# ADR-003: Local LLM Inference Using Ollama

## Status
Accepted

## Context
LifeOS AI requires language model capabilities for task interpretation, document question answering, memory, and AI agents.

Paid hosted AI APIs would introduce recurring costs and external service dependencies.

The project has a strict zero-additional-cost requirement.

## Decision
Use Ollama to run language models locally.

The Python AI service will communicate with the local Ollama runtime.

Use small, quantized models appropriate for the available hardware.

## Alternatives Considered
1. Paid hosted LLM APIs.
2. Free hosted AI APIs with usage limitations.
3. Self-hosted models through Ollama.
4. Training a language model from scratch.

## Consequences

### Benefits
- No required paid AI API subscription.
- Local inference provides greater control over data.
- Supports experimentation with different models.
- Reduces dependency on external AI providers.

### Trade-offs
- Local inference consumes system memory and processing resources.
- Model quality and response speed depend on available hardware.
- Some advanced models may not run effectively on the development machine.

## Implementation
- Ollama installed locally.
- Python AI service communicates with Ollama.
- Use CPU-friendly embeddings where practical.
- Run one small language model at a time.
- Measure latency and resource usage.

## Review Conditions
Evaluate alternative local models based on quality, speed, memory usage, and task-specific evaluation results.

Paid hosted inference is not part of the required architecture.