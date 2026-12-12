package com.lifeosai.backend.task.entity;

import java.time.OffsetDateTime;

import com.lifeosai.backend.user.entity.User;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Index;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.PrePersist;
import jakarta.persistence.PreUpdate;
import jakarta.persistence.Table;

@Entity
@Table(
        name = "tasks",
        indexes = {
                @Index(name = "idx_tasks_user_id", columnList = "user_id"),
                @Index(name = "idx_tasks_status", columnList = "status"),
                @Index(name = "idx_tasks_due_at", columnList = "due_at")
        }
)
public class Task {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "user_id", nullable = false)
    private User owner;

    @Column(nullable = false, length = 255)
    private String title;

    @Column(columnDefinition = "TEXT")
    private String description;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 30)
    private TaskStatus status = TaskStatus.TODO;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 30)
    private TaskPriority priority = TaskPriority.MEDIUM;

    @Column(name = "due_at")
    private OffsetDateTime dueAt;

    @Column(name = "completed_at")
    private OffsetDateTime completedAt;

    @Column(name = "created_at", nullable = false, updatable = false)
    private OffsetDateTime createdAt;

    @Column(name = "updated_at", nullable = false)
    private OffsetDateTime updatedAt;

    protected Task() {}

    public Task(
            User owner,
            String title,
            String description,
            TaskPriority priority,
            OffsetDateTime dueAt
    ) {
        this.owner = owner;
        this.title = title;
        this.description = description;
        this.priority = priority == null ? TaskPriority.MEDIUM : priority;
        this.dueAt = dueAt;
        status = TaskStatus.TODO;
    }

    @PrePersist
    void onCreate() {
        var n = OffsetDateTime.now();
        createdAt = n;
        updatedAt = n;
        sync();
    }

    @PreUpdate
    void onUpdate() {
        updatedAt = OffsetDateTime.now();
        sync();
    }

    private void sync() {
        if (status == TaskStatus.COMPLETED && completedAt == null)
            completedAt = OffsetDateTime.now();
        else if (status != TaskStatus.COMPLETED)
            completedAt = null;
    }

    public void update(String t, String d, TaskPriority p, TaskStatus s, OffsetDateTime due) {
        title = t;
        description = d;
        priority = p;
        status = s;
        dueAt = due;
        sync();
    }

    public void updateStatus(TaskStatus s) {
        status = s;
        sync();
    }

    public Long getId() {
        return id;
    }

    public User getOwner() {
        return owner;
    }

    public String getTitle() {
        return title;
    }

    public String getDescription() {
        return description;
    }

    public TaskStatus getStatus() {
        return status;
    }

    public TaskPriority getPriority() {
        return priority;
    }

    public OffsetDateTime getDueAt() {
        return dueAt;
    }

    public OffsetDateTime getCompletedAt() {
        return completedAt;
    }

    public OffsetDateTime getCreatedAt() {
        return createdAt;
    }

    public OffsetDateTime getUpdatedAt() {
        return updatedAt;
    }
}