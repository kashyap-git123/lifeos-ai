package com.lifeosai.backend.security;

import java.time.Instant;
import java.util.Date;
import java.util.List;

import javax.crypto.SecretKey;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import io.jsonwebtoken.Claims;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.io.Decoders;
import io.jsonwebtoken.security.Keys;

@Service
public class JwtService {

    private final SecretKey key;
    private final long expirationSeconds;

    public JwtService(
            @Value("${lifeos.security.jwt.secret}") String secret,
            @Value("${lifeos.security.jwt.expiration-seconds:3600}") long expirationSeconds
    ) {
        if (secret == null || secret.isBlank())
            throw new IllegalStateException("LIFEOS_JWT_SECRET must be configured");

        try {
            key = Keys.hmacShaKeyFor(Decoders.BASE64.decode(secret));
        } catch (RuntimeException ex) {
            throw new IllegalStateException(
                    "LIFEOS_JWT_SECRET must be Base64 encoded and contain at least 256 bits",
                    ex
            );
        }

        this.expirationSeconds = expirationSeconds;
    }

    public String issue(String email, List<String> roles) {
        Instant now = Instant.now();

        return Jwts.builder()
                .subject(email)
                .claim("roles", roles)
                .issuedAt(Date.from(now))
                .expiration(Date.from(now.plusSeconds(expirationSeconds)))
                .signWith(key)
                .compact();
    }

    public Claims parse(String token) {
        return Jwts.parser()
                .verifyWith(key)
                .build()
                .parseSignedClaims(token)
                .getPayload();
    }

    public long getExpirationSeconds() {
        return expirationSeconds;
    }
}