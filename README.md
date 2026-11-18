# PisoFix

PisoFix helps computer shop owners keep records of their PCs, log problems, and track repairs and maintenance.

This is **Project Development 1: Account Feature** (registration, login/logout, role-based dashboards, profile).

**Stack:** Django (templates for the frontend) and PostgreSQL / Supabase. No SQLite.

## Roles

| Role | Dashboard | Notes |
|------|-----------|-------|
| Shop Owner | `/dashboard/owner/` | Needs the owner access code (`OWNER_SIGNUP_CODE`) to register. |
| Technician | `/dashboard/technician/` | Default role. |

A Technician who types the owner URL (and the other way round) is sent back to their own dashboard with a message. Accounts created with `createsuperuser` automatically become Shop Owners.

## Setup

```bash
git clone <your-repo-url>
cd PisoFix-Aguirre-Rainer-G7

python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # macOS / Linux

pip install -r requirements.txt

cp .env.example .env             # Windows: copy .env.example .env
# edit .env: SECRET_KEY, DATABASE_URL, OWNER_SIGNUP_CODE

python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/.

### Database

Set `DATABASE_URL` in `.env`:

- Local PostgreSQL: `postgres://postgres:password@localhost:5432/pisofix` (create the `pisofix` database first).
- Supabase: Project Settings > Database > Connection string > URI. Keep `?sslmode=require` at the end.

The app refuses to start if `DATABASE_URL` is missing or is not PostgreSQL.

### Generate a SECRET_KEY

```bash
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

## Tests

```bash
python manage.py test accounts
```

The test runner creates and drops its own `test_...` database, so the database user needs the `CREATEDB` permission (local Postgres). On Supabase, run tests against a local Postgres instead.

## Pages

| URL | Access |
|-----|--------|
| `/register/`, `/login/` | Logged-out users (logged-in users are redirected to their dashboard) |
| `/logout/` | POST only |
| `/dashboard/` | Logged in; redirects to the role dashboard |
| `/dashboard/owner/` | Shop Owner only |
| `/dashboard/technician/` | Technician only |
| `/profile/`, `/profile/edit/` | Logged in; always the current user's own profile |
