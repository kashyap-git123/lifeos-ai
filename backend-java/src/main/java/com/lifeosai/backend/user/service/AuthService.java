package com.lifeosai.backend.user.service;

import java.util.Locale;

import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.http.HttpStatus;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import com.lifeosai.backend.common.exception.ResourceNotFoundException;
import com.lifeosai.backend.role.repository.RoleRepository;
import com.lifeosai.backend.security.JwtService;
import com.lifeosai.backend.user.dto.AuthResponse;
import com.lifeosai.backend.user.dto.LoginRequest;
import com.lifeosai.backend.user.dto.RegisterRequest;
import com.lifeosai.backend.user.dto.UserSummary;
import com.lifeosai.backend.user.entity.User;
import com.lifeosai.backend.user.repository.UserRepository;

@Service
public class AuthService {

    private final UserRepository users;
    private final RoleRepository roles;
    private final PasswordEncoder passwords;
    private final JwtService jwt;

    public AuthService(
            UserRepository users,
            RoleRepository roles,
            PasswordEncoder passwords,
            JwtService jwt
    ) {
        this.users = users;
        this.roles = roles;
        this.passwords = passwords;
        this.jwt = jwt;
    }

    @Transactional
    public UserSummary register(RegisterRequest r) {
        String email = r.email().trim().toLowerCase(Locale.ROOT);

        if (users.existsByEmailIgnoreCase(email))
            throw new ResponseStatusException(
                    HttpStatus.CONFLICT,
                    "An account with this email already exists"
            );

        var role = roles.findByName("USER")
                .orElseThrow(() -> new ResourceNotFoundException("Default USER role is not configured"));

        User u = new User(
                email,
                passwords.encode(r.password()),
                r.fullName().trim()
        );

        u.addRole(role);

        try {
            return UserSummary.from(users.saveAndFlush(u));
        } catch (DataIntegrityViolationException ex) {
            throw new ResponseStatusException(
                    HttpStatus.CONFLICT,
                    "An account with this email already exists"
            );
        }
    }

    @Transactional(readOnly = true)
    public AuthResponse login(LoginRequest r) {
        User u = users.findByEmailIgnoreCase(r.email().trim())
                .orElseThrow(() -> new BadCredentialsException("Invalid email or password"));

        if (!u.isEnabled() || !passwords.matches(r.password(), u.getPasswordHash()))
            throw new BadCredentialsException("Invalid email or password");

        var names = u.getRoles().stream()
                .map(x -> x.getName())
                .sorted()
                .toList();

        return new AuthResponse(
                "Bearer",
                jwt.getExpirationSeconds(),
                jwt.issue(u.getEmail(), names),
                UserSummary.from(u)
        );
    }
}