# API Contract – Frontend Collaboration Guide

This document defines the HTTP API contract between the **Backend** (`backend/`) and **Frontend** (`frontend/`). All planned endpoints are explicitly marked as **Planned (Not Implemented)** until their corresponding development day is completed and verified.

---

## 1. Base URL & Versioning

- **Local Development Base URL:** `http://127.0.0.1:8000`
- **API Version Prefix:** `/api/v1/`
- **Interactive Swagger UI:** `GET /api/docs/` *(Implemented)*
- **OpenAPI 3 Schema (YAML/JSON):** `GET /api/schema/` *(Implemented)*

---

## 2. Authentication Mechanism (Planned for Day 2)

- **Protocol:** JSON Web Tokens (JWT) via `djangorestframework-simplejwt`
- **Header Format:**
  ```http
  Authorization: Bearer <access_token>
  ```
- **Token Lifetimes (Configured):**
  - Access Token: `30 minutes`
  - Refresh Token: `7 days`
- **User Roles:**
  - `ADMIN` (Administrator)
  - `HR_MANAGER` (HR Manager)
  - `EMPLOYEE` (Employee)

---

## 3. CORS Configuration Requirements

The backend uses `django-cors-headers` driven by the `CORS_ALLOWED_ORIGINS` environment variable.

- **Default Local Allowed Origins:** `http://localhost:3000`, `http://127.0.0.1:3000`, `http://localhost:5173`, `http://127.0.0.1:5173`
- **Allowed Methods:** `GET`, `POST`, `PUT`, `PATCH`, `DELETE`, `OPTIONS`
- **Allowed Headers:** `Authorization`, `Content-Type`, `Accept`
- If your frontend runs on another port, notify the backend lead to add it to `.env` (`CORS_ALLOWED_ORIGINS`).

---

## 4. Standard Response & Error Formats

### 4.1 Success Response (Standard Pattern)

Resource endpoints return standard DRF JSON payloads or paginated envelopes:

```json
{
  "count": 25,
  "next": "http://127.0.0.1:8000/api/v1/employees/?page=2",
  "previous": null,
  "results": []
}
```

### 4.2 Standardized Error Response (`apps.core.exceptions.custom_exception_handler`)

All API errors follow this consistent JSON shape:

```json
{
  "success": false,
  "error": {
    "code": "validation_error",
    "message": "Request validation failed.",
    "details": {
      "email": ["Enter a valid email address."]
    }
  }
}
```

### 4.3 Common HTTP Status Codes

| Status Code | Meaning |
| :--- | :--- |
| `200 OK` | Request succeeded |
| `201 Created` | Resource created |
| `204 No Content` | Resource deleted |
| `400 Bad Request` | Validation error or malformed payload |
| `401 Unauthorized` | Missing, invalid, or expired JWT token |
| `403 Forbidden` | Authenticated user lacks required role/permission |
| `404 Not Found` | Resource does not exist |
| `409 Conflict` | Duplicate/state conflict (e.g., overlapping leave) |
| `503 Service Unavailable` | Service or database dependency unavailable (e.g., `/api/v1/health/`) |

---

## 5. Endpoint Inventory & Implementation Status

### 5.1 System & Documentation (Implemented – Day 1)

| Method | Endpoint | Auth | Status | Description |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/health/` | Public (`AllowAny`) | **Implemented** | Service & PostgreSQL connectivity check |
| `GET` | `/api/schema/` | Public (`AllowAny`) | **Implemented** | OpenAPI 3.0 schema |
| `GET` | `/api/docs/` | Public (`AllowAny`) | **Implemented** | Swagger UI |

#### Example: `GET /api/v1/health/`

**Response `200 OK` (PostgreSQL connected):**
```json
{
  "status": "healthy",
  "service": "Smart HR & Employee Management API",
  "version": "v1",
  "database": "connected"
}
```

**Response `503 Service Unavailable` (PostgreSQL unreachable):**
```json
{
  "status": "unhealthy",
  "service": "Smart HR & Employee Management API",
  "version": "v1",
  "database": "disconnected"
}
```

---

### 5.2 Authentication & Users (Planned – Day 2)

| Method | Endpoint | Allowed Roles | Status |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/auth/login/` | Public | Planned |
| `POST` | `/api/v1/auth/refresh/` | Public (Refresh Token) | Planned |
| `POST` | `/api/v1/auth/logout/` | Authenticated | Planned |
| `GET` | `/api/v1/auth/me/` | Authenticated | Planned |
| `POST` | `/api/v1/auth/change-password/` | Authenticated | Planned |
| `GET` | `/api/v1/users/` | `ADMIN` | Planned |
| `POST` | `/api/v1/users/` | `ADMIN` | Planned |

