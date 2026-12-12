package com.lifeosai.backend.knowledge.service;

import java.util.List;
import java.util.Map;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.client.RestClientResponseException;
import org.springframework.web.server.ResponseStatusException;

@Service
public class KnowledgeClient {
    private final RestClient client;
    private final String internalToken;

    public KnowledgeClient(
            @Value("${lifeos.ai.base-url}") String baseUrl,
            @Value("${lifeos.ai.internal-token:}") String internalToken) {
        this.client = RestClient.builder().baseUrl(baseUrl).build();
        this.internalToken = internalToken;
    }

    public Map<String, Object> upload(long userId, String filename, byte[] bytes) {
        var resource = new ByteArrayResource(bytes) {
            @Override public String getFilename() { return filename; }
        };
        var fileHeaders = new HttpHeaders();
        fileHeaders.setContentType(MediaType.APPLICATION_OCTET_STREAM);
        var multipart = new LinkedMultiValueMap<String, Object>();
        multipart.add("file", new HttpEntity<>(resource, fileHeaders));
        requireToken();
        try {
            return client.post().uri("/internal/v1/knowledge/documents?user_id=" + userId)
                    .header("X-Internal-Service-Token", internalToken)
                    .contentType(MediaType.MULTIPART_FORM_DATA).body(multipart)
                    .retrieve().body(new ParameterizedTypeReference<>() {});
        } catch (RestClientException exception) {
            throw unavailable(exception);
        }
    }

    public List<Map<String, Object>> list(long userId) {
        requireToken();
        try {
            return client.get().uri("/internal/v1/knowledge/documents?user_id=" + userId)
                    .header("X-Internal-Service-Token", internalToken)
                    .retrieve().body(new ParameterizedTypeReference<>() {});
        } catch (RestClientException exception) { throw unavailable(exception); }
    }

    public void delete(long userId, long documentId) {
        requireToken();
        try {
            client.delete().uri("/internal/v1/knowledge/documents/" + documentId + "?user_id=" + userId)
                    .header("X-Internal-Service-Token", internalToken).retrieve().toBodilessEntity();
        } catch (RestClientException exception) { throw unavailable(exception); }
    }

    public Map<String, Object> query(long userId, String query, int topK, boolean multiHop) {
        var payload = Map.<String, Object>of("query", query, "top_k", topK, "multi_hop", multiHop);
        requireToken();
        try {
            return client.post().uri("/internal/v1/knowledge/query?user_id=" + userId)
                    .header("X-Internal-Service-Token", internalToken)
                    .contentType(MediaType.APPLICATION_JSON).body(payload)
                    .retrieve().body(new ParameterizedTypeReference<>() {});
        } catch (RestClientException exception) { throw unavailable(exception); }
    }

    private void requireToken() {
        if (internalToken == null || internalToken.isBlank()) {
            throw new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE,
                    "AI service authentication is not configured.");
        }
    }

    private ResponseStatusException unavailable(RestClientException exception) {
        if (exception instanceof RestClientResponseException response
                && response.getStatusCode().is4xxClientError()) {
            return new ResponseStatusException(response.getStatusCode(),
                    "The knowledge service rejected the request. Check the file type, size or document ID.", exception);
        }
        return new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE,
                "The private knowledge service is unavailable. Check Python, PostgreSQL and Ollama.", exception);
    }
}
