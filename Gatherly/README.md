# Gatherly | Campus Event Registration and Management System

CCS3402 · Universiti Putra Malaysia · Integrated local release

Run this folder independently. The earlier root prototype uses a different schema and must not be mixed with this release. No existing database needs to be removed. The new database is gatherly.sqlite3.

## Quick start

On Windows install Python 3.12 with the Python launcher, extract the source and run start.bat. Keep the terminal open. If the browser opens before Django is ready, refresh http://127.0.0.1:8000/ after the server starts. Internet access is needed to install dependencies.

From a terminal inside this folder on macOS or Linux:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python manage.py migrate
    python manage.py seed_demo
    python manage.py runserver 127.0.0.1:8000 --noreload

The optional seed_demo command only populates an empty user table. It supplies fictional organizer and student accounts with the same local demonstration password Gather!Demo27. Dates are relative to the first seed. Use a new empty directory for a fresh rehearsal. For personal testing skip seed_demo, run python manage.py createsuperuser and use the signup form for students. DJANGO_SECRET_KEY may be provided by the environment. Otherwise sessions expire on server restart. The Windows launcher generates a local key. Do not expose this demonstration to the internet. Demo credentials are shared and the local file server is intended for development.

## Verification

    python manage.py check
    python manage.py makemigrations --check --dry-run
    python manage.py test -v 2

Tests use a separate database. In the browser, sign in as organizer to manage events, venues, categories, tags and registrations. Switch to student to book a place, cancel, restore or delete your own registration. The final available place in Design Critique is useful for a capacity check. Times use Asia/Kuala_Lumpur. Dashboard totals reflect your visible registrations. Event occupancy is campus-wide.

## Architecture

- web/index.html, styles.css, app.js, campus-api.js and favicon.svg form the same-origin client. No npm build is required.
- campus/urls.py binds the five resource viewsets and session endpoints. All API URLs end with a slash.
- events/views.py handles role checks and atomic writes. events/serializers.py validates changes. events/models.py and events/migrations define the schema. See docs/erd.png.
- GET /api/session/ returns a CSRF token. POST /api/signup/ takes username, email, password1 and password2. POST /api/login/ takes username and password. POST /api/logout/ ends the session. Send X-CSRFToken on writes and use the refreshed token after login.
- /api/events/, /api/registrations/, /api/venues/, /api/categories/ and /api/tags/ support GET and POST. Append an ID and slash for GET, PATCH and DELETE. Use ?search= for server filtering. GET /api/summary/ supplies counts.
- The browser uses the local data snapshot for interactive filters. Use navigation or reload to fetch other users' changes.

## Team responsibilities

| Member | Student | Scope |
|---|---|---|
| 1 | Sajit Abdoul · ES06493 | Gatherly frontend design, responsive layout, UI components and prototype |
| 2 | Yang Bochun · 231904 | Relational schema, ORM models, migration, ERD and database evaluation |
| 3 | Xue Mengjie · 231986 | Django controllers, authentication, API client, integration and release |
| 4 | Kong Lingsen · 226777 | Assigned functional and security verification, evidence review and report coordination |

Responsibility labels describe the work plan. A release commit from 231986-lab records the account uploading it. Each member should independently review and sign the contribution matrix and commit their own changes.

Dependencies: Django 5.2.12 and Django REST framework 3.16.1 with SQLite via Python. The interface adapts the group-supplied Gatherly prototype. Graphviz renders the ERD. No third-party CSS framework is loaded. Integration, tests and documentation were prepared with ChatGPT assistance.
