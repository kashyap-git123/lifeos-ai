package com.lifeosai.backend.agents.controller;

import java.security.Principal;
import java.util.Map;

import com.lifeosai.backend.agents.service.AgentClient;
import com.lifeosai.backend.common.exception.ResourceNotFoundException;
import com.lifeosai.backend.common.response.ApiResponse;
import com.lifeosai.backend.user.repository.UserRepository;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/api/v1/agents")
public class AgentController {
    private final AgentClient agents;
    private final UserRepository users;

    public AgentController(AgentClient agents, UserRepository users) {
        this.agents = agents;
        this.users = users;
    }

    private long userId(Principal principal) {
        if (principal == null || principal.getName() == null || principal.getName().isBlank()) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Sign in to run personal agents.");
        }
        return users.findByEmailIgnoreCase(principal.getName())
                .orElseThrow(() -> new ResourceNotFoundException("Authenticated user was not found"))
                .getId();
    }

    @PostMapping("/runs")
    @ResponseStatus(HttpStatus.CREATED)
    public ApiResponse<Object> start(Principal principal, @RequestBody Map<String, Object> body) {
        return ApiResponse.success("Agent workflow started",
                agents.post("/internal/v1/agents/runs?user_id=" + userId(principal), body));
    }

    @GetMapping("/runs")
    public ApiResponse<Object> list(Principal principal) {
        return ApiResponse.success("Agent execution history retrieved",
                agents.get("/internal/v1/agents/runs?user_id=" + userId(principal)));
    }

    @GetMapping("/runs/{runId}")
    public ApiResponse<Object> get(Principal principal, @PathVariable String runId) {
        return ApiResponse.success("Agent run retrieved",
                agents.get("/internal/v1/agents/runs/" + runId + "?user_id=" + userId(principal)));
    }

    @PostMapping("/runs/{runId}/approval")
    public ApiResponse<Object> approve(Principal principal, @PathVariable String runId,
                                       @RequestBody Map<String, Object> body) {
        return ApiResponse.success("Agent approval processed",
                agents.post("/internal/v1/agents/runs/" + runId + "/approval?user_id=" + userId(principal), body));
    }

    @GetMapping("/mcp/tools")
    public ApiResponse<Object> mcpTools(Principal principal) {
        userId(principal);
        return ApiResponse.success("Configured read-only MCP tools retrieved",
                agents.get("/internal/v1/agents/mcp/tools"));
    }
}
