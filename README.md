# Course Platform

Simple course enrollment and lesson tracking system built with Django.

## What it does

- Students can sign up and log in
- Browse available courses
- Enroll in courses
- View lessons and track progress

## How to run

Install dependencies:

```
pip install -r requirements.txt
```

Setup database:

```
python manage.py migrate
```

Create admin user:

```
python manage.py createsuperuser
```

Start server:

```
python manage.py runserver
```

Open http://localhost:8000 in your browser.

## Using Docker

```
docker compose up --build
```

## Admin panel

Go to http://localhost:8000/admin to add courses and lessons.
