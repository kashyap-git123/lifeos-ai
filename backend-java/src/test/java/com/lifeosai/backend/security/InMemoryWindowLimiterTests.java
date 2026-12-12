package com.lifeosai.backend.security;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;

import org.junit.jupiter.api.Test;

class InMemoryWindowLimiterTests {
    @Test
    void enforcesWindowLimit() {
        var clock = Clock.fixed(Instant.parse("2026-12-11T00:00:00Z"), ZoneOffset.UTC);
        var limiter = new InMemoryWindowLimiter(clock);
        assertTrue(limiter.tryAcquire("client", 2, 60_000));
        assertTrue(limiter.tryAcquire("client", 2, 60_000));
        assertFalse(limiter.tryAcquire("client", 2, 60_000));
    }

    @Test
    void isolatesClients() {
        var limiter = new InMemoryWindowLimiter();
        assertTrue(limiter.tryAcquire("a", 1, 60_000));
        assertTrue(limiter.tryAcquire("b", 1, 60_000));
    }

    @Test
    void rejectsInvalidArguments() {
        var limiter = new InMemoryWindowLimiter();
        assertThrows(IllegalArgumentException.class, () -> limiter.tryAcquire("a", 0, 60_000));
        assertThrows(IllegalArgumentException.class, () -> limiter.tryAcquire(" ", 1, 60_000));
    }

    @Test
    void boundsTheNumberOfClientBuckets() {
        var limiter = new InMemoryWindowLimiter();
        for (int index = 0; index < InMemoryWindowLimiter.MAX_BUCKETS; index++) {
            assertTrue(limiter.tryAcquire("client-" + index, 1, 60_000));
        }
        assertFalse(limiter.tryAcquire("one-more-client", 1, 60_000));
    }
}
