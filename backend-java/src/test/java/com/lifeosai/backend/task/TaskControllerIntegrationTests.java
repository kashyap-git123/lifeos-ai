package com.lifeosai.backend.task;

import java.util.Map;

import static org.hamcrest.Matchers.greaterThan;
import static org.hamcrest.Matchers.hasSize;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import org.springframework.transaction.annotation.Transactional;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.lifeosai.backend.user.entity.User;
import com.lifeosai.backend.user.repository.UserRepository;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
@Transactional
class TaskControllerIntegrationTests {

    @Autowired
    MockMvc mvc;

    @Autowired
    UserRepository users;

    private final ObjectMapper mapper = new ObjectMapper();

    @BeforeEach
    void setup() {
        users.deleteAll();
        users.save(new User("alice@example.com", "hash", "Alice"));
        users.save(new User("bob@example.com", "hash", "Bob"));
    }

    @Test
    void createTask() throws Exception {
        String body = mapper.writeValueAsString(
                Map.of("title", "Build backend", "priority", "HIGH")
        );

        mvc.perform(
                post("/api/v1/tasks")
                        .with(user("alice@example.com"))
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(body)
        )
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.data.title").value("Build backend"));
    }

    @Test
    void rejectsBlankTitle() throws Exception {
        mvc.perform(
                post("/api/v1/tasks")
                        .with(user("alice@example.com"))
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"title\":\" \"}")
        )
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.errors", hasSize(greaterThan(0))));
    }

    @Test
    void rejectsMissingAuthentication() throws Exception {
        mvc.perform(get("/api/v1/tasks"))
                .andExpect(status().isUnauthorized());
    }

    @Test
    void isolatesTaskByOwner() throws Exception {
        String response = mvc.perform(
                post("/api/v1/tasks")
                        .with(user("alice@example.com"))
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"title\":\"Private\"}")
        )
                .andExpect(status().isCreated())
                .andReturn()
                .getResponse()
                .getContentAsString();

        long id = mapper.readTree(response)
                .path("data")
                .path("id")
                .asLong();

        mvc.perform(
                get("/api/v1/tasks/{id}", id)
                        .with(user("bob@example.com"))
        )
                .andExpect(status().isNotFound());
    }
}