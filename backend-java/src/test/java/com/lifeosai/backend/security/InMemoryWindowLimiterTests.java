package com.lifeosai.backend.security;
import org.junit.jupiter.api.Test;import java.time.Clock;import java.time.Instant;import java.time.ZoneOffset;import static org.junit.jupiter.api.Assertions.*;
class InMemoryWindowLimiterTests{
 @Test void enforcesWindowLimit(){var c=Clock.fixed(Instant.parse("2026-12-11T00:00:00Z"),ZoneOffset.UTC);var l=new InMemoryWindowLimiter(c);assertTrue(l.tryAcquire("client",2,60000));assertTrue(l.tryAcquire("client",2,60000));assertFalse(l.tryAcquire("client",2,60000));}
 @Test void isolatesClients(){var l=new InMemoryWindowLimiter();assertTrue(l.tryAcquire("a",1,60000));assertTrue(l.tryAcquire("b",1,60000));}
 @Test void rejectsInvalidLimit(){var l=new InMemoryWindowLimiter();assertThrows(IllegalArgumentException.class,()->l.tryAcquire("a",0,60000));}
}