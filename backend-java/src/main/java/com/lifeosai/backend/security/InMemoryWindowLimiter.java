package com.lifeosai.backend.security;

import java.time.Clock;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;

/**
 * Sliding-window, per-process request limiter for a single application instance.
 * The bucket cap prevents unbounded memory growth from attacker-controlled client identities.
 */
public final class InMemoryWindowLimiter {
    static final int MAX_BUCKETS = 10_000;
    private static final long CLEANUP_INTERVAL = 256;

    private final ConcurrentHashMap<String, Deque<Long>> buckets = new ConcurrentHashMap<>();
    private final AtomicLong operations = new AtomicLong();
    private final Clock clock;

    public InMemoryWindowLimiter() {
        this(Clock.systemUTC());
    }

    InMemoryWindowLimiter(Clock clock) {
        this.clock = clock;
    }

    public boolean tryAcquire(String key, int limit, long windowMillis) {
        if (key == null || key.isBlank() || limit < 1 || windowMillis < 1) {
            throw new IllegalArgumentException("Key, limit and window must be valid");
        }

        long now = clock.millis();
        if ((operations.incrementAndGet() & (CLEANUP_INTERVAL - 1)) == 0) {
            pruneExpired(now, windowMillis);
        }

        Deque<Long> events = buckets.get(key);
        if (events == null) {
            synchronized (buckets) {
                events = buckets.get(key);
                if (events == null) {
                    pruneExpired(now, windowMillis);
                    if (buckets.size() >= MAX_BUCKETS) {
                        return false;
                    }
                    events = new ArrayDeque<>();
                    buckets.put(key, events);
                }
            }
        }

        synchronized (events) {
            while (!events.isEmpty() && now - events.peekFirst() >= windowMillis) {
                events.removeFirst();
            }
            if (events.size() >= limit) {
                return false;
            }
            events.addLast(now);
            return true;
        }
    }

    private void pruneExpired(long now, long windowMillis) {
        buckets.entrySet().removeIf(entry -> {
            Deque<Long> events = entry.getValue();
            synchronized (events) {
                while (!events.isEmpty() && now - events.peekFirst() >= windowMillis) {
                    events.removeFirst();
                }
                return events.isEmpty();
            }
        });
    }
}
