package com.lifeosai.backend.agents;

import com.lifeosai.backend.agents.service.AgentClient;
import com.lifeosai.backend.user.entity.User;
import com.lifeosai.backend.user.repository.UserRepository;
import org.junit.jupiter.api.BeforeEach;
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

import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
class AgentControllerIntegrationTests {
    @Autowired MockMvc mvc;
    @Autowired UserRepository users;
    @MockitoBean AgentClient agents;
    private Long ownerId;

    @BeforeEach
    void setUp() {
        users.deleteAll();
        ownerId = users.save(new User("agents@example.com", "hash", "Agent User")).getId();
    }

    @Test
    void rejectsUnauthenticatedAgentAccess() throws Exception {
        mvc.perform(get("/api/v1/agents/runs")).andExpect(status().isUnauthorized());
    }

    @Test
    void startsRunUsingServerDerivedOwnerId() throws Exception {
        when(agents.post(eq("/internal/v1/agents/runs?user_id=" + ownerId), anyMap()))
                .thenReturn(Map.of("id", "b8c1", "status", "COMPLETED"));
        mvc.perform(post("/api/v1/agents/runs").with(user("agents@example.com"))
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"goal\":\"Research my uploaded project notes\",\"agents\":[\"research\"]}"))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.data.status").value("COMPLETED"));
        verify(agents).post(eq("/internal/v1/agents/runs?user_id=" + ownerId), anyMap());
    }

    @Test
    void listsOnlyTheAuthenticatedUsersAgentRuns() throws Exception {
        when(agents.get("/internal/v1/agents/runs?user_id=" + ownerId))
                .thenReturn(List.of(Map.of("id", "run-1", "goal", "Research", "status", "COMPLETED")));
        mvc.perform(get("/api/v1/agents/runs").with(user("agents@example.com")))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data[0].goal").value("Research"));
        verify(agents).get("/internal/v1/agents/runs?user_id=" + ownerId);
    }

    @Test
    void approvalRequestUsesAuthenticatedOwner() throws Exception {
        when(agents.post(eq("/internal/v1/agents/runs/run-1/approval?user_id=" + ownerId), anyMap()))
                .thenReturn(Map.of("id", "run-1", "status", "COMPLETED"));
        mvc.perform(post("/api/v1/agents/runs/run-1/approval").with(user("agents@example.com"))
                        .contentType(MediaType.APPLICATION_JSON).content("{\"approved\":true}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.status").value("COMPLETED"));
    }
}
