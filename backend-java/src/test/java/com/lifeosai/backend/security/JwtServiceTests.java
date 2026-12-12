package com.lifeosai.backend.security;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import org.junit.jupiter.api.Test;

class JwtServiceTests {

    @Test
    void issuesAndParsesSignedToken() {
        var s = new JwtService(
                "MDEyMzQ1Njc4OWFiY2RlZjAxMjM0NTY3ODlhYmNkZWY=",
                3600
        );

        var c = s.parse(s.issue("person@example.com", List.of("USER")));

        assertEquals("person@example.com", c.getSubject());
        assertEquals(List.of("USER"), c.get("roles"));
    }
}