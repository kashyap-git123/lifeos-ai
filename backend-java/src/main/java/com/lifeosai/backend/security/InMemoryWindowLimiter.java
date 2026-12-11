package com.lifeosai.backend.security;
import java.time.Clock;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.concurrent.ConcurrentHashMap;
/** Sliding-window, per-process request limiter for the current single-instance deployment. */
public final class InMemoryWindowLimiter {
 private final ConcurrentHashMap<String,Deque<Long>> buckets=new ConcurrentHashMap<>();
 private final Clock clock;
 public InMemoryWindowLimiter(){this(Clock.systemUTC());}
 InMemoryWindowLimiter(Clock clock){this.clock=clock;}
 public boolean tryAcquire(String key,int limit,long windowMillis){
  if(limit<1||windowMillis<1)throw new IllegalArgumentException("Limit and window must be positive");
  long now=clock.millis();Deque<Long> events=buckets.computeIfAbsent(key,k->new ArrayDeque<>());
  synchronized(events){while(!events.isEmpty()&&now-events.peekFirst()>=windowMillis)events.removeFirst();if(events.size()>=limit)return false;events.addLast(now);}
  if((buckets.size()&1023)==0)buckets.entrySet().removeIf(e->{synchronized(e.getValue()){return e.getValue().isEmpty();}});
  return true;
 }
}