package com.lifeosai.backend.memory.controller;

import java.security.Principal;
import java.util.LinkedHashMap;
import java.util.Map;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

import com.lifeosai.backend.common.response.ApiResponse;
import com.lifeosai.backend.knowledge.service.KnowledgeClient;
import com.lifeosai.backend.user.repository.UserRepository;

@RestController
@RequestMapping("/api/v1/memory")
public class MemoryController {

    private final KnowledgeClient client;
    private final UserRepository users;

    public MemoryController(KnowledgeClient client, UserRepository users) {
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

    @PostMapping("/conversations")
    public ApiResponse<Object> create(Principal p, @RequestBody Map<String, Object> body) {
        return ApiResponse.success(
                "Conversation created",
                client.post("/internal/v1/memory/conversations", payload(p, body))
        );
    }

    @GetMapping("/conversations")
    public ApiResponse<Object> list(Principal p) {
        return ApiResponse.success(
                "Conversations retrieved",
                client.get("/internal/v1/memory/conversations?user_id=" + userId(p))
        );
    }

    @GetMapping("/conversations/{id}")
    public ApiResponse<Object> get(Principal p, @PathVariable long id) {
        return ApiResponse.success(
                "Conversation retrieved",
                client.get("/internal/v1/memory/conversations/" + id + "?user_id=" + userId(p))
        );
    }

    @DeleteMapping("/conversations/{id}")
    public ApiResponse<Map<String, Boolean>> deleteConversation(Principal p, @PathVariable long id) {
        client.delete("/internal/v1/memory/conversations/" + id + "?user_id=" + userId(p));

        return ApiResponse.success(
                "Conversation deleted",
                Map.of("deleted", true)
        );
    }

    @PostMapping("/conversations/{id}/messages")
    public ApiResponse<Object> message(
            Principal p,
            @PathVariable long id,
            @RequestBody Map<String, Object> body
    ) {
        return ApiResponse.success(
                "Message stored",
                client.post(
                        "/internal/v1/memory/conversations/" + id + "/messages",
                        payload(p, body)
                )
        );
    }

    @GetMapping("/memories")
    public ApiResponse<Object> memories(Principal p) {
        return ApiResponse.success(
                "Memories retrieved",
                client.get("/internal/v1/memory/memories?user_id=" + userId(p))
        );
    }

    @PostMapping("/memories/recall")
    public ApiResponse<Object> recall(Principal p, @RequestBody Map<String, Object> body) {
        return ApiResponse.success(
                "Memories recalled",
                client.post("/internal/v1/memory/memories/recall", payload(p, body))
        );
    }

    @PutMapping("/memories/{id}")
    public ApiResponse<Object> update(
            Principal p,
            @PathVariable long id,
            @RequestBody Map<String, Object> body
    ) {
        return ApiResponse.success(
                "Memory updated",
                client.post("/internal/v1/memory/memories/" + id + "/update", payload(p, body))
        );
    }

    @DeleteMapping("/memories/{id}")
    public ApiResponse<Map<String, Boolean>> deleteMemory(Principal p, @PathVariable long id) {
        client.delete("/internal/v1/memory/memories/" + id + "?user_id=" + userId(p));

        return ApiResponse.success(
                "Memory deleted",
                Map.of("deleted", true)
        );
    }
}