# Theatre Reservation API

A Django REST Framework API for browsing theatre performances and managing ticket reservations.

## Features

- Browse plays, actors, genres, halls, and performances.
- Authenticate with JWT.
- Create and manage personal reservations and tickets.
- Prevent duplicate seat reservations.
- Automatically expire overdue reservations.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## API and Admin

- API: `http://127.0.0.1:8000/api/v1/`
- Admin: `http://127.0.0.1:8000/admin/`
- JWT token: `POST http://127.0.0.1:8000/api/v1/token/`
- Refresh token: `POST http://127.0.0.1:8000/api/v1/token/refresh/`

Send credentials to the token endpoint:

```json
{
  "username": "YOUR_USERNAME",
  "password": "YOUR_PASSWORD"
}
```

Use the returned `access` token as a Bearer header:

```text
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Catalogue endpoints are public. Reservations and tickets require JWT authentication and can be accessed only by their owner.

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
