package com.lifeosai.backend.agents.service;

import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.client.RestClientResponseException;
import org.springframework.web.server.ResponseStatusException;

@Service
public class AgentClient {
    private final RestClient client;
    private final String token;

    public AgentClient(@Value("${lifeos.ai.base-url}") String baseUrl,
                       @Value("${lifeos.ai.internal-token:}") String token) {
        this.client = RestClient.builder().baseUrl(baseUrl).build();
        this.token = token;
    }

    public Object get(String path) {
        requireToken();
        try {
            return client.get().uri(path).header("X-Internal-Service-Token", token)
                    .retrieve().body(Object.class);
        } catch (RestClientException exception) {
            throw translate(exception);
        }
    }

    public Object post(String path, Map<String, Object> body) {
        requireToken();
        try {
            return client.post().uri(path).header("X-Internal-Service-Token", token)
                    .contentType(MediaType.APPLICATION_JSON).body(body)
                    .retrieve().body(Object.class);
        } catch (RestClientException exception) {
            throw translate(exception);
        }
    }

    private void requireToken() {
        if (token == null || token.isBlank()) {
            throw new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE,
                    "AI service authentication is not configured.");
        }
    }

    private ResponseStatusException translate(RestClientException exception) {
        if (exception instanceof RestClientResponseException response
                && response.getStatusCode().is4xxClientError()) {
            return new ResponseStatusException(response.getStatusCode(),
                    "The agent service rejected the request.", exception);
        }
        return new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE,
                "The AI agent service is unavailable. Check Python, PostgreSQL and Ollama.", exception);
    }
}
