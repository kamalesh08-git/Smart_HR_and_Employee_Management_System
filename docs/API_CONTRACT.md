# API Contract – Frontend Collaboration Guide

This document defines the HTTP API contract between the **Backend** (`backend/`) and **Frontend** (`frontend/`).

> **Verification Honesty Note:**
> - **Code & OpenAPI Verified (25 Dec 2026):** All endpoints below are implemented in Django/DRF, validated via `manage.py check`, `manage.py spectacular --validate` (0 errors, 0 warnings), and non-DB unit/schema tests.
> - **Live Supabase DB Execution Pending:** End-to-end PostgreSQL execution (`migrate` and `@pytest.mark.django_db` integration tests) is pending local `backend/.env` Supabase credentials.

---

## 1. Base URL & Versioning

- **Local Development Base URL:** `http://127.0.0.1:8000`
- **API Version Prefix:** `/api/v1/`
- **Interactive Swagger UI:** `GET /api/docs/`
- **OpenAPI 3 Schema (YAML/JSON):** `GET /api/schema/`

---

## 2. Authentication & Roles

- **Protocol:** JWT (`djangorestframework-simplejwt`) with refresh rotation and logout blacklisting
- **Header:** `Authorization: Bearer <access_token>`
- **Token Lifetimes:** Access `30 minutes` | Refresh `7 days`
- **Roles:** `ADMIN` (`Administrator`), `HR_MANAGER` (`HR Manager`), `EMPLOYEE` (`Employee`)
- **Public Registration:** Disabled. Accounts are created only by `ADMIN` (`POST /api/v1/users/`).

---

## 3. CORS & Standard Error Envelope

- **Allowed Origins (Default):** `http://localhost:3000`, `http://127.0.0.1:3000`, `http://localhost:5173`, `http://127.0.0.1:5173`
- **Pagination:** `?page=1&page_size=20` (up to `max_page_size=100`), returning `{"count", "next", "previous", "results"}`
- **Error Envelope:**
```json
{
  "success": false,
  "error": {
    "code": "validation_error",
    "message": "Request validation failed.",
    "details": {}
  }
}
```

---

## 4. Endpoint Inventory & Status

### 4.1 System & Documentation

| Method | Endpoint | Auth | Status |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/health/` | Public | Implemented (HTTP `503` probe verified; `200` live DB check pending `.env`) |
| `GET` | `/api/schema/` | Public | Implemented & Verified (`200 OK`) |
| `GET` | `/api/docs/` | Public | Implemented & Verified (`200 OK`) |

### 4.2 Authentication & Users (`apps.accounts`)

| Method | Endpoint | Allowed Roles | Status |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/auth/login/` | Public | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `POST` | `/api/v1/auth/refresh/` | Public (Refresh token) | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `POST` | `/api/v1/auth/logout/` | Authenticated | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET/PATCH/PUT` | `/api/v1/auth/me/` | Authenticated | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `POST` | `/api/v1/auth/change-password/` | Authenticated | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET/POST` | `/api/v1/users/` | `ADMIN` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET/PATCH/PUT` | `/api/v1/users/{id}/` | `ADMIN` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |

### 4.3 Departments, Designations & Employees (`apps.departments`, `apps.employees`)

| Method | Endpoint | Allowed Roles | Status |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/departments/` | Authenticated | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `POST/PATCH/DELETE` | `/api/v1/departments/{id}/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/designations/` | Authenticated | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `POST/PATCH/DELETE` | `/api/v1/designations/{id}/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET/POST` | `/api/v1/employees/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET/PATCH/PUT` | `/api/v1/employees/{id}/` | `ADMIN`, `HR_MANAGER`, Self (`GET`) | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `POST` | `/api/v1/employees/{id}/deactivate/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/employees/me/` | Authenticated | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |

### 4.4 Attendance (`apps.attendance`)

| Method | Endpoint | Allowed Roles | Status |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/attendance/check-in/` | Authenticated | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `POST` | `/api/v1/attendance/check-out/` | Authenticated | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/attendance/my-records/` | Authenticated | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/attendance/summary/` | Authenticated (Scoped) | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET/POST/PATCH` | `/api/v1/attendance/` & `/{id}/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |

### 4.5 Leave Management (`apps.leaves`)

| Method | Endpoint | Allowed Roles | Status |
| :--- | :--- | :--- | :--- |
| `GET` / `POST/PATCH` | `/api/v1/leaves/types/` | Auth (`GET`), `ADMIN`/`HR_MANAGER` (`POST/PATCH`) | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/leaves/balances/me/` | Authenticated | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET/POST/PATCH` | `/api/v1/leaves/balances/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/leaves/summary/` | Authenticated (Scoped) | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET/POST` | `/api/v1/leaves/requests/` | Authenticated (Scoped) | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `POST` | `/api/v1/leaves/requests/{id}/approve/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `POST` | `/api/v1/leaves/requests/{id}/reject/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `POST` | `/api/v1/leaves/requests/{id}/cancel/` | Owner, `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |

### 4.6 Payroll & Payslips (`apps.payroll`)

| Method | Endpoint | Allowed Roles | Status |
| :--- | :--- | :--- | :--- |
| `GET/POST/PATCH` | `/api/v1/payroll/salary-structures/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `POST` | `/api/v1/payroll/generate/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/payroll/records/` & `/summary/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `POST` | `/api/v1/payroll/records/{id}/finalize/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `POST` | `/api/v1/payroll/records/{id}/release/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/payroll/my-salary/` | Authenticated | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/payroll/my-payslips/` | Authenticated | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/payroll/my-payslips/{id}/pdf/` | Owner, `ADMIN`, `HR_MANAGER` | Implemented (Code & PDF unit verified; live DB test pending `.env`) |

### 4.7 Dashboard Analytics, CSV Exports, Notifications & Audit Logs

| Method | Endpoint | Allowed Roles | Status |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/analytics/dashboard/` | Authenticated (Role-scoped) | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/reports/employees/csv/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & formula-safety unit verified; live DB test pending `.env`) |
| `GET` | `/api/v1/reports/attendance/csv/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/reports/leaves/csv/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/reports/payroll/csv/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/reports/departments/csv/` | `ADMIN`, `HR_MANAGER` | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/notifications/` & `/unread-count/` | Authenticated (Own) | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `PATCH/POST` | `/api/v1/notifications/{id}/read/` | Authenticated (Own) | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `POST` | `/api/v1/notifications/mark-all-read/` | Authenticated (Own) | Implemented (Code & OpenAPI verified; live DB test pending `.env`) |
| `GET` | `/api/v1/audit-logs/` | `ADMIN` | Implemented (Code & redaction unit verified; live DB test pending `.env`) |
