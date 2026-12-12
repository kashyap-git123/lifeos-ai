package com.lifeosai.backend.knowledge.service;

import java.util.Map;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.server.ResponseStatusException;

@Service
public class KnowledgeClient {

    private final RestClient client;
    private final String token;

    public KnowledgeClient(
            @Value("${lifeos.ai.base-url}") String baseUrl,
            @Value("${lifeos.ai.internal-token:}") String token
    ) {
        this.client = RestClient.builder()
                .baseUrl(baseUrl)
                .build();

        this.token = token;
    }

    public Object post(String path, Map<String, Object> body) {
        if (token == null || token.isBlank())
            throw new ResponseStatusException(
                    HttpStatus.SERVICE_UNAVAILABLE,
                    "AI service authentication is not configured"
            );

        try {
            Object result = client.post()
                    .uri(path)
                    .header("X-Internal-Service-Token", token)
                    .header(HttpHeaders.CONTENT_TYPE, "application/json")
                    .body(body)
                    .retrieve()
                    .body(Object.class);

            if (result == null)
                throw new ResponseStatusException(
                        HttpStatus.SERVICE_UNAVAILABLE,
                        "AI service returned an empty response"
                );

            return result;

        } catch (RestClientException ex) {
            throw new ResponseStatusException(
                    HttpStatus.SERVICE_UNAVAILABLE,
                    "Knowledge service unavailable. Confirm PostgreSQL, Python and Ollama embedding model.",
                    ex
            );
        }
    }

    public Object get(String path) {
        if (token == null || token.isBlank())
            throw new ResponseStatusException(
                    HttpStatus.SERVICE_UNAVAILABLE,
                    "AI service authentication is not configured"
            );

        try {
            return client.get()
                    .uri(path)
                    .header("X-Internal-Service-Token", token)
                    .retrieve()
                    .body(Object.class);

        } catch (RestClientException ex) {
            throw new ResponseStatusException(
                    HttpStatus.SERVICE_UNAVAILABLE,
                    "Knowledge service unavailable.",
                    ex
            );
        }
    }

    public void delete(String path) {
        if (token == null || token.isBlank())
            throw new ResponseStatusException(
                    HttpStatus.SERVICE_UNAVAILABLE,
                    "AI service authentication is not configured"
            );

        try {
            client.delete()
                    .uri(path)
                    .header("X-Internal-Service-Token", token)
                    .retrieve()
                    .toBodilessEntity();

        } catch (RestClientException ex) {
            throw new ResponseStatusException(
                    HttpStatus.SERVICE_UNAVAILABLE,
                    "Knowledge service unavailable.",
                    ex
            );
        }
    }
}