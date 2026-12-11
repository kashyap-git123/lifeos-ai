# LifeOS AI database

Local PostgreSQL 17 with pgvector. Schema changes are managed by Flyway in \`backend-java/src/main/resources/db/migration\`.

## Start locally

\`\`\`bash
cd database
cp .env.example .env
# Change POSTGRES_PASSWORD before using a shared or exposed environment.
docker compose --env-file .env up -d
\`\`\`

PowerShell: \`Copy-Item .env.example .env\`, edit the password, then run \`docker compose --env-file .env up -d\`.

Check readiness: \`docker compose --env-file .env exec postgres pg_isready -U lifeos -d lifeos\`.

Stop without deleting data: \`docker compose --env-file .env down\`. Delete the volume only when intentionally erasing local data: \`docker compose --env-file .env down -v\`.

## Flyway migrations

- \`V1__create_core_schema.sql\` creates the Phase 4 users, roles, user_roles, and tasks tables.
- \`V2__enable_pgvector.sql\` enables pgvector and adds a user/status/due-date task index.

The Java application uses \`SPRING_DATASOURCE_URL\`, \`SPRING_DATASOURCE_USERNAME\`, and \`SPRING_DATASOURCE_PASSWORD\`. Set them to the host, POSTGRES_USER, and POSTGRES_PASSWORD from local \`.env\`. Example URL: \`jdbc:postgresql://localhost:5432/lifeos\`. Flyway runs on Spring Boot startup.

Never commit \`.env\` or production database credentials. The committed \`.env.example\` contains local-only placeholders.
