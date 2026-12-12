package com.lifeosai.backend.memory;

import com.lifeosai.backend.memory.service.MemoryClient;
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
class MemoryControllerIntegrationTests {
    @Autowired MockMvc mvc;
    @Autowired UserRepository users;
    @MockitoBean MemoryClient memory;
    private Long ownerId;

    @BeforeEach
    void setUp() {
        users.deleteAll();
        ownerId = users.save(new User("memory@example.com", "hash", "Memory User")).getId();
    }

    @Test
    void rejectsUnauthenticatedMemoryAccess() throws Exception {
        mvc.perform(get("/api/v1/memory/conversations")).andExpect(status().isUnauthorized());
    }

    @Test
    void listsConversationsUsingAuthenticatedOwner() throws Exception {
        when(memory.get("/internal/v1/memory/conversations?user_id=" + ownerId))
                .thenReturn(List.of(Map.of("id", 7, "title", "Private conversation")));
        mvc.perform(get("/api/v1/memory/conversations").with(user("memory@example.com")))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data[0].title").value("Private conversation"));
        verify(memory).get("/internal/v1/memory/conversations?user_id=" + ownerId);
    }

    @Test
    void createsConversationWithServerDerivedOwner() throws Exception {
        when(memory.post(eq("/internal/v1/memory/conversations?user_id=" + ownerId), anyMap()))
                .thenReturn(Map.of("id", 12, "title", "Planning"));
        mvc.perform(post("/api/v1/memory/conversations").with(user("memory@example.com"))
                        .contentType(MediaType.APPLICATION_JSON).content("{\"title\":\"Planning\"}"))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.data.id").value(12));
        verify(memory).post(eq("/internal/v1/memory/conversations?user_id=" + ownerId), anyMap());
    }

    @Test
    void sendsMessagesOnlyWithinAuthenticatedConversationOwner() throws Exception {
        when(memory.post(eq("/internal/v1/memory/conversations/7/messages?user_id=" + ownerId), anyMap()))
                .thenReturn(List.of(Map.of("id", 1, "role", "USER", "content", "Remember I prefer concise answers.")));
        mvc.perform(post("/api/v1/memory/conversations/7/messages").with(user("memory@example.com"))
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"content\":\"Remember I prefer concise answers.\"}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data[0].role").value("USER"));
    }

    @Test
    void deletesMemoryWithAuthenticatedOwnerContext() throws Exception {
        mvc.perform(delete("/api/v1/memory/memories/33").with(user("memory@example.com")))
                .andExpect(status().isNoContent());
        verify(memory).delete("/internal/v1/memory/memories/33?user_id=" + ownerId);
    }
}
