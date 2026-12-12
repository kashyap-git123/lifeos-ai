package com.lifeosai.backend.task.dto;

import com.lifeosai.backend.task.entity.TaskStatus;

import jakarta.validation.constraints.NotNull;

public record UpdateTaskStatusRequest(
        @NotNull
        TaskStatus status
) {}