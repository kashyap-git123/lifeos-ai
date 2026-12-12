package com.lifeosai.backend.ai.controller;

import com.lifeosai.backend.common.response.ApiResponse;
import com.lifeosai.backend.knowledge.service.KnowledgeClient;
import com.lifeosai.backend.user.repository.UserRepository;
import java.security.Principal;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/api/v1/evaluation")
public class EvaluationController {
    private final KnowledgeClient client;
    private final UserRepository users;

    public EvaluationController(KnowledgeClient client, UserRepository users) {
        this.client = client;
        this.users = users;
    }

    private void requireUser(Principal principal) {
        if (principal == null) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED);
        }
        users.findByEmailIgnoreCase(principal.getName())
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED));
    }

    @GetMapping("/datasets")
    public ApiResponse<Object> datasets(Principal principal) {
        requireUser(principal);
        return ApiResponse.success("Evaluation datasets", client.get("/internal/v1/evaluation/datasets"));
    }

    @PostMapping("/rag/run")
    public ApiResponse<Object> evaluateRag(Principal principal) {
        requireUser(principal);
        return ApiResponse.success("RAG evaluation completed",
                client.post("/internal/v1/evaluation/rag/run", Map.of()));
    }

    @GetMapping("/dashboard")
    public ApiResponse<Object> dashboard(Principal principal) {
        requireUser(principal);
        return ApiResponse.success("AI evaluation dashboard",
                client.get("/internal/v1/evaluation/dashboard"));
    }

    @GetMapping("/observability")
    public ApiResponse<Object> observability(Principal principal) {
        requireUser(principal);
        return ApiResponse.success("AI observability snapshot",
                client.get("/internal/v1/evaluation/observability"));
    }
}
