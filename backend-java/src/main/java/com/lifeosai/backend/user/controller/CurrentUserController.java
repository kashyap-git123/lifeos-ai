package com.lifeosai.backend.user.controller;

import java.security.Principal;

import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.lifeosai.backend.common.exception.ResourceNotFoundException;
import com.lifeosai.backend.common.response.ApiResponse;
import com.lifeosai.backend.user.dto.UserSummary;
import com.lifeosai.backend.user.repository.UserRepository;

@RestController
@RequestMapping("/api/v1/users")
public class CurrentUserController {

    private final UserRepository users;

    public CurrentUserController(UserRepository users) {
        this.users = users;
    }

    @GetMapping("/me")
    @Transactional(readOnly = true)
    public ApiResponse<UserSummary> me(Principal p) {
        var u = users.findByEmailIgnoreCase(p.getName())
                .orElseThrow(() -> new ResourceNotFoundException("User not found"));

        return ApiResponse.success("Current user retrieved", UserSummary.from(u));
    }
}