package com.lifeosai.backend.security;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import java.util.UUID;
import static org.junit.jupiter.api.Assertions.assertEquals;

@SpringBootTest
@ActiveProfiles("test")
class AuditEventServiceIntegrationTests {
 @Autowired AuditEventService audit;
 @Autowired JdbcTemplate jdbc;
 @Test void persistsMetadataOnlyAuditEvent() {
  String requestId=UUID.randomUUID().toString();
  audit.record(requestId,"actor-hash","GET","/api/v1/tasks",200,17);
  Integer count=jdbc.queryForObject("SELECT COUNT(*) FROM audit_events WHERE request_id=?",Integer.class,requestId);
  assertEquals(1,count);
 }
}
