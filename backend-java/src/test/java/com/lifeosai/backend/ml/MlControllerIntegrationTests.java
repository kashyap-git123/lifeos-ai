package com.lifeosai.backend.ml;

import com.lifeosai.backend.agents.service.AgentClient;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import java.util.List;
import java.util.Map;

import static org.mockito.Mockito.*;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
class MlControllerIntegrationTests {
    @Autowired MockMvc mvc;
    @MockitoBean AgentClient ai;

    @Test
    void rejectsUnauthenticatedInsightsRequests() throws Exception {
        mvc.perform(get("/api/v1/ml/metrics")).andExpect(status().isUnauthorized());
    }

    @Test
    void exposesMetricsOnlyToAuthenticatedUsers() throws Exception {
        when(ai.get("/internal/v1/ml/metrics"))
                .thenReturn(Map.of("datasetRows", 1400, "modelVersion", "productivity-synthetic-v1"));
        mvc.perform(get("/api/v1/ml/metrics").with(user("ml@example.com")))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.datasetRows").value(1400));
        verify(ai).get("/internal/v1/ml/metrics");
    }

    @Test
    void validatesAndForwardsPredictionPayloadThroughInternalClient() throws Exception {
        when(ai.post(eq("/internal/v1/ml/predict"), anyMap()))
                .thenReturn(Map.of("completionProbability", 0.8, "predictedActualMinutes", 250.0));
        mvc.perform(post("/api/v1/ml/predict").with(user("ml@example.com"))
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"tasksPlanned":6,"focusHours":4.5,"interruptions":2,
                                 "overdueTasks":1,"estimatedMinutes":240,
                                 "previousCompletionRate":0.8}
                                """))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.completionProbability").value(0.8));
        verify(ai).post(eq("/internal/v1/ml/predict"), anyMap());
    }

    @Test
    void exposesClusterProfiles() throws Exception {
        when(ai.get("/internal/v1/ml/clusters"))
                .thenReturn(Map.of("profiles", List.of(Map.of("cluster", 0))));
        mvc.perform(get("/api/v1/ml/clusters").with(user("ml@example.com")))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.profiles[0].cluster").value(0));
    }
}
