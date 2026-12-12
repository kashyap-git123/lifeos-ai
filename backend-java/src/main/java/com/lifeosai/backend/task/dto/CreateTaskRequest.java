package com.lifeosai.backend.task.dto;
import com.lifeosai.backend.task.entity.TaskPriority;import jakarta.validation.constraints.*;import java.time.OffsetDateTime;
public record CreateTaskRequest(@NotBlank @Size(max=255) String title,@Size(max=10000) String description,TaskPriority priority,OffsetDateTime dueAt){}
