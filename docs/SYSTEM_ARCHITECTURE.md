# System Architecture – Smart HR and Employee Management System

## 1. High-Level Architecture

The platform uses a decoupled **Client–Server REST API** architecture:

```text
[ Frontend SPA (frontend/ - Teammate) ]
                  │
                  │ HTTPS / JSON + JWT Bearer Token + CORS
                  ▼
[ Django + DRF Backend (backend/ - Kamalesh S) ]
   ├── API Versioning (/api/v1/...) & OpenAPI (/api/schema/, /api/docs/)
   ├── Middleware (CORS, Security, Auth)
   ├── Modular Domain Apps (apps/*)
   │     ├── core          (health check, base models, permissions, exception handler)
   │     ├── accounts      (custom User model, JWT auth, RBAC)
   │     ├── departments   (departments & designations)
   │     ├── employees     (employee profiles & hierarchy)
   │     ├── attendance    (daily check-in/out & work hours)
   │     ├── leaves        (leave types, balances & approval workflow)
   │     ├── payroll       (salary structures & monthly payroll)
   │     ├── notifications (in-app notification delivery)
   │     ├── analytics     (role-based KPIs & aggregates)
   │     └── audit_logs    (immutable action logs & reports)
   └── PostgreSQL Database (psycopg driver)
```

## 2. Backend Package Layout

```text
backend/
├── config/                 # Project settings, root URL routing, WSGI/ASGI entrypoints
├── apps/                   # Modular Django domain applications
│   ├── core/               # Shared infrastructure (TimeStampedModel, RBAC permissions, exceptions, health)
│   ├── accounts/           # Custom User model & auth domain
│   ├── employees/
│   ├── departments/
│   ├── attendance/
│   ├── leaves/
│   ├── payroll/
│   ├── notifications/
│   ├── analytics/
│   └── audit_logs/
├── manage.py
├── pytest.ini
├── requirements.txt
└── .env.example
```

## 3. Architectural Decisions (Day 1)

1. **Separated `config/` & `apps/` layout:** Keeps project-wide configuration distinct from domain modules and avoids import ambiguity.
2. **Custom `AUTH_USER_MODEL` (`accounts.User`) on Day 1:** Defined before running initial migrations so future modules can safely reference `settings.AUTH_USER_MODEL` without painful schema rewrites. Uses `email` as `USERNAME_FIELD` and embeds `role` (`ADMIN`, `HR_MANAGER`, `EMPLOYEE`).
3. **PostgreSQL as strict primary database:** Configured via environment variables (`python-dotenv`) using `psycopg` (v3). No silent SQLite fallback, preventing environment drift.
4. **Standardized JSON error envelope:** Custom DRF exception handler in `apps.core.exceptions` normalizes validation, authentication, permission, and 404 errors into a predictable structure for the frontend client.
5. **JWT Authentication (`djangorestframework-simplejwt`):** Stateless access/refresh tokens with role claim readiness; `IsAuthenticated` set as the global DRF default permission class, with explicit `AllowAny` only on public endpoints (`/api/v1/health/`, `/api/schema/`, `/api/docs/`).
6. **API Documentation (`drf-spectacular`):** Live OpenAPI 3.0 schema and Swagger UI stay synchronized with backend serializers and views.
