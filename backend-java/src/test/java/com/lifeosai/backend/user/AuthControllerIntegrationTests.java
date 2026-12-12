package com.lifeosai.backend.user;
import tools.jackson.databind.ObjectMapper;import com.lifeosai.backend.role.entity.Role;import com.lifeosai.backend.role.repository.RoleRepository;import com.lifeosai.backend.user.repository.UserRepository;import org.junit.jupiter.api.BeforeEach;import org.junit.jupiter.api.Test;import org.springframework.beans.factory.annotation.Autowired;import org.springframework.boot.test.context.SpringBootTest;import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;import org.springframework.http.MediaType;import org.springframework.test.context.ActiveProfiles;import org.springframework.test.web.servlet.MockMvc;import java.util.Map;import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;
@SpringBootTest @AutoConfigureMockMvc @ActiveProfiles("test") class AuthControllerIntegrationTests{
 @Autowired MockMvc mvc;@Autowired ObjectMapper mapper;@Autowired RoleRepository roles;@Autowired UserRepository users;
 @BeforeEach void setup(){users.deleteAll();roles.deleteAll();roles.save(new Role("USER","Standard LifeOS user"));}
 @Test void registersAndLogsInWithJwt()throws Exception{
  String register=mapper.writeValueAsString(Map.of("fullName","Demo User","email","demo@example.com","password","StrongPassword!123"));
  mvc.perform(post("/api/v1/auth/register").contentType(MediaType.APPLICATION_JSON).content(register)).andExpect(status().isCreated()).andExpect(jsonPath("$.data.email").value("demo@example.com"));
  String login=mapper.writeValueAsString(Map.of("email","demo@example.com","password","StrongPassword!123"));
  String loginResponse=mvc.perform(post("/api/v1/auth/login").contentType(MediaType.APPLICATION_JSON).content(login)).andExpect(status().isOk()).andExpect(jsonPath("$.data.accessToken").isNotEmpty()).andExpect(jsonPath("$.data.user.roles[0]").value("USER")).andReturn().getResponse().getContentAsString();
  String token=mapper.readTree(loginResponse).path("data").path("accessToken").asText();
  mvc.perform(get("/api/v1/users/me").header("Authorization","Bearer "+token)).andExpect(status().isOk()).andExpect(jsonPath("$.data.email").value("demo@example.com"));
 }
 @Test void rejectsDuplicateRegistration()throws Exception{
  String body=mapper.writeValueAsString(Map.of("fullName","Demo User","email","demo@example.com","password","StrongPassword!123"));
  mvc.perform(post("/api/v1/auth/register").contentType(MediaType.APPLICATION_JSON).content(body)).andExpect(status().isCreated());
  mvc.perform(post("/api/v1/auth/register").contentType(MediaType.APPLICATION_JSON).content(body)).andExpect(status().isConflict());
 }
}
