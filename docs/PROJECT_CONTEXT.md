# Project Context – Smart HR and Employee Management System

> Updated: **25 December 2026** (Backend Recovery Sprint across Phases 0–11).

## 1. Project Identity

- **Project Name:** Smart HR and Employee Management System
- **Project Type:** Internship Project 1
- **Workspace Root:** `c:\Users\Admin\OneDrive\Desktop\HR_MANAGEMENT`
- **GitHub Repository:** `https://github.com/kamalesh08-git/Smart_HR_and_Employee_Management_System.git`
- **Team Members:**
  - **Kamalesh S (Team Lead / Backend):** `backend/`, `docs/` on `feature/backend`
  - **Srilatha (Frontend & UI/UX):** `frontend/` on `feature/frontend`

## 2. Git Branching & Security Rules

- Branches: `main`, `develop`, `feature/backend`, `feature/frontend`
- Never force push, never overwrite `origin/feature/frontend`, never merge into `main`/`develop` without approval.
- Never commit `.env`, `.venv/`, credentials, passwords, or tokens.

## 3. Technology Stack

- **Runtime:** Python 3.13.7 (`backend/.venv/`)
- **Framework:** Django 5.2.20 + Django REST Framework 3.18.3
- **Database:** Supabase PostgreSQL (`django.db.backends.postgresql` via `psycopg` 3.3.10, `DB_SSLMODE=require` default)
- **Authentication:** `djangorestframework-simplejwt` 5.5.1 + `token_blacklist`
- **CORS:** `django-cors-headers` 4.9.0
- **API Docs:** `drf-spectacular` 0.30.0 (`/api/schema/`, `/api/docs/`)
- **PDF Generation:** `reportlab` 5.2.0
- **Config:** `python-dotenv` 1.2.4 (`backend/.env` from `backend/.env.example`)
- **Testing:** `pytest` 9.2.0 + `pytest-django` 4.14.0

## 4. Current Implementation Status (25 December 2026)

### Implemented & Verified at Code / OpenAPI / Unit Level
- **Day 1 (`core`, `config`):** Custom `User`, PostgreSQL SSL settings, `TimeStampedModel`, RBAC permissions, JSON exception handler, pagination, `/api/v1/health/`, `/api/schema/`, `/api/docs/`.
- **Day 2 (`accounts`):** JWT login, refresh, logout blacklist, `/auth/me/` (read/update without role elevation), `/auth/change-password/`, Admin-only `/users/` management.
- **Day 3 (`departments`, `employees`):** `Department`, `Designation`, `Employee` models, auto-codes (`DEPT001`, `DES001`, `EMP001`), search/filter/pagination, soft-deactivate (`/employees/{id}/deactivate/`), `/employees/me/`.
- **Day 4 (`attendance`):** `AttendanceRecord`, timezone-aware check-in/check-out, duplicate guards, `Decimal` work hours, `/my-records/`, `/summary/`, HR management.
- **Day 5 (`leaves`):** `LeaveType`, `LeaveBalance`, `LeaveRequest`, overlap & balance validations, atomic `transaction.atomic()` approval + balance deduction, rejection reason enforcement, cancel, notifications.
- **Day 6 (`payroll`):** Configurable `SalaryStructure` & `PayrollRecord` (`Decimal` math, duplicate period `409` prevention), `/generate/`, `/finalize/`, `/release/`, `/my-salary/`, `/my-payslips/`, ReportLab PDF payslip download (`/my-payslips/{id}/pdf/`).
- **Day 7 (`analytics`):** Role-scoped `GET /api/v1/analytics/dashboard/` matching Recharts frontend shapes, plus 5 formula-injection-safe CSV exports (`/reports/{employees,attendance,leaves,payroll,departments}/csv/`).
- **Day 8 (`notifications`, `audit_logs`, seeding):** In-app `Notification` endpoints, immutable `AuditLog` with credential redaction (Admin-only), and `seed_dev_data` management command.
### Verified Live on Supabase PostgreSQL (25 December 2026)
- **Supabase Connection & Migrations:** Connected to PostgreSQL `17.12` via Supabase Session Pooler (`DB_SSLMODE=require`); all 23 `public` tables created via `manage.py migrate`.
- **Development Seeding:** `manage.py seed_dev_data` seeded `admin@smarthr.local` (`ADMIN`), `hr@smarthr.local` (`HR_MANAGER`), `employee@smarthr.local` (`EMPLOYEE`), and `arjun@smarthr.local` (`EMPLOYEE`).
- **Live HTTP & Checks Passed:** `manage.py check` (0 issues), `manage.py spectacular --validate` (0 errors, 0 warnings), and live `manage.py runserver` verification across `/api/v1/health/` (`200 OK`, `"database": "connected"`), JWT login/refresh/logout, profile, employees, departments, attendance, leaves, payroll + PDF payslips, dashboard analytics, 5 CSV exports, notifications, audit logs (`200` Admin / `403` Employee), and CORS (`http://localhost:5173`).

### Pending / Next Steps
1. **Frontend Integration (`feature/frontend`):** Srilatha wires `frontend/src/` to `/api/v1/*` per `docs/FRONTEND_HANDOVER.md` and `docs/FRONTEND_INTEGRATION_GUIDE.md`.
2. **Pull Request / Merge:** Merge `feature/backend` into `develop` / `main` only after Team Lead review and approval.
