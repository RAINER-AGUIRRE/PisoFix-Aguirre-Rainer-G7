# PisoFix — PC Management System

PisoFix is a Django-based web application for a computer shop. The deployed release provides account management and PC inventory/status management for Shop Owners and Technicians.

## Live System and Repository

- **Live deployment:** https://pisofix-aguirre-rainer-g7.onrender.com
- **GitHub repository:** https://github.com/RAINER-AGUIRRE/PisoFix-Aguirre-Rainer-G7
- **Deployment platform:** Render
- **Database host:** Supabase PostgreSQL
- **Production branch:** `main`

## Implemented Features in the Deployed Release

### 1. Account Management

- User registration and login/logout.
- Django password hashing and password validation.
- Two application roles: **Shop Owner** and **Technician**.
- Role-specific dashboards.
- View and edit the signed-in user's profile.
- Shop Owner registration protected by the `OWNER_SIGNUP_CODE` environment variable.

### 2. PC Management

- Register a PC with its name and hardware/software specifications.
- View the PC list and individual PC details.
- Search PC records by name, processor, or operating system.
- Filter PC records by status.
- Edit PC information and status according to role permissions.
- Delete PC records when permitted.
- Dashboard counts for total PCs, Working, Needs attention, and Under repair.
- Paginated PC list.

PC information includes PC name, processor, RAM (GB), storage, optional graphics card, optional operating system, optional purchase date, status, and notes.

### 3. Roles and Access Rules

| Capability | Shop Owner | Technician |
|---|---|---|
| Open role-specific dashboard | Yes | Yes |
| View PC records | All PC records | Only PCs created by that technician |
| Add a PC | Yes | Yes |
| View permitted PC details | Yes | Yes |
| Edit PC records | Any PC | Only PCs created by that technician |
| Delete PC records | Yes | No |
| View own profile | Yes | Yes |
| Edit own profile | Yes | Yes |

Access is enforced by the Django views and permission checks. A technician cannot view another user's PC through the normal PC list/detail routes.

## Current Limitations and Future Work

The current deployed release does **not** implement Problem Reports or Maintenance Records. These menu items appear as unavailable/“soon” placeholders in the interface. There are no active report or maintenance workflows in this release. Do not present these as completed features during a demonstration or evaluation. Confirm that these items are outside the approved core scope; if either is required by the approved SRS, implement it before final acceptance rather than listing it only as future work.

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.14.10, Django 5.2 |
| Frontend | Django Templates, HTML, CSS |
| Database | PostgreSQL hosted by Supabase |
| Database URL parsing | `dj-database-url` |
| PostgreSQL driver | Psycopg 3 |
| Environment loading (local development) | `python-dotenv` |
| Static file serving | WhiteNoise |
| Production application server | Gunicorn |
| Version control | Git and GitHub |

SQLite is not used as the production database. The Django settings require a PostgreSQL `DATABASE_URL` and reject a non-PostgreSQL database engine.

## Local Development Setup

### Requirements

- Python 3.14.10 (see `.python-version`)
- PostgreSQL
- Git
- A code editor such as Visual Studio Code

### 1. Clone the repository

