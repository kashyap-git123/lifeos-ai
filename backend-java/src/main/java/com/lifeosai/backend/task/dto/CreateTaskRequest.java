package com.lifeosai.backend.task.dto;

import java.time.OffsetDateTime;

import com.lifeosai.backend.task.entity.TaskPriority;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record CreateTaskRequest(
        @NotBlank
        @Size(max = 255)
        String title,

        @Size(max = 10000)
        String description,

        TaskPriority priority,

        OffsetDateTime dueAt
) {}