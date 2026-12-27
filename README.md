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

## Tests

```bash
python manage.py test
```
