# Development Roadmap

This roadmap tracks incremental, day-wise delivery for the **Smart HR and Employee Management System**.

## Phase 1: Foundation (Day 1 – 14 December 2026)

- [x] Workspace inspection, Git repository initialization, and branch setup (`main`, `develop`, `feature/backend`, `feature/frontend`)
- [x] Shared repository structure (`backend/`, `frontend/`, `docs/`)
- [x] Python virtual environment and core backend dependencies (`requirements.txt`)
- [x] Modular Django project and 10 domain apps (`core`, `accounts`, `employees`, `departments`, `attendance`, `leaves`, `payroll`, `notifications`, `analytics`, `audit_logs`)
- [x] PostgreSQL configuration via environment variables (`.env.example`)
- [x] Complete database architecture documentation and Mermaid ER diagram
- [x] Custom `User` model (`AUTH_USER_MODEL`) with `ADMIN`, `HR_MANAGER`, and `EMPLOYEE` roles
- [x] JWT & RBAC foundation (`SimpleJWT`, custom permission classes)
- [x] DRF, CORS, custom exception handler, and `drf-spectacular` Swagger/OpenAPI setup
- [x] `GET /api/v1/health/`, `GET /api/schema/`, `GET /api/docs/`
- [x] Frontend collaboration contract (`docs/API_CONTRACT.md`) and `docs/PROJECT_CONTEXT.md`

## Phase 2: Authentication & RBAC Workflows (Day 2 – Planned)

- Complete PostgreSQL local/remote instance setup and run initial migrations
- Implement login (`POST /api/v1/auth/login/`), token refresh (`POST /api/v1/auth/refresh/`), logout/blacklist, current user profile (`GET /api/v1/auth/me/`), password change, and admin user creation
- Write full integration tests against PostgreSQL for authentication and role permissions

## Phase 3: Organization & Employee Core (Days 3–4 – Planned)

- Implement `Department` and `Designation` models, serializers, viewsets, and RBAC endpoints
- Implement `Employee` profile management, employee code generation, manager hierarchy, search/filtering, and pagination

## Phase 4: Attendance & Leave Management (Days 5–6 – Planned)

- Implement daily attendance check-in/check-out, working hours calculation, and attendance reports
- Implement `LeaveType`, `LeaveBalance`, and `LeaveRequest` submission, approval/rejection, and automatic balance deduction

## Phase 5: Payroll & Notifications (Days 7–8 – Planned)

- Implement `SalaryStructure` and monthly `PayrollRecord` generation with attendance/leave integration
- Implement in-app `Notification` model and endpoints

## Phase 6: Analytics, Audit Logs & Hardening (Days 9–10 – Planned)

- Implement `AuditLog` tracking middleware/signals and audit log endpoints
- Implement `analytics` dashboard aggregation endpoints per role
- Performance optimization, security review, and full integration testing with frontend

## Future Enhancements (Post-Core)

- Celery + Redis for asynchronous background tasks
- SMTP email notifications
- Docker & Docker Compose containerization
- Automated CI/CD and cloud deployment
