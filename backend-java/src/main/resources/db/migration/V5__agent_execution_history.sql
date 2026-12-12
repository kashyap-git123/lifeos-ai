CREATE TABLE agent_runs (
 id UUID PRIMARY KEY,
 user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 agent_type VARCHAR(24) NOT NULL,
 status VARCHAR(32) NOT NULL,
 input_text TEXT NOT NULL,
 result_json JSONB NOT NULL DEFAULT '{}'::jsonb,
 checkpoint_thread_id VARCHAR(180) NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_agent_runs_user_created ON agent_runs(user_id, created_at DESC);
CREATE INDEX idx_agent_runs_status ON agent_runs(user_id, status);
