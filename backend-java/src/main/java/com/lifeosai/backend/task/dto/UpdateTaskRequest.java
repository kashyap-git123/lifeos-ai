package com.lifeosai.backend.task.dto;

import java.time.OffsetDateTime;

import com.lifeosai.backend.task.entity.TaskPriority;
import com.lifeosai.backend.task.entity.TaskStatus;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public record UpdateTaskRequest(
        @NotBlank
        @Size(max = 255)
        String title,

        @Size(max = 10000)
        String description,

        @NotNull
        TaskPriority priority,

        @NotNull
        TaskStatus status,

        OffsetDateTime dueAt
) {}