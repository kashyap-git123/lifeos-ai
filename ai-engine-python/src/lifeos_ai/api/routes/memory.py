"""Internal memory API. Owner IDs are injected by the authenticated Java gateway."""
from fastapi import APIRouter, Depends, HTTPException, status
from lifeos_ai.core.security import require_internal_service_token
from lifeos_ai.schemas.memory import (
    ConversationCreateRequest, ConversationResponse, MemoryCreateRequest, MemoryUpdateRequest,
    MemorySearchRequest, MessageCreateRequest, MessageResponse,
)
from lifeos_ai.services.knowledge_embeddings import OllamaEmbeddings, EmbeddingUnavailable
from lifeos_ai.services.memory_assistant import generate_reply
from lifeos_ai.services.memory_extraction import extract_memories
from lifeos_ai.services.memory_store import MemoryStore
from lifeos_ai.core.config import Settings, get_settings

router = APIRouter(prefix="/internal/v1/memory", tags=["personal-memory"],
                   dependencies=[Depends(require_internal_service_token)])


@router.post("/conversations", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
def create_conversation(user_id: int, request: ConversationCreateRequest):
    try:
        return MemoryStore().create_conversation(user_id, request.title.strip())
    except Exception as exc:
        raise HTTPException(503, "Memory database is unavailable.") from exc


@router.get("/conversations", response_model=list[ConversationResponse])
def list_conversations(user_id: int):
    try:
        return MemoryStore().list_conversations(user_id)
    except Exception as exc:
        raise HTTPException(503, "Memory database is unavailable.") from exc


@router.get("/conversations/{conversation_id}/messages", response_model=list[MessageResponse])
def list_messages(user_id: int, conversation_id: int):
    store = MemoryStore()
    try:
        if not store.conversation_exists(user_id, conversation_id):
            raise HTTPException(404, "Conversation not found.")
        return store.list_messages(user_id, conversation_id)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(503, "Memory database is unavailable.") from exc


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(user_id: int, conversation_id: int):
    try:
        if not MemoryStore().delete_conversation(user_id, conversation_id):
            raise HTTPException(404, "Conversation not found.")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(503, "Memory database is unavailable.") from exc


@router.post("/conversations/{conversation_id}/messages", response_model=list[MessageResponse])
async def send_message(user_id: int, conversation_id: int, request: MessageCreateRequest,
                       settings: Settings = Depends(get_settings)):
    store = MemoryStore()
    try:
        if not store.conversation_exists(user_id, conversation_id):
            raise HTTPException(404, "Conversation not found.")
        user_message = store.add_message(user_id, conversation_id, "USER", request.content.strip())
        if not user_message:
            raise HTTPException(404, "Conversation not found.")
        history = store.list_messages(user_id, conversation_id, limit=12)
        extracted = extract_memories(request.content)
        if extracted:
            vectors = await OllamaEmbeddings(settings).embed([item["content"] for item in extracted])
            for item, vector in zip(extracted, vectors, strict=True):
                store.create_memory(user_id, item["content"], item["memory_type"], item["category"],
                                     item["confidence"], vector, conversation_id, user_message["id"])
        query_vector = (await OllamaEmbeddings(settings).embed([request.content]))[0]
        recalled = store.search_memories(user_id, request.content, query_vector, 6)
        answer = generate_reply(history, recalled)
        assistant_message = store.add_message(user_id, conversation_id, "ASSISTANT", answer)
        return [user_message, assistant_message]
    except HTTPException:
        raise
    except (EmbeddingUnavailable, RuntimeError) as exc:
        raise HTTPException(503, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(503, "Personal memory service is unavailable.") from exc


@router.get("/memories")
def list_memories(user_id: int):
    try:
        return MemoryStore().list_memories(user_id)
    except Exception as exc:
        raise HTTPException(503, "Memory database is unavailable.") from exc


@router.post("/memories", status_code=status.HTTP_201_CREATED)
async def create_memory(user_id: int, request: MemoryCreateRequest, settings: Settings = Depends(get_settings)):
    try:
        vector = (await OllamaEmbeddings(settings).embed([request.content]))[0]
        return MemoryStore().create_memory(user_id, request.content, request.memory_type, request.category,
                                           request.confidence, vector)
    except Exception as exc:
        raise HTTPException(503, "Memory could not be created; check Ollama and PostgreSQL.") from exc


@router.patch("/memories/{memory_id}")
async def update_memory(user_id: int, memory_id: int, request: MemoryUpdateRequest,
                        settings: Settings = Depends(get_settings)):
    try:
        changes = request.model_dump(exclude_unset=True)
        vector = None
        if changes.get("content"):
            vector = (await OllamaEmbeddings(settings).embed([changes["content"]]))[0]
        result = MemoryStore().update_memory(user_id, memory_id, changes, vector)
        if not result:
            raise HTTPException(404, "Memory not found.")
        return result
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(503, "Memory could not be updated.") from exc


@router.delete("/memories/{memory_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_memory(user_id: int, memory_id: int):
    try:
        if not MemoryStore().delete_memory(user_id, memory_id):
            raise HTTPException(404, "Memory not found.")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(503, "Memory could not be deleted.") from exc


@router.post("/memories/search")
async def search_memories(user_id: int, request: MemorySearchRequest, settings: Settings = Depends(get_settings)):
    try:
        vector = (await OllamaEmbeddings(settings).embed([request.query]))[0]
        return {"memories": MemoryStore().search_memories(user_id, request.query, vector, request.limit)}
    except Exception as exc:
        raise HTTPException(503, "Memory search is unavailable.") from exc
