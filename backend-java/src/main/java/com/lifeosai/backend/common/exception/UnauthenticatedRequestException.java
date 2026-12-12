package com.lifeosai.backend.common.exception;

public class UnauthenticatedRequestException extends RuntimeException {

    public UnauthenticatedRequestException() {
        super("Authentication is required to access this resource");
    }
}