**Planned Login Request (`POST /api/v1/auth/login/`):**
```json
{
  "email": "hr.manager@company.com",
  "password": "StrongPassword123!"
}
```

**Planned Login Response (`200 OK`):**
```json
{
  "access": "<jwt_access_token>",
  "refresh": "<jwt_refresh_token>",
  "user": {
    "id": 2,
    "email": "hr.manager@company.com",
    "first_name": "Priya",
    "last_name": "Nair",
    "role": "HR_MANAGER"
  }
}
```

---

### 5.3 Departments & Designations (Planned – Phase 3)

| Method | Endpoint | Allowed Roles | Status |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/departments/` | Authenticated | Planned |
| `POST` | `/api/v1/departments/` | `ADMIN`, `HR_MANAGER` | Planned |
| `GET/PATCH/DELETE` | `/api/v1/departments/{id}/` | `ADMIN`, `HR_MANAGER` (GET: All) | Planned |
| `GET` | `/api/v1/designations/` | Authenticated | Planned |
| `POST` | `/api/v1/designations/` | `ADMIN`, `HR_MANAGER` | Planned |

---

### 5.4 Employees (Planned – Phase 3)

| Method | Endpoint | Allowed Roles | Status |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/employees/` | `ADMIN`, `HR_MANAGER` | Planned |
| `POST` | `/api/v1/employees/` | `ADMIN`, `HR_MANAGER` | Planned |
| `GET` | `/api/v1/employees/{id}/` | `ADMIN`, `HR_MANAGER`, Self | Planned |
| `PATCH` | `/api/v1/employees/{id}/` | `ADMIN`, `HR_MANAGER` | Planned |
| `GET` | `/api/v1/employees/me/` | `EMPLOYEE`, `HR_MANAGER`, `ADMIN` | Planned |

---

### 5.5 Attendance (Planned – Phase 4)

| Method | Endpoint | Allowed Roles | Status |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/attendance/check-in/` | Authenticated | Planned |
| `POST` | `/api/v1/attendance/check-out/` | Authenticated | Planned |
| `GET` | `/api/v1/attendance/my-records/` | Authenticated | Planned |
| `GET` | `/api/v1/attendance/` | `ADMIN`, `HR_MANAGER` | Planned |

---

### 5.6 Leave Management (Planned – Phase 4)

| Method | Endpoint | Allowed Roles | Status |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/leaves/types/` | Authenticated | Planned |
| `GET` | `/api/v1/leaves/balances/me/` | Authenticated | Planned |
| `GET/POST` | `/api/v1/leaves/requests/` | Authenticated (Scoped by role) | Planned |
| `POST` | `/api/v1/leaves/requests/{id}/approve/` | `ADMIN`, `HR_MANAGER` | Planned |
| `POST` | `/api/v1/leaves/requests/{id}/reject/` | `ADMIN`, `HR_MANAGER` | Planned |

---

### 5.7 Payroll (Planned – Phase 5)

| Method | Endpoint | Allowed Roles | Status |
| :--- | :--- | :--- | :--- |
| `GET/POST` | `/api/v1/payroll/salary-structures/` | `ADMIN`, `HR_MANAGER` | Planned |
| `GET/POST` | `/api/v1/payroll/records/` | `ADMIN`, `HR_MANAGER` | Planned |
| `GET` | `/api/v1/payroll/my-payslips/` | Authenticated | Planned |

---

### 5.8 Notifications, Analytics & Audit Logs (Planned – Phases 5–6)

| Method | Endpoint | Allowed Roles | Status |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/notifications/` | Authenticated (Own) | Planned |
| `PATCH` | `/api/v1/notifications/{id}/read/` | Authenticated (Own) | Planned |
| `GET` | `/api/v1/analytics/dashboard/` | Role-scoped (`ADMIN`, `HR_MANAGER`, `EMPLOYEE`) | Planned |
| `GET` | `/api/v1/audit-logs/` | `ADMIN` | Planned |
