package com.lifeosai.backend.user.dto;

import java.util.List;

import com.lifeosai.backend.user.entity.User;

public record UserSummary(
        Long id,
        String fullName,
        String email,
        List<String> roles
) {

    public static UserSummary from(User u) {
        return new UserSummary(
                u.getId(),
                u.getFullName(),
                u.getEmail(),
                u.getRoles().stream()
                        .map(r -> r.getName())
                        .sorted()
                        .toList()
        );
    }
}