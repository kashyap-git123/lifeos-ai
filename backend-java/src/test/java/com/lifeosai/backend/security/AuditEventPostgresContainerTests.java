package com.lifeosai.backend.security;

import org.flywaydb.core.Flyway;
import org.junit.jupiter.api.Test;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.datasource.DriverManagerDataSource;
import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import java.util.UUID;
import static org.junit.jupiter.api.Assertions.assertEquals;

@Testcontainers(disabledWithoutDocker = true)
class AuditEventPostgresContainerTests {
 @Container
 static final PostgreSQLContainer<?> postgres = new PostgreSQLContainer<>("pgvector/pgvector:pg17");

 @Test
 void appliesAllFlywayMigrationsAndPersistsAuditEvent() {
  var dataSource = new DriverManagerDataSource(postgres.getJdbcUrl(), postgres.getUsername(), postgres.getPassword());
  dataSource.setDriverClassName("org.postgresql.Driver");
  var flyway = Flyway.configure().dataSource(postgres.getJdbcUrl(), postgres.getUsername(), postgres.getPassword())
      .locations("classpath:db/migration").load();
  flyway.migrate();
  assertEquals(6, flyway.info().applied().length, "All six migrations, including V6 audit_events, should be applied.");

  var jdbc = new JdbcTemplate(dataSource);
  String requestId = UUID.randomUUID().toString();
  new AuditEventService(jdbc).record(requestId, "actor-hash", "GET", "/api/v1/tasks", 200, 12);
  assertEquals(1, jdbc.queryForObject("SELECT COUNT(*) FROM audit_events WHERE request_id=?", Integer.class, requestId));
 }
}
