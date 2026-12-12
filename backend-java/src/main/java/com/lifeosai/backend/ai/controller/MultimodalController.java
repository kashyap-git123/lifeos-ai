package com.lifeosai.backend.ai.controller;

import com.lifeosai.backend.common.response.ApiResponse;
import com.lifeosai.backend.knowledge.service.KnowledgeClient;
import com.lifeosai.backend.user.repository.UserRepository;
import java.security.Principal;
import java.util.Base64;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Objects;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/api/v1/multimodal")
public class MultimodalController {
    private final KnowledgeClient client;
    private final UserRepository users;

    public MultimodalController(KnowledgeClient client, UserRepository users) {
        this.client = client;
        this.users = users;
    }

    private Long userId(Principal principal) {
        if (principal == null) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED);
        }
        return users.findByEmailIgnoreCase(principal.getName())
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED))
                .getId();
    }

    private Map<String, Object> payload(Principal principal, MultipartFile file,
                                       String language, String title, String question)
            throws Exception {
        if (file.isEmpty() || file.getSize() > 35L * 1024 * 1024) {
            throw new ResponseStatusException(HttpStatus.PAYLOAD_TOO_LARGE,
                    "File must be between 1 byte and 35 MB");
        }
        String name = Objects.requireNonNullElse(file.getOriginalFilename(), "upload");
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("filename", name);
        body.put("contentType", Objects.requireNonNullElse(file.getContentType(),
                "application/octet-stream"));
        body.put("contentBase64", Base64.getEncoder().encodeToString(file.getBytes()));
        if (language != null && !language.isBlank()) {
            body.put("language", language);
        }
        if (title != null && !title.isBlank()) {
            body.put("title", title);
        }
        if (question != null && !question.isBlank()) {
            body.put("question", question);
        }
        body.put("userContext", Map.of("userId", userId(principal)));
        return body;
    }

    @PostMapping("/speech-to-text")
    public ApiResponse<Object> speechToText(Principal principal,
                                            @RequestParam("file") MultipartFile file,
                                            @RequestParam(required = false) String language)
            throws Exception {
        return ApiResponse.success("Speech transcription completed",
                client.post("/internal/v1/multimodal/speech-to-text",
                        payload(principal, file, language, null, null)));
    }

    @PostMapping("/ocr")
    public ApiResponse<Object> ocr(Principal principal,
                                   @RequestParam("file") MultipartFile file) throws Exception {
        return ApiResponse.success("OCR completed",
                client.post("/internal/v1/multimodal/ocr",
                        payload(principal, file, null, null, null)));
    }

    @PostMapping("/image-understanding")
    public ApiResponse<Object> imageUnderstanding(Principal principal,
                                                   @RequestParam("file") MultipartFile file,
                                                   @RequestParam(defaultValue = "Describe this image.")
                                                   String question) throws Exception {
        return ApiResponse.success("Image understanding completed",
                client.post("/internal/v1/multimodal/image-understanding",
                        payload(principal, file, null, null, question)));
    }

    @PostMapping("/meeting-summary")
    public ApiResponse<Object> meetingSummary(Principal principal,
                                              @RequestParam("file") MultipartFile file,
                                              @RequestParam(required = false) String language,
                                              @RequestParam(defaultValue = "Meeting") String title)
            throws Exception {
        return ApiResponse.success("Meeting summary completed",
                client.post("/internal/v1/multimodal/meeting-summary",
                        payload(principal, file, language, title, null)));
    }
}
