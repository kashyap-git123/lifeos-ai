package com.lifeosai.backend.ai.service;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.HttpHeaders;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.http.HttpStatus;
import java.util.Map;
@Service
public class AiPlannerClient {
 private final RestClient client;private final String internalToken;
 public AiPlannerClient(RestClient.Builder builder,@Value("${lifeos.ai.base-url}") String baseUrl,@Value("${lifeos.ai.internal-token:}") String internalToken){this.client=builder.baseUrl(baseUrl).build();this.internalToken=internalToken;}
 public Map<String,Object> createPlan(Map<String,Object> request){
  if(internalToken==null||internalToken.isBlank())throw new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE,"AI service authentication is not configured");
  try{Map<String,Object> result=client.post().uri("/internal/v1/planner/plan").header("X-Internal-Service-Token",internalToken).header(HttpHeaders.CONTENT_TYPE,"application/json").body(request).retrieve().body(new ParameterizedTypeReference<>(){});if(result==null)throw new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE,"AI service returned an empty response");return result;}
  catch(RestClientException ex){throw new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE,"The local AI planner is unavailable. Confirm the Python service and Ollama are running.",ex);}
 }
}
