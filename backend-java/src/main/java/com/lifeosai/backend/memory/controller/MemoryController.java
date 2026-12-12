package com.lifeosai.backend.memory.controller;

import java.security.Principal;
import java.util.Map;

import com.lifeosai.backend.common.response.ApiResponse;
import com.lifeosai.backend.memory.service.MemoryClient;
import com.lifeosai.backend.user.repository.UserRepository;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/api/v1/memory")
public class MemoryController {
    private final MemoryClient memory;
    private final UserRepository users;

    public MemoryController(MemoryClient memory, UserRepository users) {
        this.memory = memory;
        this.users = users;
    }

    private long userId(Principal principal) {
        if (principal == null || principal.getName() == null) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Sign in to access personal memory.");
        }
        return users.findByEmailIgnoreCase(principal.getName())
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED)).getId();
    }

    private String ownerPath(String path, Principal principal) {
        return path + (path.contains("?") ? "&" : "?") + "user_id=" + userId(principal);
    }

    @PostMapping("/conversations")
    @ResponseStatus(HttpStatus.CREATED)
    public ApiResponse<Object> createConversation(Principal principal, @RequestBody Map<String, Object> body) {
        return ApiResponse.success("Conversation created",
                memory.post(ownerPath("/internal/v1/memory/conversations", principal), body));
    }

    @GetMapping("/conversations")
    public ApiResponse<Object> conversations(Principal principal) {
        return ApiResponse.success("Conversations retrieved",
                memory.get(ownerPath("/internal/v1/memory/conversations", principal)));
    }

    @GetMapping("/conversations/{id}/messages")
    public ApiResponse<Object> messages(Principal principal, @PathVariable long id) {
        return ApiResponse.success("Conversation history retrieved",
                memory.get(ownerPath("/internal/v1/memory/conversations/" + id + "/messages", principal)));
    }

    @PostMapping("/conversations/{id}/messages")
    public ApiResponse<Object> sendMessage(Principal principal, @PathVariable long id,
                                           @RequestBody Map<String, Object> body) {
        return ApiResponse.success("Message processed",
                memory.post(ownerPath("/internal/v1/memory/conversations/" + id + "/messages", principal), body));
    }

    @DeleteMapping("/conversations/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void deleteConversation(Principal principal, @PathVariable long id) {
        memory.delete(ownerPath("/internal/v1/memory/conversations/" + id, principal));
    }

    @GetMapping("/memories")
    public ApiResponse<Object> memories(Principal principal) {
        return ApiResponse.success("Personal memories retrieved",
                memory.get(ownerPath("/internal/v1/memory/memories", principal)));
    }

    @PostMapping("/memories")
    @ResponseStatus(HttpStatus.CREATED)
    public ApiResponse<Object> createMemory(Principal principal, @RequestBody Map<String, Object> body) {
        return ApiResponse.success("Memory created",
                memory.post(ownerPath("/internal/v1/memory/memories", principal), body));
    }

    @PostMapping("/memories/search")
    public ApiResponse<Object> searchMemories(Principal principal, @RequestBody Map<String, Object> body) {
        return ApiResponse.success("Relevant memories retrieved",
                memory.post(ownerPath("/internal/v1/memory/memories/search", principal), body));
    }

    @PatchMapping("/memories/{id}")
    public ApiResponse<Object> updateMemory(Principal principal, @PathVariable long id,
                                            @RequestBody Map<String, Object> body) {
        return ApiResponse.success("Memory updated",
                memory.post(ownerPath("/internal/v1/memory/memories/" + id + "/update", principal), body));
    }

    @DeleteMapping("/memories/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void deleteMemory(Principal principal, @PathVariable long id) {
        memory.delete(ownerPath("/internal/v1/memory/memories/" + id, principal));
    }
}
