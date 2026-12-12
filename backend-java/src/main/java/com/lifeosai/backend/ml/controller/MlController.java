package com.lifeosai.backend.ml.controller;

import java.security.Principal;
import java.util.Map;

import com.lifeosai.backend.agents.service.AgentClient;
import com.lifeosai.backend.common.response.ApiResponse;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/api/v1/ml")
public class MlController {
    private final AgentClient ai;

    public MlController(AgentClient ai) {
        this.ai = ai;
    }

    private void requireUser(Principal principal) {
        if (principal == null || principal.getName() == null || principal.getName().isBlank()) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Sign in to view productivity insights.");
        }
    }

    @GetMapping("/dataset")
    public ApiResponse<Object> dataset(Principal principal) {
        requireUser(principal);
        return ApiResponse.success("Synthetic productivity dataset summary",
                ai.get("/internal/v1/ml/dataset"));
    }

    @GetMapping("/metrics")
    public ApiResponse<Object> metrics(Principal principal) {
        requireUser(principal);
        return ApiResponse.success("Productivity model evaluation metrics",
                ai.get("/internal/v1/ml/metrics"));
    }

    @GetMapping("/clusters")
    public ApiResponse<Object> clusters(Principal principal) {
        requireUser(principal);
        return ApiResponse.success("Exploratory productivity cluster profiles",
                ai.get("/internal/v1/ml/clusters"));
    }

    @PostMapping("/predict")
    public ApiResponse<Object> predict(Principal principal, @RequestBody Map<String, Object> body) {
        requireUser(principal);
        return ApiResponse.success("Experimental productivity prediction",
                ai.post("/internal/v1/ml/predict", body));
    }

    @PostMapping("/explain")
    public ApiResponse<Object> explain(Principal principal, @RequestBody Map<String, Object> body) {
        requireUser(principal);
        return ApiResponse.success("SHAP productivity explanation",
                ai.post("/internal/v1/ml/explain", body));
    }
}
