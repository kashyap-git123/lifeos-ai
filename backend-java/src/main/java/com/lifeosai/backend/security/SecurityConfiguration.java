package com.lifeosai.backend.security;
import org.springframework.http.HttpStatus;import org.springframework.security.web.authentication.HttpStatusEntryPoint;import org.springframework.context.annotation.Bean;import org.springframework.context.annotation.Configuration;import org.springframework.http.HttpMethod;import org.springframework.security.config.annotation.method.configuration.EnableMethodSecurity;import org.springframework.security.config.annotation.web.builders.HttpSecurity;import org.springframework.security.config.http.SessionCreationPolicy;import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;import org.springframework.security.crypto.password.PasswordEncoder;import org.springframework.security.web.SecurityFilterChain;import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;
@Configuration @EnableMethodSecurity public class SecurityConfiguration {
 @Bean PasswordEncoder passwordEncoder(){return new BCryptPasswordEncoder(12);}
 @Bean InMemoryWindowLimiter inMemoryWindowLimiter(){return new InMemoryWindowLimiter();}
 @Bean SecurityFilterChain securityFilterChain(HttpSecurity http,JwtAuthenticationFilter jwtFilter,InMemoryWindowLimiter limiter,AuditEventService audit)throws Exception{
  RateLimitFilter rateLimitFilter=new RateLimitFilter(limiter,120,10);AuditLogFilter auditLogFilter=new AuditLogFilter(audit);
  return http.csrf(csrf->csrf.disable()).sessionManagement(s->s.sessionCreationPolicy(SessionCreationPolicy.STATELESS)).exceptionHandling(e->e.authenticationEntryPoint(new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED)))
   .authorizeHttpRequests(a->a.requestMatchers("/actuator/health","/api/v1/auth/register","/api/v1/auth/login").permitAll()
    .requestMatchers(HttpMethod.OPTIONS,"/**").permitAll().requestMatchers("/api/v1/admin/**").hasRole("ADMIN").anyRequest().authenticated())
   .addFilterBefore(jwtFilter,UsernamePasswordAuthenticationFilter.class)
   .addFilterAfter(rateLimitFilter,JwtAuthenticationFilter.class)
   .addFilterAfter(auditLogFilter,RateLimitFilter.class).build();
 }
}