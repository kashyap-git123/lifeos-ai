-- Phase 4 V1 already creates users, roles, user_roles, and tasks.
CREATE EXTENSION IF NOT EXISTS vector;
CREATE INDEX IF NOT EXISTS idx_tasks_user_status_due ON tasks (user_id, status, due_at);
