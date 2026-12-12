package com.lifeosai.backend.user.dto;

public record AuthResponse(
        String tokenType,
        long expiresIn,
        String accessToken,
        UserSummary user
) {}