
# PisoFix — PC Management and Maintenance Monitoring System

PisoFix is a web-based computer shop management system designed to help shop owners and technicians manage computer units, record PC information, and monitor maintenance activities.

## Project Information

- **Project:** PisoFix
- **Course:** Project Development
- **Framework:** Django 5.2
- **Frontend:** Django Templates, HTML, CSS
- **Database:** PostgreSQL / Supabase
- **Language:** Python
- **Repository:** https://github.com/RAINER-AGUIRRE/PisoFix-Aguirre-Rainer-G7

## Core Features

### 1. Account Management

- User registration
- User login and logout
- Password hashing through Django authentication
- Role-based access control
- Owner and Technician dashboards
- User profile viewing and editing

### 2. PC Management

- Register and add computer units
- View registered PC records
- Display individual PC details
- Edit PC information
- Delete PC records according to user permissions
- Validate PC information before saving
- Display status indicators
- Paginated PC listing

### 3. User Roles and Permissions

| Feature | Shop Owner | Technician |
|---|---|---|
| View PC records | All PCs | Own PCs |
| Add PC | Yes | Yes |
| Edit PC | Any PC | Own PCs |
| Delete PC | Yes | No |
| Owner dashboard | Yes | No |
| Technician dashboard | No | Yes |
| View own profile | Yes | Yes |
| Edit own profile | Yes | Yes |

### 4. PC Information

PC records include information such as:

- PC name
- Processor
- RAM capacity
- Storage
- Graphics card
- Operating system
- Purchase date
- Status
- Notes

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python and Django |
| Frontend | Django Templates, HTML, CSS |
| Database | PostgreSQL |
| Database Integration | django-environ and dj-database-url |
| Database Driver | Psycopg |
| Testing | Django Test Framework |
| Version Control | Git and GitHub |

SQLite is not the supported database for this project.

## Requirements

Before installing PisoFix, make sure you have:

- Python installed
- PostgreSQL installed and running
- Git installed
- Visual Studio Code or another code editor

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/RAINER-AGUIRRE/PisoFix-Aguirre-Rainer-G7.git
cd PisoFix-Aguirre-Rainer-G7
```

### 2. Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure:

- SECRET_KEY
- DEBUG
- ALLOWED_HOSTS
- DATABASE_URL
- OWNER_SIGNUP_CODE

Never upload the actual `.env` file to GitHub.

### 5. Configure PostgreSQL

Create a PostgreSQL database named:

```sql
CREATE DATABASE pisofix;
```

Configure your `.env` database URL:

```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/pisofix
```

Replace `YOUR_PASSWORD` with your PostgreSQL password.

The database user must have the necessary permissions to create and manage tables. For Django automated tests, the user also needs permission to create test databases.

### 6. Run Database Migrations

```powershell
python manage.py migrate
```

### 7. Start the Development Server

```powershell
python manage.py runserver
```

Open the application:

http://127.0.0.1:8000/

## Application Pages

| Page | URL | Access |
|---|---|---|
| Registration | `/register/` | Logged-out users |
| Login | `/login/` | Logged-out users |
| Logout | `/logout/` | Authenticated users (POST) |
| Dashboard | `/dashboard/` | Authenticated users |
| Owner Dashboard | `/dashboard/owner/` | Shop Owner |
| Technician Dashboard | `/dashboard/technician/` | Technician |
| PC Management | `/pcs/` | Authenticated users |
| PC Details | `/pcs/<id>/` | Authorized users |
| Profile | `/profile/` | Authenticated users |
| Edit Profile | `/profile/edit/` | Authenticated users |

## Testing

Run all automated tests:

```powershell
python manage.py test
```

Run PC Management tests only:

```powershell
python manage.py test pcs
```

Run Account tests only:

```powershell
python manage.py test accounts
```

Check Django configuration:

```powershell
python manage.py check
```

Check pending migrations:

```powershell
python manage.py showmigrations
```

### Latest Test Results

The recovered implementation was tested locally with:

- Django system check: Passed
- Database migrations: No pending migrations
- Automated tests: 49 tests passed
- Development server: Started successfully
- Manual testing: Login, registration, dashboards, PC listing, PC details, and profile navigation verified

## Project Structure

```text
PisoFix-Aguirre-Rainer-G7/
│
├── accounts/
│   ├── migrations/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
│
├── pcs/
│   ├── migrations/
│   ├── models.py
│   ├── forms.py
│   ├── services.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
│
├── pisofix/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── static/
│   └── css/
│
├── templates/
│   ├── accounts/
│   ├── pcs/
│   ├── partials/
│   ├── base.html
│   └── app_base.html
│
├── docs/
│
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Security

- Passwords are securely hashed using Django authentication.
- Login is required for protected application pages.
- User permissions are checked before accessing PC records.
- Environment variables and database credentials are kept outside version control.
- The `.env` file is excluded through `.gitignore`.

## Git Workflow

The project uses separate branches for feature development and integration.

| Branch | Purpose |
|---|---|
| `main` | Stable project version |
| `develop` | Integration branch |
| `feature/pc-management-personal-pc` | PC Management development |
| `feature/project-documentation` | Project documentation |

Feature changes are committed to their respective branches and integrated into `develop` through Pull Requests.

## Author

**Rainer Aguirre**

PisoFix — PC Management and Maintenance Monitoring System.
