package com.lifeosai.backend.security;
import jakarta.servlet.FilterChain;import jakarta.servlet.ServletException;import jakarta.servlet.http.HttpServletRequest;import jakarta.servlet.http.HttpServletResponse;
import org.springframework.security.core.Authentication;import org.springframework.security.core.context.SecurityContextHolder;import org.springframework.web.filter.OncePerRequestFilter;
import java.io.IOException;
/** Applies conservative per-user/API and per-IP authentication throttles. */
public final class RateLimitFilter extends OncePerRequestFilter {
 private final InMemoryWindowLimiter limiter;private final int generalLimit;private final int authLimit;
 public RateLimitFilter(InMemoryWindowLimiter limiter,int generalLimit,int authLimit){this.limiter=limiter;this.generalLimit=generalLimit;this.authLimit=authLimit;}
 @Override protected void doFilterInternal(HttpServletRequest request,HttpServletResponse response,FilterChain chain)throws ServletException,IOException{
  String path=request.getRequestURI();if(path.startsWith("/actuator/health")){chain.doFilter(request,response);return;}
  boolean authPath=path.equals("/api/v1/auth/login")||path.equals("/api/v1/auth/register");
  Authentication auth=SecurityContextHolder.getContext().getAuthentication();
  String identity=authPath||auth==null||!auth.isAuthenticated()?request.getRemoteAddr():auth.getName();
  int limit=authPath?authLimit:generalLimit;String key=(authPath?"auth:":"api:")+identity;
  if(!limiter.tryAcquire(key,limit,60_000L)){response.setStatus(429);response.setHeader("Retry-After","60");response.setHeader("Cache-Control","no-store");response.setContentType("application/json");response.getWriter().write("{\"success\":false,\"message\":\"Too many requests. Please retry later.\"}");return;}
  chain.doFilter(request,response);
 }
}