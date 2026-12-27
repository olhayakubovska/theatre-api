# Theatre Reservation API

A Django REST Framework API for theatre catalogues, performances, JWT authentication, and ticket reservations.

## Features

- Browse plays, actors, genres, theatre halls, and performances.
- Register users by email and authenticate with JWT.
- Manage the current user's profile and password.
- Create and manage personal reservations and tickets.
- Validate theatre hall seats and prevent duplicate reservations.
- Automatically expire overdue reservations and release tickets.
- Filter and search plays and performances.
- Use Swagger/OpenAPI documentation.
- Run PostgreSQL with Docker Compose.

## Run locally

PostgreSQL must be running and configured in `.env`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Run with Docker

Docker must be installed.

```bash
cp .env.example .env
docker compose build
docker compose up
```

The API is available at `http://127.0.0.1:8000/api/v1/` and PostgreSQL uses Docker volume `postgres_data`.

## API and Admin

- API: `http://127.0.0.1:8000/api/v1/`
- Swagger: `http://127.0.0.1:8000/api/doc/swagger/`
- OpenAPI schema: `http://127.0.0.1:8000/api/schema/`
- Django Admin: `http://127.0.0.1:8000/admin/`

## Getting access

Register a user with email and password:

```text
POST /api/user/register/
```

Get a JWT access token:

```text
POST /api/user/token/
```

Refresh or verify a token:

```text
POST /api/user/token/refresh/
POST /api/user/token/verify/
```

Manage the current authenticated user:

```text
GET/PATCH /api/user/me/
```

Use the returned access token:

```text
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Catalogue endpoints are public. Reservations and tickets require JWT authentication.

## Tests

```bash
python manage.py test
```

## Screenshots

### API Root

![API Root](screenshots/api-root.png)

### Play List

![Play List](screenshots/plays-list.png)

### JWT Protection

![Unauthorized reservation access](screenshots/reservation-401.png)
