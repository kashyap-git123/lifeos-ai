package com.lifeosai.backend.task.dto;
import com.lifeosai.backend.task.entity.*;import java.time.OffsetDateTime;
public record TaskResponse(Long id,String title,String description,TaskStatus status,TaskPriority priority,OffsetDateTime dueAt,OffsetDateTime completedAt,OffsetDateTime createdAt,OffsetDateTime updatedAt){public static TaskResponse from(Task t){return new TaskResponse(t.getId(),t.getTitle(),t.getDescription(),t.getStatus(),t.getPriority(),t.getDueAt(),t.getCompletedAt(),t.getCreatedAt(),t.getUpdatedAt());}}
