package com.lifeosai.backend.ai.controller;

import java.security.Principal;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.lifeosai.backend.ai.dto.PlannerPlanRequest;
import com.lifeosai.backend.ai.dto.PlannerTaskInput;
import com.lifeosai.backend.ai.service.AiPlannerClient;
import com.lifeosai.backend.common.exception.ResourceNotFoundException;
import com.lifeosai.backend.common.response.ApiResponse;
import com.lifeosai.backend.user.repository.UserRepository;

import jakarta.validation.Valid;

@RestController
@RequestMapping("/api/v1/planner")
public class PlannerController {

    private final AiPlannerClient planner;
    private final UserRepository users;

    public PlannerController(AiPlannerClient planner, UserRepository users) {
        this.planner = planner;
        this.users = users;
    }

    @PostMapping("/plan")
    public ApiResponse<Map<String, Object>> plan(
            Principal principal,
            @Valid @RequestBody PlannerPlanRequest request
    ) {
        var user = users.findByEmailIgnoreCase(principal.getName())
                .orElseThrow(() -> new ResourceNotFoundException("Authenticated user was not found"));

        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("userContext", Map.of("userId", user.getId()));
        payload.put("text", request.text());
        payload.put("planningDate", request.planningDate().toString());
        payload.put("availableMinutes", request.availableMinutes());
        payload.put("timezone", request.timezone());

        List<Map<String, Object>> tasks = new ArrayList<>();

        if (request.tasks() != null)
            for (PlannerTaskInput t : request.tasks()) {
                Map<String, Object> item = new LinkedHashMap<>();
                item.put("id", t.id());
                item.put("title", t.title());
                item.put("description", t.description());
                item.put("priority", t.priority() == null ? "MEDIUM" : t.priority().name());
                item.put("dueAt", t.dueAt() == null ? null : t.dueAt().toString());
                item.put("estimatedMinutes", t.estimatedMinutes() == null ? 30 : t.estimatedMinutes());
                item.put("status", t.status() == null ? "TODO" : t.status());
                tasks.add(item);
            }

        payload.put("tasks", tasks);

        return ApiResponse.success("Planner suggestions generated", planner.createPlan(payload));
    }
}