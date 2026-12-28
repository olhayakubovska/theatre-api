# Theatre Reservation API

A Django REST Framework API for browsing theatre performances and booking tickets.

## Features

- Theatre catalogue: plays, actors, genres, halls, and performances.
- Email registration and JWT authentication.
- User-owned reservations and tickets with seat validation.
- Duplicate-seat prevention and automatic reservation expiration.
- Search, filtering, Swagger UI, and Django Admin.

## Run with Docker

Requires Docker. Create `.env` from `.env.example`, then run:

```bash
cp .env.example .env
docker compose up --build
```

## Access

- API: [http://localhost:8000/api/v1/](http://localhost:8000/api/v1/)
- Swagger: [http://localhost:8000/api/doc/swagger/](http://localhost:8000/api/doc/swagger/)
- Admin: [http://localhost:8000/admin/](http://localhost:8000/admin/)

## Public endpoints

Public catalogue GET endpoints (list and detail): `/api/v1/plays/`, `/api/v1/actors/`, `/api/v1/genres/`, `/api/v1/theatrehalls/`, `/api/v1/performances/`.

## Register and authenticate

1. Register: `POST /api/user/register/` with `{"email":"you@example.com","password":"your-password"}`.
2. Get tokens: `POST /api/user/token/` with the same credentials.
3. Use the `access` token: `Authorization: Bearer <access-token>`.
4. Renew it when needed: `POST /api/user/token/refresh/` with `{"refresh":"<refresh-token>"}`.

Reservations, tickets, and the user profile require authentication.

## Screenshots

![Browsable API root](https://raw.githubusercontent.com/olhayakubovska/theatre-api/develop/screenshots/api-root.png)

![Play catalogue](https://raw.githubusercontent.com/olhayakubovska/theatre-api/develop/screenshots/plays-list.png)

![Authentication required for reservations](https://raw.githubusercontent.com/olhayakubovska/theatre-api/develop/screenshots/reservation-401.png)

## Tests

```bash
docker compose exec app python manage.py test
```
