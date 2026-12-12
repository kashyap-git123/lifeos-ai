package com.lifeosai.backend.ai.dto;

import java.time.LocalDate;
import java.util.List;

import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public record PlannerPlanRequest(
        @NotBlank
        @Size(min = 3, max = 4000)
        String text,

        @NotNull
        LocalDate planningDate,

        @Min(30)
        @Max(960)
        int availableMinutes,

        @NotBlank
        @Size(max = 80)
        String timezone,

        @Valid
        List<PlannerTaskInput> tasks
) {}