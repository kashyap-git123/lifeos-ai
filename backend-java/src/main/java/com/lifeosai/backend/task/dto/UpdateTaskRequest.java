package com.lifeosai.backend.task.dto;
import com.lifeosai.backend.task.entity.*;import jakarta.validation.constraints.*;import java.time.OffsetDateTime;
public record UpdateTaskRequest(@NotBlank @Size(max=255) String title,@Size(max=10000) String description,@NotNull TaskPriority priority,@NotNull TaskStatus status,OffsetDateTime dueAt){}
