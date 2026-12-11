# LifeOS AI

**A Personal AI Operating System with Intelligent Planning, Knowledge Management, AI Memory, Agents, and Productivity Analytics.**

## 1. Project Overview

LifeOS AI is an AI-powered personal productivity platform designed to centralize everyday activities, personal information, documents, knowledge, and workflows.

The platform combines traditional software engineering with modern AI engineering technologies to provide intelligent assistance.

## 2. Key Features

- **Intelligent Daily Planner:** Create, prioritize, and organize tasks using natural language.
- **Personal Knowledge Brain:** Upload documents and ask questions using Retrieval-Augmented Generation (RAG).
- **Personal AI Memory:** Maintain useful context, preferences, and conversation history.
- **AI Research Assistant:** Research questions, summarize information, and provide references.
- **Personal Automation Agent:** Automate repetitive workflows with user approval.
- **Predictive Productivity:** Estimate task completion times and identify productivity patterns.
- **AI Engineering Lab:** Experiment with LLMs, RAG, machine learning, fine-tuning, and AI evaluation.

## 3. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Core Backend | Java 21, Spring Boot |
| AI Backend | Python 3.12, FastAPI |
| Database | PostgreSQL |
| Vector Search | pgvector |
| Local LLM | Ollama |
| Embeddings | Sentence Transformers |
| Containers | Docker, Docker Compose |
| Reverse Proxy | Nginx |
| Testing | JUnit, Pytest, Vitest, Playwright |
| Monitoring | Prometheus, Grafana, Loki |
| Version Control | Git, GitHub |

## 4. Architecture

LifeOS AI initially uses a modular monolith architecture for the Java application, alongside an independently deployable Python AI service.

The Java backend manages authentication, authorization, application business logic, and core data operations.

The Python service manages AI capabilities such as LLM integration, RAG, memory, agents, and machine learning.

The frontend communicates with the Java backend through REST APIs.

## 5. Project Structure

```text
lifeos-ai/
├── frontend/
├── backend-java/
├── ai-engine-python/
├── database/
├── deployment/
├── monitoring/
├── ai-engineering-lab/
├── docs/
│   ├── architecture/
│   ├── api-design/
│   ├── database-design/
│   ├── deployment/
│   └── adr/
├── README.md
└── .gitignore

## Docker and local deployment

Copy `.env.example` to `.env`, replace every secret placeholder, then run `./scripts/deploy.ps1` on Windows or `bash scripts/deploy.sh` on Linux/macOS. The stack uses Docker Compose, PostgreSQL/pgvector, local Ollama, Python AI, Spring Boot, Next.js and Nginx. Only loopback-bound Nginx (default 8088) and PostgreSQL administration (default 5434) are published.

See [deployment/README.md](deployment/README.md) for model downloads, backups, restore, rollback, CI and temporary Cloudflare Quick Tunnel instructions. Never commit `.env`.