```bash
git clone https://github.com/RAINER-AGUIRRE/PisoFix-Aguirre-Rainer-G7.git
cd PisoFix-Aguirre-Rainer-G7
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure local environment variables

Copy the example file:

```powershell
Copy-Item .env.example .env
```

Set local development values in `.env`:

```env
SECRET_KEY=replace-with-a-long-random-local-secret
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
DATABASE_URL=postgresql://postgres:YOUR_LOCAL_DB_PASSWORD@localhost:5432/pisofix
OWNER_SIGNUP_CODE=replace-with-a-private-local-owner-code
```

Use your own local database credentials and owner signup code. Do not commit `.env` or paste real credentials into source files, screenshots, issue reports, or this README.

### 5. Create the local PostgreSQL database

For example, from a PostgreSQL administrative session:

```sql
CREATE DATABASE pisofix;
```

Update `DATABASE_URL` in `.env` with the matching local PostgreSQL username, password, host, port, and database name. The database user must have permission to create and manage tables.

### 6. Apply migrations

```powershell
python manage.py migrate
```

### 7. Run the development server

```powershell
python manage.py runserver
```

Open http://127.0.0.1:8000/ in a browser.

## Production Deployment on Render

The production service is deployed from the GitHub `main` branch.

### Render service configuration

| Setting | Production value |
|---|---|
| Service type | Web Service |
| Repository | `RAINER-AGUIRRE/PisoFix-Aguirre-Rainer-G7` |
| Branch | `main` |
| Runtime | Python 3 |
| Region | Singapore (Southeast Asia) |
| Root directory | Blank (repository root) |
| Build command | `bash build.sh` |
| Start command | `gunicorn pisofix.wsgi:application --bind 0.0.0.0:$PORT` |
| Instance type | Free |

### Render environment variables

Configure these in the Render service's **Environment** page. Do not put their real values in GitHub.

| Variable | Production purpose |
|---|---|
| `SECRET_KEY` | Django's private signing key; use a strong random value |
| `DEBUG` | Set to `False` |
| `DATABASE_URL` | Supabase PostgreSQL connection URI (Session Pooler was selected for the Render IPv4 connection) |
| `OWNER_SIGNUP_CODE` | Private code required to register a Shop Owner account |

The settings module reads Render's `RENDER_EXTERNAL_HOSTNAME` value and adds the Render hostname to `ALLOWED_HOSTS` and its HTTPS origin to `CSRF_TRUSTED_ORIGINS`. On Render, the settings enforce `DEBUG=False`, HTTPS redirection, and secure session/CSRF cookies.

### Build and start process

The repository's `build.sh` performs the following steps:

1. Installs dependencies from `requirements.txt`.
2. Runs `collectstatic` to prepare static assets.
3. Runs Django migrations against the configured PostgreSQL database.

Render then starts the application with Gunicorn using `pisofix.wsgi:application` and the assigned `$PORT`.

### Deployment steps followed

1. Push deployment-ready code to the GitHub `main` branch through the required Pull Request workflow.
2. In Render, create a **New Web Service** and connect the GitHub repository.
3. Select the `main` branch and configure the build and start commands shown above.
4. Select the Free instance and Singapore region when available.
5. Add the environment variables in Render's Environment settings.
6. Deploy the service and review the build/deploy logs.
7. Confirm that dependencies install, static files collect, database migrations apply, and Gunicorn starts.
8. Open the public HTTPS URL and test the login page and application workflows.

**Free instance note:** Render Free web services may spin down after inactivity, so the first request after an idle period can take longer to respond.

## Application Routes

| Page | Route | Access |
|---|---|---|
| Registration | `/register/` | Logged-out users |
| Login | `/login/` | Logged-out users |
| Logout | `/logout/` | Authenticated users; POST request |
| Dashboard redirect | `/dashboard/` | Authenticated users |
| Shop Owner dashboard | `/dashboard/owner/` | Shop Owner |
| Technician dashboard | `/dashboard/technician/` | Technician |
| PC list/search/filter | `/pcs/` | Authenticated users; records restricted by role |
| Add PC | `/pcs/new/` | Authenticated users |
| PC details | `/pcs/<id>/` | Users allowed to view the record |
| Edit PC | `/pcs/<id>/edit/` | Shop Owner or the technician who created the PC |
| Delete PC | `/pcs/<id>/delete/` | Shop Owner |
| Profile | `/profile/` | Authenticated users |
| Edit profile | `/profile/edit/` | Authenticated users |

## Test Accounts for Evaluation

| Role | Username | Test password |
|---|---|---|
| Shop Owner | pd4_owner_demo | YOUR_OWNER_TEST_PASSWORD |
| Technician | pd4_technician_demo | YOUR_TECHNICIAN_TEST_PASSWORD |

If the current accounts are personal accounts, create dedicated evaluation accounts with test data and test-only passwords. After grading, change or disable the published test accounts/passwords as appropriate.

## Manual Deployment Verification (December 8, 2026)

The following checks were performed against the deployed website during the PD4 walkthrough:

- Render build completed successfully.
- Static file collection reported 128 files copied and post-processed.
- Django migrations for `accounts`, `admin`, `auth`, `contenttypes`, `pcs`, and `sessions` completed successfully in the deployment log.
- Gunicorn started and Render marked the service live.
- The login flow and role-specific dashboards were opened for a Shop Owner and a Technician account.
- PC-01 was created, viewed, edited, and retained after refreshing the page.
- Profile details were edited and retained after refreshing the page.
- PC search and the Working status filter returned the expected PC-01 record.
- An invalid URL displayed the application's custom 404 page.

These are manual deployment checks. They do not imply that Problem Reports or Maintenance workflows have been implemented; those remain unavailable in this release.

## Automated Tests and Django Checks

Run the automated test suite from the project root:

```powershell
python manage.py test
```

Run app-specific tests:

```powershell
python manage.py test accounts
python manage.py test pcs
```

Run Django configuration and migration checks:

```powershell
python manage.py check
python manage.py showmigrations
```

## Project Structure

```text
PisoFix-Aguirre-Rainer-G7/
├── accounts/          # Custom user, registration, login, profile, dashboards
├── pcs/               # PC model, forms, views, permissions, and tests
├── pisofix/           # Django project settings and WSGI/ASGI entry points
├── static/            # Application CSS and static assets
├── templates/         # Django templates
├── docs/              # Project documentation; final SDD PDF belongs here
├── build.sh           # Render build: install, collectstatic, migrate
├── manage.py
├── requirements.txt
├── .python-version
├── .env.example
├── .gitignore
└── README.md
```

## Git Branching Workflow

Follow the PD4 branching strategy:

1. Create work branches from `develop`.
2. Push the work branch and open a Pull Request into `develop`.
3. After review and merge, open a Pull Request from `develop` into `main`.
4. Use `deploy/<task>` for deployment work (for example, `deploy/production-settings`) and `fix/<issue>` for bug fixes. Use a clearly named documentation branch for documentation-only work.

Example documentation branch name: `feature/pd4-final-documentation`.

## Documentation

The final Software/System Design Document for PD4 is saved at:

`docs/PisoFix-Aguirre-Rainer-G7-SDD.pdf`

An editable DOCX copy is also kept in `docs/` as a working backup. The PDF is the required submission document.

## Security Notes

- Never commit `.env`, live database credentials, `OWNER_SIGNUP_CODE`, or `SECRET_KEY`.
- Keep `.env.example` limited to placeholders.
- Django stores account passwords using its password-hashing authentication system; do not store plaintext account passwords in the application database.
- Use dedicated evaluation accounts and test-only passwords in the public README only when required by the course instructions.
- Rotate any credential that has been exposed in screenshots, chat messages, logs, or public commits.

## Author

**Rainer Aguirre**

PisoFix — PC Management System.