package com.lifeosai.backend.security;
import jakarta.servlet.FilterChain;import jakarta.servlet.ServletException;import jakarta.servlet.http.HttpServletRequest;import jakarta.servlet.http.HttpServletResponse;
import org.springframework.security.core.Authentication;import org.springframework.security.core.context.SecurityContextHolder;import org.springframework.web.filter.OncePerRequestFilter;
import java.io.IOException;import java.nio.charset.StandardCharsets;import java.security.MessageDigest;import java.util.HexFormat;import java.util.UUID;
/** Adds baseline response headers and writes a durable, metadata-only audit event. */
public final class AuditLogFilter extends OncePerRequestFilter {
 private final AuditEventService audit;public AuditLogFilter(AuditEventService audit){this.audit=audit;}
 @Override protected void doFilterInternal(HttpServletRequest request,HttpServletResponse response,FilterChain chain)throws ServletException,IOException{
  String requestId=UUID.randomUUID().toString();response.setHeader("X-Request-Id",requestId);response.setHeader("X-Content-Type-Options","nosniff");response.setHeader("X-Frame-Options","DENY");response.setHeader("Referrer-Policy","strict-origin-when-cross-origin");response.setHeader("Permissions-Policy","camera=(), microphone=(), geolocation=()");response.setHeader("Cache-Control","no-store");
  long started=System.nanoTime();
  try{chain.doFilter(request,response);}finally{
   Authentication auth=SecurityContextHolder.getContext().getAuthentication();String actor=auth==null||!auth.isAuthenticated()?"anonymous":auth.getName();
   String route=request.getRequestURI();if(route.length()>240)route=route.substring(0,240);
   audit.record(requestId,hash(actor),request.getMethod(),route,response.getStatus(),Math.max(0,(System.nanoTime()-started)/1_000_000));
  }
 }
 private static String hash(String value){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8)),0,12);}catch(Exception ex){return "unavailable";}}
}