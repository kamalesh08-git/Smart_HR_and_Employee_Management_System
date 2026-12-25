# Development Roadmap

Tracks incremental delivery for the **Smart HR and Employee Management System**.

## Phase 1: Foundation (Day 1 – 14–15 Dec 2026)

- [x] Workspace inspection, Git branch setup (`main`, `develop`, `feature/backend`, `feature/frontend`), initial push to GitHub
- [x] Python virtual environment (`backend/.venv`) and core dependencies (`backend/requirements.txt`)
- [x] Modular 10-app Django layout (`config/`, `apps/*`) and Supabase PostgreSQL SSL settings (`DB_SSLMODE=require`)
- [x] Custom `User` model (`AUTH_USER_MODEL`), RBAC permissions, JSON exception handler, Swagger/OpenAPI, `/api/v1/health/`
- [ ] Live Supabase PostgreSQL `migrate` and HTTP `200 OK` health verification *(Blocked: awaiting local `backend/.env`)*

## Phase 2–6: Core Backend Modules (Days 2–8 Recovery – Implemented 25 Dec 2026)

- [x] Day 2: JWT login, refresh, logout blacklist, password change, profile, Admin-only user creation (`apps.accounts`)
- [x] Day 3: `Department`, `Designation`, `Employee` models, search/filter/pagination, soft deactivation (`apps.departments`, `apps.employees`)
- [x] Day 4: `AttendanceRecord`, check-in/check-out, timezone-aware `work_hours`, summaries (`apps.attendance`)
- [x] Day 5: `LeaveType`, `LeaveBalance`, `LeaveRequest`, overlap & atomic balance deduction (`apps.leaves`)
- [x] Day 6: `SalaryStructure`, `PayrollRecord`, `Decimal` math, duplicate prevention, ReportLab PDF payslips (`apps.payroll`)
- [x] Day 7: Role-scoped dashboard analytics & formula-safe CSV exports (`apps.analytics`)
- [x] Day 8: In-app notifications, credential-redacted Admin audit logs, `seed_dev_data` command (`apps.notifications`, `apps.audit_logs`, `apps.core`)
- [ ] Live PostgreSQL migration apply & 13 `@pytest.mark.django_db` integration tests *(Blocked: awaiting local `backend/.env`)*

## Next Steps

1. Configure `backend/.env` with Supabase PostgreSQL credentials, run `python manage.py migrate`, and run the full `pytest` suite (all 38 tests).
2. Wire `frontend/` (`feature/frontend`) to live `/api/v1/*` endpoints using `docs/FRONTEND_INTEGRATION_GUIDE.md`.
3. Future enhancements (post-core): Celery + Redis, SMTP email notifications, Docker, CI/CD deployment.
