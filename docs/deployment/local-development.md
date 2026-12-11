# Local development — Phase 6

## 1. Start PostgreSQL + pgvector

PowerShell:
\`\`\`powershell
cd database
Copy-Item .env.example .env
# Edit POSTGRES_PASSWORD in .env.
docker compose --env-file .env up -d
\`\`\`

macOS/Linux:
\`\`\`bash
cd database
cp .env.example .env
# Edit POSTGRES_PASSWORD in .env.
docker compose --env-file .env up -d
\`\`\`

## 2. Start Spring Boot

Set these variables to match the database credentials:
- \`SPRING_DATASOURCE_URL=jdbc:postgresql://localhost:5432/lifeos\`
- \`SPRING_DATASOURCE_USERNAME=lifeos\`
- \`SPRING_DATASOURCE_PASSWORD=<POSTGRES_PASSWORD from database/.env>\`

Then run \`./mvnw spring-boot:run\` from \`backend-java/\` (Windows: \`.\mvnw.cmd spring-boot:run\`). Flyway applies V2 after the existing V1 migration. Verify \`http://localhost:8080/actuator/health\`.

## 3. Start Next.js

\`\`\`bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
\`\`\`

Open \`http://localhost:3000\`.

## 4. Validate the frontend

\`\`\`bash
npm run lint
npm run typecheck
npm run build
\`\`\`

The auth/task endpoints are completed in Phase 7; public AI task interpretation is completed in Phase 8. The Phase 6 screens show explicit service/API errors until those endpoints exist. Do not commit \`.env\`, \`.env.local\`, real credentials, \`node_modules\`, or build output.
