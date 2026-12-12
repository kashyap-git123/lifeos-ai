package com.lifeosai.backend.user.controller;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import com.lifeosai.backend.common.response.ApiResponse;
import com.lifeosai.backend.user.dto.AuthResponse;
import com.lifeosai.backend.user.dto.LoginRequest;
import com.lifeosai.backend.user.dto.RegisterRequest;
import com.lifeosai.backend.user.dto.UserSummary;
import com.lifeosai.backend.user.service.AuthService;

import jakarta.validation.Valid;

@RestController
@RequestMapping("/api/v1/auth")
public class AuthController {

    private final AuthService auth;

    public AuthController(AuthService auth) {
        this.auth = auth;
    }

    @PostMapping("/register")
    @ResponseStatus(HttpStatus.CREATED)
    public ApiResponse<UserSummary> register(@Valid @RequestBody RegisterRequest r) {
        return ApiResponse.success("Account created successfully", auth.register(r));
    }

    @PostMapping("/login")
    public ApiResponse<AuthResponse> login(@Valid @RequestBody LoginRequest r) {
        return ApiResponse.success("Signed in successfully", auth.login(r));
    }
}