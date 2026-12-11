# Phase 7 API — Authentication

All protected endpoints use Authorization: Bearer <JWT>.

## Register
POST /api/v1/auth/register
{"fullName":"Example User","email":"user@example.com","password":"StrongPassword!123"}
Returns a user summary. Duplicate email returns HTTP 409.

## Login
POST /api/v1/auth/login
{"email":"user@example.com","password":"StrongPassword!123"}
Returns tokenType, expiresIn, accessToken and user. Invalid credentials return a generic authentication error.

## Current user
GET /api/v1/users/me returns the authenticated user summary.
