package com.lifeosai.backend.ai.dto;

import java.time.OffsetDateTime;

import com.lifeosai.backend.task.entity.TaskPriority;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record PlannerTaskInput(
        String id,

        @NotBlank
        @Size(min = 3, max = 2000)
        String title,

        String description,

        TaskPriority priority,

        OffsetDateTime dueAt,

        @Min(5)
        @Max(1440)
        Integer estimatedMinutes,

        String status
) {}