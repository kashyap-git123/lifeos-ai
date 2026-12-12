package com.lifeosai.backend.task.controller;

import java.security.Principal;

import org.springframework.data.domain.Sort;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.lifeosai.backend.common.exception.UnauthenticatedRequestException;
import com.lifeosai.backend.common.response.ApiResponse;
import com.lifeosai.backend.common.response.PageResponse;
import com.lifeosai.backend.task.dto.CreateTaskRequest;
import com.lifeosai.backend.task.dto.TaskResponse;
import com.lifeosai.backend.task.dto.UpdateTaskRequest;
import com.lifeosai.backend.task.dto.UpdateTaskStatusRequest;
import com.lifeosai.backend.task.entity.TaskPriority;
import com.lifeosai.backend.task.entity.TaskStatus;
import com.lifeosai.backend.task.service.TaskService;

import jakarta.validation.Valid;

@RestController
@RequestMapping("/api/v1/tasks")
public class TaskController {

    private final TaskService service;

    public TaskController(TaskService service) {
        this.service = service;
    }

    @PostMapping
    public ResponseEntity<ApiResponse<TaskResponse>> create(
            Principal p,
            @Valid @RequestBody CreateTaskRequest r
    ) {
        var result = service.create(email(p), r);

        return ResponseEntity.status(HttpStatus.CREATED)
                .body(ApiResponse.success("Task created successfully", result));
    }

    @GetMapping
    public ApiResponse<PageResponse<TaskResponse>> list(
            Principal p,
            @RequestParam(required = false) TaskStatus status,
            @RequestParam(required = false) TaskPriority priority,
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "10") int size,
            @RequestParam(defaultValue = "createdAt") String sortBy,
            @RequestParam(defaultValue = "DESC") Sort.Direction direction
    ) {
        return ApiResponse.success(
                "Tasks retrieved successfully",
                PageResponse.from(service.list(email(p), status, priority, page, size, sortBy, direction))
        );
    }

    @GetMapping("/{taskId}")
    public ApiResponse<TaskResponse> get(Principal p, @PathVariable Long taskId) {
        return ApiResponse.success(
                "Task retrieved successfully",
                service.get(email(p), taskId)
        );
    }

    @PutMapping("/{taskId}")
    public ApiResponse<TaskResponse> update(
            Principal p,
            @PathVariable Long taskId,
            @Valid @RequestBody UpdateTaskRequest r
    ) {
        return ApiResponse.success(
                "Task updated successfully",
                service.update(email(p), taskId, r)
        );
    }

    @PatchMapping("/{taskId}/status")
    public ApiResponse<TaskResponse> status(
            Principal p,
            @PathVariable Long taskId,
            @Valid @RequestBody UpdateTaskStatusRequest r
    ) {
        return ApiResponse.success(
                "Task status updated successfully",
                service.updateStatus(email(p), taskId, r.status())
        );
    }

    @DeleteMapping("/{taskId}")
    public ResponseEntity<Void> delete(Principal p, @PathVariable Long taskId) {
        service.delete(email(p), taskId);
        return ResponseEntity.noContent().build();
    }

    private String email(Principal p) {
        if (p == null || p.getName() == null || p.getName().isBlank())
            throw new UnauthenticatedRequestException();

        return p.getName();
    }
}