package com.lifeosai.backend.task;

import java.util.Optional;

import static org.junit.jupiter.api.Assertions.assertEquals;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import static org.mockito.ArgumentMatchers.any;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import org.mockito.junit.jupiter.MockitoExtension;

import com.lifeosai.backend.task.dto.CreateTaskRequest;
import com.lifeosai.backend.task.dto.TaskResponse;
import com.lifeosai.backend.task.entity.Task;
import com.lifeosai.backend.task.entity.TaskPriority;
import com.lifeosai.backend.task.entity.TaskStatus;
import com.lifeosai.backend.task.repository.TaskRepository;
import com.lifeosai.backend.task.service.TaskService;
import com.lifeosai.backend.user.entity.User;
import com.lifeosai.backend.user.repository.UserRepository;

@ExtendWith(MockitoExtension.class)
class TaskServiceTests {

    @Mock
    TaskRepository tasks;

    @Mock
    UserRepository users;

    @InjectMocks
    TaskService service;

    @Test
    void createsTaskForOwner() {
        User owner = new User("alice@example.com", "hash", "Alice");

        when(users.findByEmailIgnoreCase("alice@example.com"))
                .thenReturn(Optional.of(owner));

        when(tasks.save(any(Task.class)))
                .thenAnswer(i -> i.getArgument(0));

        TaskResponse r = service.create(
                "alice@example.com",
                new CreateTaskRequest(
                        " Prepare roadmap ",
                        "Description",
                        TaskPriority.HIGH,
                        null
                )
        );

        assertEquals("Prepare roadmap", r.title());
        assertEquals(TaskStatus.TODO, r.status());
        assertEquals(TaskPriority.HIGH, r.priority());

        verify(tasks).save(any(Task.class));
    }

    @Test
    void defaultsPriorityToMedium() {
        User owner = new User("alice@example.com", "hash", "Alice");

        when(users.findByEmailIgnoreCase("alice@example.com"))
                .thenReturn(Optional.of(owner));

        when(tasks.save(any(Task.class)))
                .thenAnswer(i -> i.getArgument(0));

        assertEquals(
                TaskPriority.MEDIUM,
                service.create(
                        "alice@example.com",
                        new CreateTaskRequest("Prepare demo", null, null, null)
                ).priority()
        );
    }
}