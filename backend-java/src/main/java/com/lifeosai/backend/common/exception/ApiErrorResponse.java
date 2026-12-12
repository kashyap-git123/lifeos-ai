package com.lifeosai.backend.common.exception;

import java.time.OffsetDateTime;
import java.util.List;

public record ApiErrorResponse(
        boolean success,
        String message,
        List<FieldErrorDetail> errors,
        OffsetDateTime timestamp
) {

    public record FieldErrorDetail(
            String field,
            String message
    ) {}
}