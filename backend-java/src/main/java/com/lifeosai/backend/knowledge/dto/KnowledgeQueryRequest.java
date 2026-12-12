package com.lifeosai.backend.knowledge.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record KnowledgeQueryRequest(
        @NotBlank @Size(min = 3, max = 2000) String query,
        @Min(1) @Max(12) Integer topK,
        Boolean multiHop
) {
    public int effectiveTopK() { return topK == null ? 6 : topK; }
    public boolean isMultiHop() { return Boolean.TRUE.equals(multiHop); }
}
