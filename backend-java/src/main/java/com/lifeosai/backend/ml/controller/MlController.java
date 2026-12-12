package com.lifeosai.backend.ml.controller;

import java.security.Principal;
import java.util.LinkedHashMap;
import java.util.Map;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

import com.lifeosai.backend.common.response.ApiResponse;
import com.lifeosai.backend.knowledge.service.KnowledgeClient;
import com.lifeosai.backend.user.repository.UserRepository;

@RestController
@RequestMapping("/api/v1/ml")
public class MlController {

    private final KnowledgeClient client;
    private final UserRepository users;

    public MlController(KnowledgeClient client, UserRepository users) {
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

    @GetMapping("/dataset")
    public ApiResponse<Object> dataset(Principal p) {
        userId(p);
        return ApiResponse.success(
                "Productivity dataset summary",
                client.get("/internal/v1/ml/dataset")
        );
    }

    @GetMapping("/metrics")
    public ApiResponse<Object> metrics(Principal p) {
        userId(p);
        return ApiResponse.success(
                "ML evaluation metrics",
                client.get("/internal/v1/ml/metrics")
        );
    }

    @PostMapping("/predict")
    public ApiResponse<Object> predict(Principal p, @RequestBody Map<String, Object> body) {
        return ApiResponse.success(
                "Productivity prediction generated",
                client.post("/internal/v1/ml/predict", payload(p, body))
        );
    }

    @PostMapping("/explain")
    public ApiResponse<Object> explain(Principal p, @RequestBody Map<String, Object> body) {
        return ApiResponse.success(
                "Prediction explanation generated",
                client.post("/internal/v1/ml/explain", payload(p, body))
        );
    }

    @GetMapping("/clusters")
    public ApiResponse<Object> clusters(Principal p) {
        userId(p);
        return ApiResponse.success(
                "Productivity cluster profiles",
                client.get("/internal/v1/ml/clusters")
        );
    }
}