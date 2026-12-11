package com.lifeosai.backend.security;
import org.slf4j.Logger;import org.slf4j.LoggerFactory;import org.springframework.dao.DataAccessException;import org.springframework.jdbc.core.JdbcTemplate;import org.springframework.stereotype.Service;
/** Stores metadata only; callers must never pass bodies, credentials, query strings or raw PII. */
@Service public class AuditEventService {
 private static final Logger log=LoggerFactory.getLogger(AuditEventService.class);private final JdbcTemplate jdbc;
 public AuditEventService(JdbcTemplate jdbc){this.jdbc=jdbc;}
 public void record(String requestId,String actorHash,String method,String route,int status,long durationMs){
  try{jdbc.update("INSERT INTO audit_events(request_id,actor_hash,http_method,route,status_code,duration_ms,created_at) VALUES(?,?,?,?,?,?,now())",requestId,actorHash,method,route,status,durationMs);}
  catch(DataAccessException ex){log.error("audit_persistence_failed requestId={} status={}",requestId,status);}
 }
}