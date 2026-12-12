package com.lifeosai.backend.knowledge.controller;

import java.security.Principal;
import java.util.Base64;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Objects;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;

import com.lifeosai.backend.common.response.ApiResponse;
import com.lifeosai.backend.knowledge.service.KnowledgeClient;
import com.lifeosai.backend.user.repository.UserRepository;

@RestController
@RequestMapping("/api/v1/knowledge")
public class KnowledgeController {

    private final KnowledgeClient client;
    private final UserRepository users;

    public KnowledgeController(KnowledgeClient client, UserRepository users) {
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

    @PostMapping("/documents")
    public ApiResponse<Object> upload(
            Principal p,
            @RequestParam("file") MultipartFile file
    ) throws Exception {

        if (file.isEmpty() || file.getSize() > 20L * 1024 * 1024)
            throw new ResponseStatusException(
                    HttpStatus.PAYLOAD_TOO_LARGE,
                    "File must be between 1 byte and 20 MB"
            );

        String name = Objects.requireNonNullElse(file.getOriginalFilename(), "upload.txt");

        if (!(name.toLowerCase().endsWith(".pdf")
                || name.toLowerCase().endsWith(".docx")
                || name.toLowerCase().endsWith(".txt")))
            throw new ResponseStatusException(
                    HttpStatus.UNSUPPORTED_MEDIA_TYPE,
                    "Only PDF, DOCX and TXT are supported"
            );

        Map<String, Object> body = new LinkedHashMap<>();
        body.put("userContext", Map.of("userId", userId(p)));
        body.put("filename", name);
        body.put("contentType", Objects.requireNonNullElse(
                file.getContentType(),
                "application/octet-stream"
        ));
        body.put("contentBase64", Base64.getEncoder().encodeToString(file.getBytes()));

        return ApiResponse.success(
                "Document uploaded and indexed",
                client.post("/internal/v1/knowledge/documents", body)
        );
    }

    @GetMapping("/documents")
    public ApiResponse<Object> documents(Principal p) {
        return ApiResponse.success(
                "Documents retrieved",
                client.get("/internal/v1/knowledge/documents?user_id=" + userId(p))
        );
    }

    @DeleteMapping("/documents/{id}")
    public ApiResponse<Map<String, Boolean>> delete(
            Principal p,
            @PathVariable long id
    ) {
        client.delete("/internal/v1/knowledge/documents/" + id + "?user_id=" + userId(p));

        return ApiResponse.success(
                "Document deleted",
                Map.of("deleted", true)
        );
    }

    @PostMapping("/search")
    public ApiResponse<Object> search(
            Principal p,
            @RequestBody Map<String, Object> request
    ) {
        return ApiResponse.success(
                "Knowledge search completed",
                client.post("/internal/v1/knowledge/search", payload(p, request))
        );
    }

    @PostMapping("/answer")
    public ApiResponse<Object> answer(
            Principal p,
            @RequestBody Map<String, Object> request
    ) {
        return ApiResponse.success(
                "Knowledge answer generated",
                client.post("/internal/v1/knowledge/answer", payload(p, request))
        );
    }

    @PostMapping("/multi-hop")
    public ApiResponse<Object> multiHop(
            Principal p,
            @RequestBody Map<String, Object> request
    ) {
        return ApiResponse.success(
                "Multi-hop retrieval completed",
                client.post("/internal/v1/knowledge/multi-hop", payload(p, request))
        );
    }

    private Map<String, Object> payload(Principal p, Map<String, Object> request) {
        Map<String, Object> body = new LinkedHashMap<>(request);
        body.put("userContext", Map.of("userId", userId(p)));
        return body;
    }
}