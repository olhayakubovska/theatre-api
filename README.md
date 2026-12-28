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
- Register: `POST /api/user/register/`
- Get JWT: `POST /api/user/token/`

Send the returned token as `Authorization: Bearer <access-token>`. Catalogue endpoints are public; reservations and tickets require authentication.

## Public endpoints

These `GET` endpoints can be opened without signing in:

- `GET /api/v1/plays/` and `/api/v1/plays/{id}/`
- `GET /api/v1/actors/` and `/api/v1/actors/{id}/`
- `GET /api/v1/genres/` and `/api/v1/genres/{id}/`
- `GET /api/v1/theatrehalls/` and `/api/v1/theatrehalls/{id}/`
- `GET /api/v1/performances/` and `/api/v1/performances/{id}/`

## Screenshots

![Browsable API root](screenshots/api-root.png)

![Play catalogue](screenshots/plays-list.png)

![Authentication required for reservations](screenshots/reservation-401.png)

## Tests

```bash
docker compose exec app python manage.py test
```
