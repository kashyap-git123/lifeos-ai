package com.lifeosai.backend.ai.controller;

import com.lifeosai.backend.agents.service.AgentClient;
import com.lifeosai.backend.common.response.ApiResponse;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

import java.security.Principal;

@RestController
@RequestMapping("/api/v1/observability")
public class ObservabilityController {
    private final AgentClient aiClient;

    public ObservabilityController(AgentClient aiClient) {
        this.aiClient = aiClient;
    }

    @GetMapping("/summary")
    public ApiResponse<Object> summary(Principal principal) {
        if (principal == null || principal.getName() == null || principal.getName().isBlank()) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Sign in to view AI observability.");
        }
        return ApiResponse.success("AI evaluation and observability summary",
                aiClient.get("/internal/v1/observability/summary"));
    }
}
