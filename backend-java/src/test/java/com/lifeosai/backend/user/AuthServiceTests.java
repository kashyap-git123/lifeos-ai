package com.lifeosai.backend.user;

import java.util.Optional;

import static org.junit.jupiter.api.Assertions.assertEquals;
import org.junit.jupiter.api.Test;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.argThat;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;

import com.lifeosai.backend.role.entity.Role;
import com.lifeosai.backend.role.repository.RoleRepository;
import com.lifeosai.backend.security.JwtService;
import com.lifeosai.backend.user.dto.RegisterRequest;
import com.lifeosai.backend.user.entity.User;
import com.lifeosai.backend.user.repository.UserRepository;
import com.lifeosai.backend.user.service.AuthService;

class AuthServiceTests {

    @Test
    void registrationHashesPasswordAndAssignsRole() {
        UserRepository users = mock(UserRepository.class);
        RoleRepository roles = mock(RoleRepository.class);

        var encoder = new BCryptPasswordEncoder(4);

        when(users.existsByEmailIgnoreCase("person@example.com"))
                .thenReturn(false);

        when(roles.findByName("USER"))
                .thenReturn(Optional.of(new Role("USER", "Standard")));

        when(users.saveAndFlush(any(User.class)))
                .thenAnswer(i -> i.getArgument(0));

        var service = new AuthService(
                users,
                roles,
                encoder,
                new JwtService(
                        "MDEyMzQ1Njc4OWFiY2RlZjAxMjM0NTY3ODlhYmNkZWY=",
                        3600
                )
        );

        var result = service.register(
                new RegisterRequest(
                        "Person",
                        "PERSON@example.com",
                        "StrongPassword!123"
                )
        );

        assertEquals("person@example.com", result.email());

        verify(users).saveAndFlush(
                argThat(u -> encoder.matches("StrongPassword!123", u.getPasswordHash()))
        );
    }
}