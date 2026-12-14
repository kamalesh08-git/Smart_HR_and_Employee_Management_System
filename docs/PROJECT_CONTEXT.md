# Project Context – Smart HR and Employee Management System

> This file preserves the complete architectural, operational, and progress context for future Antigravity sessions.

## 1. Project Identity

- **Project Name:** Smart HR and Employee Management System
- **Project Type:** Internship Project 1
- **Workspace Root:** `c:\Users\Admin\OneDrive\Desktop\HR_MANAGEMENT` (Repository root; do not create nested project folders)
- **GitHub Repository:** `https://github.com/kamalesh08-git/Smart_HR_and_Employee_Management_System.git`
- **Team Size:** 2 Members
  - **Kamalesh S (Team Lead):** Backend, architecture, database, REST API, Auth/RBAC, security, backend testing, GitHub repo management, integration & deployment (`backend/`, `docs/`)
  - **Teammate:** Frontend, UI/UX, dashboards, responsive design, frontend API integration, frontend testing (`frontend/`)

## 2. Git Branching & Workflow Rules

- `main`: Stable release branch
- `develop`: Integration branch
- `feature/backend`: Active backend development branch (all backend work happens here)
- `feature/frontend`: Teammate's frontend development branch
- **Rules:**
  - Never overwrite existing remote commits or force push.
  - Do not merge unfinished backend work into `main` or `develop`.
  - Do not modify `frontend/` files (reserved for teammate).
  - Never commit `.env`, `.venv/`, secrets, passwords, or tokens.
  - Never proceed to the next day's tasks without explicit user instruction.

## 3. Technology Stack

- **Runtime:** Python 3.13.7 (3.11+ required); virtual environment at `backend/.venv/`
- **Framework:** Django 5.2.20 + Django REST Framework 3.18.3
- **Database:** Supabase PostgreSQL (`django.db.backends.postgresql` via `psycopg` 3.3.10 with `DB_SSLMODE=require` — NO SQLite fallback)
- **Authentication:** `djangorestframework-simplejwt` 5.5.1 (JWT Bearer tokens)
- **CORS:** `django-cors-headers` 4.9.0 (env-driven `CORS_ALLOWED_ORIGINS`)
- **API Docs:** `drf-spectacular` 0.30.0 (`/api/schema/`, `/api/docs/`)
- **Config:** `python-dotenv` 1.2.4 (`backend/.env` from `backend/.env.example`)
- **Testing:** `pytest` 9.2.0 + `pytest-django` 4.14.0
- **Future Scope (Do not add until scheduled):** Celery, Redis, SMTP email notifications, Docker, automated deployment.

## 4. Backend Architecture & Conventions

- **Django Settings Package:** `backend/config/` (`settings.py`, `urls.py`, `wsgi.py`, `asgi.py`)
- **Modular Apps (`backend/apps/`):**
  - `apps.core` (shared `TimeStampedModel`, RBAC permission classes, `custom_exception_handler`, `/api/v1/health/`)
  - `apps.accounts` (custom `User` model with `AUTH_USER_MODEL = "accounts.User"`, `email` login, roles `ADMIN`, `HR_MANAGER`, `EMPLOYEE`)
  - `apps.departments` (scaffolded; planned Phase 3)
  - `apps.employees` (scaffolded; planned Phase 3)
  - `apps.attendance` (scaffolded; planned Phase 4)
  - `apps.leaves` (scaffolded; planned Phase 4)
  - `apps.payroll` (scaffolded; planned Phase 5)
  - `apps.notifications` (scaffolded; planned Phase 5)
  - `apps.analytics` (scaffolded; planned Phase 6)
  - `apps.audit_logs` (scaffolded; planned Phase 6)
- **API Versioning:** Namespace versioning under `/api/v1/`
- **Error Envelope:** `{"success": false, "error": {"code": "...", "message": "...", "details": ...}}`

## 5. Completed Tasks (Day 1 – 14 December 2026)

- Workspace, Python (3.13.7), Git (2.51.0), PostgreSQL availability, and remote GitHub repo inspected.
- Git initialized locally at project root with `main`, `develop`, `feature/frontend`, and `feature/backend`.
- Python virtual environment created (`backend/.venv/`) and dependencies installed & pinned in `backend/requirements.txt`.
- Project directory structure established (`backend/`, `frontend/`, `docs/`).
- PostgreSQL env-based configuration (`backend/.env.example`, `backend/config/settings.py`) configured without hardcoding secrets or falling back to SQLite.
- Custom `User` model (`accounts.User`), `UserManager`, `accounts/migrations/0001_initial.py`, JWT config, and RBAC permission foundation (`apps/core/permissions.py`) implemented.
- DRF, CORS, standardized JSON exception handler, Swagger/OpenAPI (`/api/schema/`, `/api/docs/`), and `/api/v1/health/` implemented.
- Automated unit/API tests (`backend/apps/core/tests.py`, `backend/apps/accounts/tests.py`) implemented and executed.
- Complete documentation set created (`README.md`, `docs/PROJECT_OVERVIEW.md`, `docs/SYSTEM_ARCHITECTURE.md`, `docs/DATABASE_SCHEMA.md`, `docs/ER_DIAGRAM.md`, `docs/API_CONTRACT.md`, `docs/TEAM_RESPONSIBILITIES.md`, `docs/DEVELOPMENT_ROADMAP.md`, `docs/PROJECT_CONTEXT.md`, `docs/daily_reports/DAY_01_REPORT.md`).

## 6. Pending Tasks & Active Blockers

### Blockers Requiring User Action
1. **PostgreSQL Installation / Credentials:** PostgreSQL is not currently installed or running on `localhost:5432`. Once PostgreSQL is installed (or remote DB credentials are ready) and `backend/.env` is created from `backend/.env.example`, run `python manage.py migrate` and verify `/api/v1/health/` returns HTTP `200` (`"database": "connected"`).
2. **GitHub Push Approval & Auth:** Local branches and Day 1 commit are ready on `feature/backend`; pushing to GitHub awaits user approval and local GitHub authentication.

### Next Scheduled Phase (Day 2 – Only upon user instruction)
- Apply initial Django migrations to PostgreSQL and verify `accounts_user` table + `createsuperuser`.
- Implement full JWT auth endpoints (`/api/v1/auth/login/`, `/refresh/`, `/logout/`, `/me/`, `/change-password/`) and admin user management endpoints.
- Add PostgreSQL integration tests for authentication and RBAC.
