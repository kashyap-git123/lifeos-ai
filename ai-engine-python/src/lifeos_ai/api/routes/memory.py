from fastapi import APIRouter, Depends, HTTPException

from lifeos_ai.core.security import require_internal_service_token
from lifeos_ai.schemas.memory import (
    ConversationCreateRequest,
    MemoryRecallRequest,
    MemoryUpdateRequest,
    MessageCreateRequest,
)
from lifeos_ai.services.memory import (
    create_conversation,
    delete_conversation,
    delete_memory,
    get_conversation,
    list_conversations,
    list_memories,
    recall,
    send_message,
    update_memory,
)

router = APIRouter(
    prefix="/internal/v1/memory",
    tags=["personal-memory"],
    dependencies=[Depends(require_internal_service_token)],
)


@router.post("/conversations")
def create(request: ConversationCreateRequest):
    return create_conversation(request.userContext.userId, request.title)


@router.get("/conversations")
def conversations(user_id: int):
    if user_id <= 0:
        raise HTTPException(422, "Invalid user")
    return {"conversations": list_conversations(user_id)}


@router.get("/conversations/{conversation_id}")
def conversation(conversation_id: int, user_id: int):
    return get_conversation(user_id, conversation_id)


@router.delete("/conversations/{conversation_id}")
def remove_conversation(conversation_id: int, user_id: int):
    delete_conversation(user_id, conversation_id)
    return {"deleted": True}


@router.post("/conversations/{conversation_id}/messages")
def message(conversation_id: int, request: MessageCreateRequest):
    return send_message(request.userContext.userId, conversation_id, request.content)


@router.get("/memories")
def memories(user_id: int):
    if user_id <= 0:
        raise HTTPException(422, "Invalid user")
    return {"memories": list_memories(user_id)}


@router.post("/memories/recall")
def recall_route(request: MemoryRecallRequest):
    return {"memories": recall(request.userContext.userId, request.query, request.limit)}


@router.post("/memories/{memory_id}/update")
def update(memory_id: int, request: MemoryUpdateRequest):
    return update_memory(
        request.userContext.userId,
        memory_id,
        request.content,
        request.memoryType,
        request.category,
        request.confidence,
    )


@router.delete("/memories/{memory_id}")
def remove_memory(memory_id: int, user_id: int):
    delete_memory(user_id, memory_id)
    return {"deleted": True}
