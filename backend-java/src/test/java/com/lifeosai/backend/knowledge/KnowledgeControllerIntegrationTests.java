package com.lifeosai.backend.knowledge;

import com.lifeosai.backend.knowledge.service.KnowledgeClient;
import com.lifeosai.backend.user.entity.User;
import com.lifeosai.backend.user.repository.UserRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockMultipartFile;
import org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors;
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
class KnowledgeControllerIntegrationTests {
    @Autowired MockMvc mvc;
    @Autowired UserRepository users;
    @MockitoBean KnowledgeClient knowledge;
    private Long ownerId;

    @BeforeEach
    void setUp() {
        users.deleteAll();
        ownerId = users.save(new User("knowledge@example.com", "hash", "Knowledge User")).getId();
    }

    @Test
    void rejectsUnauthenticatedKnowledgeAccess() throws Exception {
        mvc.perform(get("/api/v1/knowledge/documents"))
                .andExpect(status().isUnauthorized());
    }

    @Test
    void uploadsThroughAuthenticatedOwnerContext() throws Exception {
        when(knowledge.upload(eq(ownerId), eq("notes.txt"), anyString(), any(byte[].class)))
                .thenReturn(Map.of("id", 11, "filename", "notes.txt", "status", "READY", "chunk_count", 2));
        var file = new MockMultipartFile("file", "notes.txt", "text/plain",
                "private project notes".getBytes());
        mvc.perform(multipart("/api/v1/knowledge/documents").file(file)
                        .with(user("knowledge@example.com")))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.data.id").value(11));
        verify(knowledge).upload(eq(ownerId), eq("notes.txt"), anyString(), any(byte[].class));
    }

    @Test
    void queryUsesAuthenticatedUserIdAndValidatedRequest() throws Exception {
        when(knowledge.query(ownerId, "What is RAG?", 6, false))
                .thenReturn(Map.of("answer", "RAG retrieves source passages.", "citations", List.of()));
        mvc.perform(post("/api/v1/knowledge/query").with(user("knowledge@example.com"))
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"query\":\"What is RAG?\",\"topK\":6,\"multiHop\":false}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data.answer").value("RAG retrieves source passages."));
        verify(knowledge).query(ownerId, "What is RAG?", 6, false);
    }

    @Test
    void listsOnlyTheAuthenticatedUsersKnowledge() throws Exception {
        when(knowledge.list(ownerId)).thenReturn(List.of(Map.of("id", 11, "filename", "notes.txt")));
        mvc.perform(get("/api/v1/knowledge/documents").with(user("knowledge@example.com")))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data[0].filename").value("notes.txt"));
        verify(knowledge).list(ownerId);
    }

    @Test
    void deletesOnlyThroughAuthenticatedOwnerContext() throws Exception {
        mvc.perform(delete("/api/v1/knowledge/documents/11").with(user("knowledge@example.com")))
                .andExpect(status().isNoContent());
        verify(knowledge).delete(ownerId, 11L);
    }
}
