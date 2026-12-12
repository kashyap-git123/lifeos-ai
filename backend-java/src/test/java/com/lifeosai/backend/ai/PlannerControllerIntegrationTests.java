package com.lifeosai.backend.ai;

import com.lifeosai.backend.ai.service.AiPlannerClient;
import com.lifeosai.backend.user.entity.User;
import com.lifeosai.backend.user.repository.UserRepository;

import org.junit.jupiter.api.Test;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.http.MediaType;
import org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;

import java.util.Map;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
class PlannerControllerIntegrationTests {

    @Autowired
    MockMvc mvc;

    @Autowired
    UserRepository users;

    @MockitoBean
    AiPlannerClient planner;

    @Test
    void forwardsAuthenticatedUserContextToPlanner() throws Exception {

        users.deleteAll();
        users.save(new User("planner@example.com", "hash", "Planner"));

        when(planner.createPlan(any())).thenReturn(
                Map.of(
                        "model", "test",
                        "provider", "mock",
                        "summary", "Proposed plan",
                        "requiresConfirmation", true,
                        "tasks", java.util.List.of()
                )
        );

        mvc.perform(
                post("/api/v1/planner/plan")
                        .with(user("planner@example.com"))
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"text\":\"Plan my day\",\"planningDate\":\"2026-12-12\",\"availableMinutes\":360,\"timezone\":\"Asia/Kolkata\",\"tasks\":[]}")
        )
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.model").value("test"))
                .andExpect(jsonPath("$.data.requiresConfirmation").value(true));
    }
}