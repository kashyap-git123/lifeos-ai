package com.lifeosai.backend.common.exception;

import java.time.OffsetDateTime;
import java.util.List;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import jakarta.validation.ConstraintViolationException;

@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ApiErrorResponse> validation(MethodArgumentNotValidException e) {
        var errors = e.getBindingResult()
                .getFieldErrors()
                .stream()
                .map(x -> new ApiErrorResponse.FieldErrorDetail(
                        x.getField(),
                        x.getDefaultMessage() == null ? "Invalid value" : x.getDefaultMessage()
                ))
                .toList();

        return error(HttpStatus.BAD_REQUEST, "Validation failed", errors);
    }

    @ExceptionHandler(ConstraintViolationException.class)
    public ResponseEntity<ApiErrorResponse> constraint(ConstraintViolationException e) {
        return error(
                HttpStatus.BAD_REQUEST,
                "Validation failed",
                List.of(new ApiErrorResponse.FieldErrorDetail("request", e.getMessage()))
        );
    }

    @ExceptionHandler(ResourceNotFoundException.class)
    public ResponseEntity<ApiErrorResponse> missing(ResourceNotFoundException e) {
        return error(HttpStatus.NOT_FOUND, e.getMessage(), List.of());
    }

    @ExceptionHandler(UnauthenticatedRequestException.class)
    public ResponseEntity<ApiErrorResponse> unauthenticated(UnauthenticatedRequestException e) {
        return error(HttpStatus.UNAUTHORIZED, e.getMessage(), List.of());
    }

    @ExceptionHandler(IllegalArgumentException.class)
    public ResponseEntity<ApiErrorResponse> badRequest(IllegalArgumentException e) {
        return error(HttpStatus.BAD_REQUEST, e.getMessage(), List.of());
    }

    private ResponseEntity<ApiErrorResponse> error(
            HttpStatus s,
            String m,
            List<ApiErrorResponse.FieldErrorDetail> errors
    ) {
        return ResponseEntity.status(s)
                .body(new ApiErrorResponse(false, m, errors, OffsetDateTime.now()));
    }
}