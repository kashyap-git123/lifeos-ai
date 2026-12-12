export type ApiEnvelope<T> = { success?: boolean; message?: string; data: T; timestamp?: string };
export type BackendHealth = { status: "UP" | "DOWN" | "UNKNOWN"; checkedAt: string };
export type UserSummary = { id: number; fullName: string; email: string; roles?: string[] };
export type AuthSession = { tokenType: string; expiresIn: number; user: UserSummary };
export type TaskStatus = "TODO" | "IN_PROGRESS" | "COMPLETED" | "CANCELLED";
export type TaskPriority = "LOW" | "MEDIUM" | "HIGH" | "URGENT";
export type Task = { id: number; title: string; description?: string | null; status: TaskStatus; priority: TaskPriority; dueAt?: string | null; completedAt?: string | null; createdAt?: string; updatedAt?: string };
export type PageResponse<T> = { content: T[]; page: number; size: number; totalElements: number; totalPages: number };
export type TaskSuggestion = { title: string; description?: string | null; priority: TaskPriority; dueAt?: string | null; confidence: number };
export type TaskInterpretation = { suggestions: TaskSuggestion[]; requiresConfirmation: boolean };

export type PlannerPlanRequest = { text: string; planningDate: string; availableMinutes: number; timezone: string; tasks?: Array<{ id?: string; title: string; description?: string | null; priority: TaskPriority; dueAt?: string | null; estimatedMinutes: number; status?: "TODO" | "IN_PROGRESS" }> };
export type PlannedTask = { sourceTaskId?: string | null; title: string; description?: string | null; priority: TaskPriority; dueAt?: string | null; estimatedMinutes: number; startAt?: string | null; endAt?: string | null; rationale: string };
export type PlannerPlanResponse = { model: string; provider: string; generatedAt: string; estimatedInputTokens: number; tasks: PlannedTask[]; summary: string; requiresConfirmation: boolean; warnings: string[] };

export type KnowledgeDocument = { id: number; filename: string; title: string; content_type: string; status: "READY" | "PROCESSING" | "FAILED"; chunk_count: number; created_at: string };
export type KnowledgeCitation = { source_index: number; document_id: number; filename: string; title: string; chunk_id: number; chunk_index: number; page?: number | null; quote: string; relevance: number };
export type KnowledgeAnswer = { answer: string; citations: KnowledgeCitation[]; retrieval: Record<string, string | number>; requires_review: boolean; warnings: string[] };

export type Conversation = { id: number; title: string; created_at: string; updated_at: string };
export type ChatMessage = { id: number; role: "USER" | "ASSISTANT" | "SYSTEM"; content: string; created_at: string };
export type Memory = { id: number; memory_type: "SHORT_TERM" | "LONG_TERM" | "SEMANTIC" | "EPISODIC"; content: string; category: string; confidence: number; active: boolean; created_at: string; updated_at: string };
