# PisoFix — PD2 Core Feature Completion Report

**Project:** PisoFix – PC Health and Maintenance Monitoring System
**Student:** Rainer Aguirre
**Course and Section:** BSIT 3 and G7
**Instructor:** Jomarie Amparo
**Submission Date:** December 4, 2026
**Repository:** https://github.com/RAINER-AGUIRRE/PisoFix-Aguirre-Rainer-G7

---

## 1. Project Overview

PisoFix is a web-based PC Health and Maintenance Monitoring System developed using Django and PostgreSQL. It is intended to help computer shop owners and technicians manage computer units and their related information.

For PD2, the project was extended by restoring and integrating the PC Management module into the current project repository.

## 2. Project Objectives

1. Integrate PC Management into the existing Django project.
2. Provide functionality for managing computer units.
3. Support owner and technician roles with different access permissions.
4. Store PC information using PostgreSQL.
5. Validate the implementation through Django checks and automated tests.
6. Manage development using Git branches and GitHub pull requests.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Django 5.2 |
| Frontend | Django Templates, HTML, CSS |
| Database | PostgreSQL 17 |
| Database Driver | Psycopg |
| IDE | Visual Studio Code |
| Version Control | Git |
| Repository Hosting | GitHub |

## 4. Implemented Features

### 4.1 Account Management

The project includes account registration, login, logout, and profile functionality.

### 4.2 PC Management

The PC Management module was restored and integrated into the current repository. It includes:

- PC listing page
- PC detail page
- PC creation form
- PC editing form
- PC deletion functionality
- PC-related models, forms, views, services, URLs, and migrations

PC records contain information such as computer name, hardware specifications, operating system, purchase date, status, and notes, according to the implemented model and form fields.

### 4.3 User Roles and Permissions

The application supports owner and technician roles.

| Functionality | Owner | Technician |
|---|---|---|
| View PC records | All records | Own records |
| Add PC records | Yes | Yes |
| Edit PC records | Any record | Own records |
| Delete PC records | Yes | No |
| Access dashboard | Yes | Yes |
| Access profile | Yes | Yes |

### 4.4 Dashboard and Navigation

The application includes dashboard and navigation pages for accessing the available account and PC management functions.

## 5. Database Integration

The application uses PostgreSQL. The local development database is named `pisofix`.

The database migrations were applied successfully using:

```powershell
.\venv\Scripts\python.exe manage.py migrate
```

The migration command reported that there were no migrations left to apply.

Database credentials and secret keys are stored in the local `.env` file. This file must remain excluded from Git commits. Only placeholder configuration should be included in `.env.example`.

## 6. Validation and Testing

### 6.1 Django System Check

Command:

```powershell
.\venv\Scripts\python.exe manage.py check
```

Result:

```text
System check identified no issues (0 silenced).
```

### 6.2 Database Migration

Command:

```powershell
.\venv\Scripts\python.exe manage.py migrate
```

Result:

```text
Operations to perform:
Apply all migrations: accounts, admin, auth, contenttypes, pcs, sessions
Running migrations:
No migrations to apply.
```

### 6.3 Automated Tests

Command:

```powershell
.\venv\Scripts\python.exe manage.py test
```

Result:

```text
Ran 49 tests in 10.214s

OK
```

**Automated test result:** 49 tests passed.

### 6.4 Manual Application Verification

During local application testing, the following were observed:

- Application root redirected to the login page.
- Login and registration pages loaded.
- Registration completed and redirected to the technician dashboard.
- Technician dashboard loaded.
- PC listing page loaded.
- Individual PC detail pages loaded.
- Profile page loaded.
- Dashboard navigation redirected to the technician dashboard.

Additional manual evidence should be captured for PC creation, editing, deletion, and role-specific restrictions where required.

## 7. Git and GitHub Development Workflow

### 7.1 Repository

GitHub repository:

https://github.com/RAINER-AGUIRRE/PisoFix-Aguirre-Rainer-G7

### 7.2 PC Management Integration

The implementation was restored and integrated through the branch:

`feature/pc-management-personal-pc`

Commit:

`5849262` — `feat: recover and integrate PC management`

A pull request titled **Recover and Integrate PC Management Feature** was created and merged into `develop`.

Merge commit:

`2c246f7`

### 7.3 Documentation Work

The documentation is being prepared in the branch:

`feature/project-documentation`

This report is stored at:

`docs/PD2-Completion-Report.md`

The documentation branch still needs to be committed, pushed, and submitted through a pull request to `develop`.

## 8. Evidence and Screenshots

Insert actual screenshots of the application and development process in this section or in a separate `docs/evidence/` folder.

Suggested evidence:

1. Login page
2. Registration page
3. Technician dashboard
4. Owner dashboard, if available
5. PC listing page
6. PC detail page
7. Add PC form
8. Edit PC form
9. Delete PC confirmation or result
10. Profile page
11. Django system check result
12. Automated test result showing 49 tests passed
13. PostgreSQL migration result
14. GitHub pull request showing PC Management merged into `develop`
15. Documentation pull request, once created and merged

Only include screenshots that were actually captured. Do not include screenshots exposing passwords, secret keys, or private credentials.

## 9. Challenges Encountered

The following issues required troubleshooting during development:

- Recovering PC Management source files from the previous repository.
- Integrating the restored module into the current Django project.
- Configuring PostgreSQL connectivity.
- Resolving database authentication and connection issues.
- Managing the Python virtual environment and dependencies.
- Organizing changes through Git branches and GitHub pull requests.

These issues were addressed through repository recovery, environment configuration, database connection verification, and application testing.

## 10. Conclusion

The PD2 development work successfully restored and integrated the PC Management module into the PisoFix Django project. The application uses Django with PostgreSQL and passed the Django system check and automated test suite, with 49 tests passing.

The PC Management integration was successfully merged into the `develop` branch through a GitHub pull request.

Additional manual screenshots should be included for the required PC management operations and role-based restrictions. The documentation pull request and any remaining submission requirements must also be completed before final submission.
