# API Documentation

Base URL during local development:

    http://127.0.0.1:8000/api/

## Account endpoints

Base path: /api/accounts/

| Method | Endpoint | Purpose |
|---|---|---|
| POST | register/ | Register participant |
| POST | login/ | Participant login |
| GET, PATCH | profile/ | Read or update profile |
| POST | otp/request/ | Request OTP |
| POST | otp/verify/ | Verify OTP |
| POST | recovery/request/ | Request account recovery |
| POST | recovery/verify/ | Verify recovery |
| POST | recovery/complete/ | Complete recovery |
| POST | change-participant-id/ | Change participant ID |
| POST | change-password/ | Change password |

## Competition endpoints

Base path: /api/competitions/

| Method | Endpoint | Purpose |
|---|---|---|
| POST | create/ | Create competition |
| POST | join/ | Join competition |
| POST | start/ | Start together-mode competition |
| POST | start-individual/ | Start individual participant timer |
| POST | submit-result/ | Submit participant result |
| POST | finalize/ | Finalize competition |
| GET | {room_code}/participants/ | Retrieve room participants |
| GET | {room_code}/leaderboard/ | Retrieve competition results |
| POST | speed-decision/ | Record speed decision |
| POST | review-result/ | Review a result |
| GET | conductor-history/ | Retrieve conductor history |

## Authentication
Authenticated requests use the Django REST Framework token format:

    Authorization: Token YOUR_TOKEN

## Request and response details
The endpoint paths above are taken from the current Django URL configuration. Refer to the corresponding views and serializers for exact request fields, permissions, validation rules and response formats.

## Important
Do not assume that every endpoint is publicly accessible. Authentication and authorization depend on the individual view.
