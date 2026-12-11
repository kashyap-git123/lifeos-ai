# LifeOS AI development roadmap

A checkbox is checked only after its acceptance tests pass in the target environment.

## Phase 13: Fine-tuning and Multimodal AI
[x] Document transformer and attention fundamentals
[x] Prepare synthetic starter fine-tuning dataset
[x] Add LoRA experiment script
[ ] Run LoRA experiment on target workstation
[ ] Compare base and fine-tuned model on held-out data
[x] Implement local speech-to-text endpoint
[x] Implement OCR endpoint
[x] Implement local image-understanding endpoint
[x] Implement meeting transcription and summary pipeline
[ ] Verify multimodal endpoints with local runtime/model weights
[x] Document experiment/runtime limitations

## Phase 14: AI Evaluation and Observability
[x] Add versioned synthetic RAG golden dataset
[x] Implement deterministic retrieval metrics
[x] Add agent workflow contract metrics
[x] Add protected evaluation/dashboard APIs
[x] Add request/model latency and token telemetry
[x] Add optional RAGAS, DeepEval and Langfuse dependencies
[x] Add local model benchmark harness
[ ] Run RAGAS and DeepEval with local judge
[ ] Verify Langfuse against self-hosted instance
[ ] Record real model benchmark and quality results
[ ] Verify dashboard in running frontend

## Phase 15: Application Testing and Security
[x] Add Python upload validation and prompt-injection boundaries
[x] Add strict agent tool permission/schema validation
[x] Add Java API rate limiting
[x] Add metadata-only audit logging and migration
[x] Add secure document upload validation
[x] Add baseline security response headers
[x] Add Java security/upload unit tests
[x] Add Testcontainers PostgreSQL audit persistence test
[x] Add Python security unit/API tests
[x] Add Playwright authentication-page smoke tests
[x] Add CI test workflow
[x] Add Dependabot dependency updates
[x] Run all Java, Python and frontend CI tests successfully (21 Java tests, Python pytest/Ruff, frontend lint/typecheck/build and Playwright)
[x] Verify Flyway migrations V1-V6 and audit-event persistence on pgvector PostgreSQL with Testcontainers
[ ] Verify rate limiting and audit behavior in running deployment
[ ] Complete vulnerability scan and remediate findings
[ ] Complete end-to-end authorization and cross-user isolation tests

## Phase 16: Docker, CI/CD and Free Deployment
[ ] Add production Dockerfiles for frontend, Java and Python
[ ] Add multi-service Docker Compose stack
[ ] Configure internal Docker networks and persistent volumes
[ ] Add Nginx reverse proxy and security limits
[ ] Add GitHub Actions build/test pipeline
[ ] Add Trivy filesystem and image scans
[ ] Add deployment and health-check scripts
[ ] Add PostgreSQL backup and restore validation
[ ] Add rollback scripts and recovery procedure
[ ] Add Cloudflare Quick Tunnel profile for temporary demo access
[ ] Verify complete stack on target workstation
[ ] Verify clean deployment, backup, restore and rollback

## Phase 17: Microservices and Advanced DevOps
[ ] Define service boundaries
[ ] Extract a selected service
[ ] Implement service-to-service communication
[ ] Experiment with Kafka
[ ] Implement idempotency and retries
[ ] Implement circuit breakers
[ ] Explore database-per-service
[ ] Implement distributed tracing
[ ] Run Kubernetes with Kind or Minikube
[ ] Create Helm charts
[ ] Experiment with OpenTofu
[ ] Explore GitOps with Argo CD

## Phase 18: Portfolio and Interview Preparation
[ ] Finalize GitHub README
[ ] Publish architecture diagrams
[ ] Document APIs and database design
[ ] Document architecture decisions
[ ] Create deployment guide
[ ] Create AI evaluation benchmark report
[ ] Capture application screenshots
[ ] Record project demo video
[ ] Write resume project description
[ ] Prepare Java and system design questions
[ ] Prepare AI engineering interview explanations
