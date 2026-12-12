package com.lifeosai.backend.agents.controller;

import java.security.Principal;
import java.util.LinkedHashMap;
import java.util.Map;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

import com.lifeosai.backend.common.response.ApiResponse;
import com.lifeosai.backend.knowledge.service.KnowledgeClient;
import com.lifeosai.backend.user.repository.UserRepository;

@RestController
@RequestMapping("/api/v1/agents")
public class AgentController {

    private final KnowledgeClient client;
    private final UserRepository users;

    public AgentController(KnowledgeClient client, UserRepository users) {
        this.client = client;
        this.users = users;
    }

    private Long userId(Principal p) {
        if (p == null)
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED);

        return users.findByEmailIgnoreCase(p.getName())
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED))
                .getId();
    }

    private Map<String, Object> payload(Principal p, Map<String, Object> body) {
        Map<String, Object> result = new LinkedHashMap<>(body);
        result.put("userContext", Map.of("userId", userId(p)));
        return result;
    }

    @PostMapping("/runs")
    public ApiResponse<Object> create(Principal p, @RequestBody Map<String, Object> body) {
        return ApiResponse.success(
                "Agent run started",
                client.post("/internal/v1/agents/runs", payload(p, body))
        );
    }

    @GetMapping("/runs")
    public ApiResponse<Object> list(Principal p) {
        return ApiResponse.success(
                "Agent history retrieved",
                client.get("/internal/v1/agents/runs?user_id=" + userId(p))
        );
    }

    @GetMapping("/runs/{id}")
    public ApiResponse<Object> get(Principal p, @PathVariable String id) {
        return ApiResponse.success(
                "Agent run retrieved",
                client.get("/internal/v1/agents/runs/" + id + "?user_id=" + userId(p))
        );
    }

    @PostMapping("/runs/{id}/approval")
    public ApiResponse<Object> approval(
            Principal p,
            @PathVariable String id,
            @RequestBody Map<String, Object> body
    ) {
        return ApiResponse.success(
                "Agent approval processed",
                client.post("/internal/v1/agents/runs/" + id + "/approval", payload(p, body))
        );
    }

    @GetMapping("/tools")
    public ApiResponse<Object> tools(Principal p) {
        userId(p);
        return ApiResponse.success(
                "Available agent tools",
                client.get("/internal/v1/agents/tools")
        );
    }
}