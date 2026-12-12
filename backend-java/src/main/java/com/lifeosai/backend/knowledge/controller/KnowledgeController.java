package com.lifeosai.backend.knowledge.controller;

import java.security.Principal;
import java.util.List;
import java.util.Map;

import com.lifeosai.backend.common.exception.ResourceNotFoundException;
import com.lifeosai.backend.common.response.ApiResponse;
import com.lifeosai.backend.knowledge.dto.KnowledgeQueryRequest;
import com.lifeosai.backend.knowledge.service.KnowledgeClient;
import com.lifeosai.backend.user.repository.UserRepository;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/api/v1/knowledge")
public class KnowledgeController {
    private static final long MAX_UPLOAD_BYTES = 10L * 1024 * 1024;
    private final KnowledgeClient knowledge;
    private final UserRepository users;

    public KnowledgeController(KnowledgeClient knowledge, UserRepository users) {
        this.knowledge = knowledge;
        this.users = users;
    }

    @PostMapping(value = "/documents", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @ResponseStatus(HttpStatus.CREATED)
    public ApiResponse<Map<String, Object>> upload(Principal principal,
            @RequestPart("file") MultipartFile file) {
        long userId = userId(principal);
        if (file.isEmpty()) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Choose a non-empty document.");
        if (file.getSize() > MAX_UPLOAD_BYTES) {
            throw new ResponseStatusException(HttpStatus.PAYLOAD_TOO_LARGE, "Documents must be 10 MB or smaller.");
        }
        String filename = file.getOriginalFilename() == null ? "document.txt" : file.getOriginalFilename();
        String type = file.getContentType() == null ? "application/octet-stream" : file.getContentType();
        try {
            return ApiResponse.success("Document indexed in your private knowledge base",
                    knowledge.upload(userId, filename, type, file.getBytes()));
        } catch (java.io.IOException exception) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Could not read uploaded document.", exception);
        }
    }

    @GetMapping("/documents")
    public ApiResponse<List<Map<String, Object>>> list(Principal principal) {
        return ApiResponse.success("Your knowledge documents", knowledge.list(userId(principal)));
    }

    @DeleteMapping("/documents/{documentId}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(Principal principal, @PathVariable long documentId) {
        knowledge.delete(userId(principal), documentId);
    }

    @PostMapping("/query")
    public ApiResponse<Map<String, Object>> query(Principal principal,
            @Valid @RequestBody KnowledgeQueryRequest request) {
        return ApiResponse.success("Knowledge answer generated",
                knowledge.query(userId(principal), request.query(), request.effectiveTopK(), request.isMultiHop()));
    }

    private long userId(Principal principal) {
        if (principal == null || principal.getName() == null) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Sign in to access your knowledge base.");
        }
        return users.findByEmailIgnoreCase(principal.getName())
                .orElseThrow(() -> new ResourceNotFoundException("Authenticated user was not found"))
                .getId();
    }
}
