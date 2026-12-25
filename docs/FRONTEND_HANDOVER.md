# Frontend Developer Handover – Smart HR and Employee Management System

**Handover Date:** 25 December 2026  
**From:** Kamalesh S (Team Lead / Backend)  
**To:** Srilatha (Frontend & UI/UX Developer)  
**Backend Branch:** `feature/backend`  
**Frontend Branch:** `feature/frontend`

---

## 1. Safe Local Backend Setup (Windows PowerShell)

> **Security Rule:** Primary Supabase credentials (`backend/.env`) are never shared in Git or documentation. Use your own isolated free-tier Supabase project (or local PostgreSQL instance) for local frontend testing.

### 1.1 Pull Latest Backend Code
```powershell
git clone https://github.com/kamalesh08-git/Smart_HR_and_Employee_Management_System.git
cd Smart_HR_and_Employee_Management_System
git checkout feature/backend
git pull origin feature/backend
```

### 1.2 Python Virtual Environment & Dependencies
Requires **Python 3.11+**:
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 1.3 Configure Safe Development Database (`backend/.env`)
Create `backend/.env` from `backend/.env.example` using your **own isolated development PostgreSQL/Supabase project** (never production credentials):
```env
DJANGO_SECRET_KEY=<generate-a-random-50-char-key>
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=postgres
DB_USER=postgres.<your-isolated-dev-project-ref>
DB_PASSWORD=<your-isolated-dev-db-password>
DB_HOST=<your-supabase-session-pooler-host>
DB_PORT=5432
DB_SSLMODE=require

CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000

JWT_ACCESS_TOKEN_LIFETIME_MINUTES=30
JWT_REFRESH_TOKEN_LIFETIME_DAYS=7
```

### 1.4 Run Migrations & Seed Safe Dev Accounts
```powershell
python manage.py migrate
python manage.py seed_dev_data --password "YourLocalDevPassword123!"
```
Seeded test accounts (for local dev DB only):
- **Admin (`ADMIN`):** `admin@smarthr.local`
- **HR Manager (`HR_MANAGER`):** `hr@smarthr.local`
- **Employee (`EMPLOYEE`):** `employee@smarthr.local` (`EMP003`), `arjun@smarthr.local` (`EMP004`)

### 1.5 Start Backend Server
```powershell
python manage.py runserver 127.0.0.1:8000 --nothreading
```
*(Tip: `--nothreading` reuses the single persistent Supavisor connection cleanly for snappy local responses.)*

- **Backend Base URL:** `http://127.0.0.1:8000`
- **API v1 Base URL:** `http://127.0.0.1:8000/api/v1`
- **Swagger UI:** `http://127.0.0.1:8000/api/docs/`
- **OpenAPI Schema:** `http://127.0.0.1:8000/api/schema/`

---

## 2. Required Frontend Environment Variables

Create `frontend/.env` (untracked by Git):
```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

---

## 3. Authentication Workflow & Role Mapping

1. **Login (`POST /api/v1/auth/login/`):**
   ```json
   { "email": "hr@smarthr.local", "password": "YourLocalDevPassword123!" }
   ```
   Returns `access`, `refresh`, and `user` (`id`, `email`, `first_name`, `last_name`, `full_name`, `phone`, `role`, `role_display`, `is_active`).
2. **Role Mapping:**
   - Backend `role`: `"ADMIN"` | `"HR_MANAGER"` | `"EMPLOYEE"`
   - Backend `role_display`: `"Administrator"` | `"HR Manager"` | `"Employee"`
   - Your `RoleDashboard.jsx` currently checks `"Admin"`, `"HR Manager"`, `"Employee"` — map `ADMIN -> "Admin"` and use `user.role_display` (or normalize on login) so menu guards match seamlessly.
3. **Authorized Requests:**
   ```http
   Authorization: Bearer <access_token>
   ```
4. **Token Refresh (`POST /api/v1/auth/refresh/`):**
   Send `{"refresh": "<refresh_token>"}`; note `ROTATE_REFRESH_TOKENS = True`, so store the newly returned `refresh` token alongside `access`.
5. **Logout (`POST /api/v1/auth/logout/`):**
   Send `{"refresh": "<refresh_token>"}` with Bearer token, then clear `localStorage`.

---

## 4. Verified API Endpoints & Request/Response Examples

All endpoints below were verified live against Django + Supabase PostgreSQL on **25 December 2026**:

| Category | Verified Endpoints | Notes |
| :--- | :--- | :--- |
| **System & Docs** | `GET /api/v1/health/`, `GET /api/schema/`, `GET /api/docs/` | `200 OK`, CORS verified for `http://localhost:5173` |
| **Auth & Users** | `POST /auth/login/`, `/refresh/`, `/logout/`, `GET/PATCH /auth/me/`, `POST /auth/change-password/`, `GET/POST /users/`, `GET/PATCH /users/{id}/` | `ADMIN` only for `/users/` |
| **Organization** | `GET/POST/PATCH/DELETE /departments/`, `/designations/` | Auto-codes `DEPT001`, `DES001`; `name` alias supported on designations |
| **Employees** | `GET/POST /employees/`, `GET/PATCH /employees/{id}/`, `POST /employees/{id}/deactivate/`, `GET /employees/me/` | Search `?search=`, filter `?department=&status=`, pagination `?page=1&page_size=5` |
| **Attendance** | `POST /attendance/check-in/`, `/check-out/`, `GET /attendance/my-records/`, `/attendance/summary/`, `GET/POST/PATCH /attendance/` | Timezone-aware timestamps + `duration` (`"8h 30m"` / `"In progress"`) |
| **Leaves** | `GET/POST /leaves/types/`, `GET /leaves/balances/me/`, `GET /leaves/summary/`, `GET/POST /leaves/requests/`, `POST /leaves/requests/{id}/approve/`, `/reject/`, `/cancel/` | Reject requires `{"rejection_reason": "..."}` |
| **Payroll** | `GET/POST/PATCH /payroll/salary-structures/`, `POST /payroll/generate/`, `GET /payroll/records/`, `/summary/`, `POST /payroll/records/{id}/finalize/`, `/release/`, `GET /payroll/my-salary/`, `GET /payroll/my-payslips/`, `GET /payroll/my-payslips/{id}/pdf/` | `409` on duplicate month/year; PDF returns `application/pdf` |
| **Analytics & CSV** | `GET /analytics/dashboard/`, `GET /reports/{employees,attendance,leaves,payroll,departments}/csv/` | Role-scoped analytics; CSVs sanitized against formula injection |
| **Notifications & Audit** | `GET /notifications/`, `/unread-count/`, `PATCH /notifications/{id}/read/`, `POST /notifications/mark-all-read/`, `GET /audit-logs/` | `/audit-logs/` returns `200` for `ADMIN` and `403` for `EMPLOYEE` |

---

## 5. Dashboard Analytics, CSV & PDF Integration

### 5.1 Dashboard Analytics (`GET /api/v1/analytics/dashboard/?period=7d&department=All`)
- Recharts keys match `frontend/src/pages/dashboard.jsx` directly:
  - `department_distribution` → `[{ "department": "IT", "employees": 2 }, ...]`
  - `attendance_trends` → `[{ "day": "2026-12-24", "present": 1, "absent": 0 }, ...]`
  - `leave_status_summary` → `[{ "status": "Approved", "requests": 0 }, { "status": "Pending", "requests": 1 }, { "status": "Rejected", "requests": 0 }]`
  - `monthly_payroll_overview` → `[{ "month": "Dec", "amount": 33000.0 }, ...]`
  - `cards` → KPI summary cards for both Admin/HR Manager and Employee roles.

### 5.2 CSV & PDF Downloads (Authenticated `Blob` Fetch)
Never open CSV or PDF URLs in a raw `<a href>` (headers won't include the JWT token). Use `fetch` + `URL.createObjectURL(blob)`:
- CSV endpoints accept `Accept: text/csv` or `*/*` and return `Content-Type: text/csv; charset=utf-8` + `Content-Disposition: attachment; filename="..."`.
- PDF endpoint (`/api/v1/payroll/my-payslips/{id}/pdf/`) accepts `Accept: application/pdf` or `*/*` and returns `Content-Type: application/pdf` + `Content-Disposition: attachment; filename="payslip-EMP003-2026-12.pdf"`.

---

## 6. Mock Data to Replace in `frontend/src/`

1. `App.jsx`: Replace mock `isLoggedIn` & top-right role `<select>` with `POST /api/v1/auth/login/` + token persistence.
2. `CreateAccount.jsx`, `Profile.jsx`, `ChangePassword.jsx`: Wire to `POST /users/`, `GET/PATCH /auth/me/`, and `POST /auth/change-password/`.
3. `Departments.jsx`, `Designations.jsx`, `Employees.jsx`: Replace `initialDepartments`, `initialDesignations`, and `employees` state arrays with `/departments/`, `/designations/`, `/employees/`, and `/employees/{id}/deactivate/`.
4. `Attendance.jsx`: Replace demo array & local timers with `/attendance/check-in/`, `/check-out/`, `/my-records/`, `/summary/`, and `/attendance/`.
5. `ApplyLeave.jsx`, `LeaveRequests.jsx`: Replace demo arrays with `/leaves/types/`, `/leaves/balances/me/`, `/leaves/requests/`, `/approve/`, `/reject/`, `/cancel/`.
6. `Payroll.jsx`, `Salary.jsx`, `Payslips.jsx`: Replace demo payroll arrays & `window.open` HTML print with `/payroll/records/`, `/generate/`, `/finalize/`, `/release/`, `/my-salary/`, `/my-payslips/`, and `/my-payslips/{id}/pdf/`.
7. `dashboard.jsx`, `Reports.jsx`: Replace hardcoded chart arrays and browser-only `downloadCSV()` with `GET /analytics/dashboard/` and the 5 `/reports/*/csv/` endpoints.

---

## 7. Known Limitations & Troubleshooting

- **Known Limitations:**
  - `frontend/` currently still has mock demo data (`origin/feature/frontend` at `30520bf`) and has not been modified by the backend team.
  - Email notifications via SMTP and Celery/Redis async workers are deferred to post-core phases.
  - Statutory PF/ESI/tax slabs are intentionally not hardcoded; salary structures use configurable `basic_salary`, `allowances`, and `deductions`.
- **Troubleshooting:**
  - *Slow/intermittent connections in local dev:* Start Django with `--nothreading` (`python manage.py runserver 127.0.0.1:8000 --nothreading`) when using remote Supabase Session Pooler.
  - *CORS blocked:* Confirm Vite is on `http://localhost:5173` (or add your port to `CORS_ALLOWED_ORIGINS` in `backend/.env`).
  - *401 on refresh:* Ensure you replace the stored `refresh` token whenever `/auth/refresh/` returns a new rotated `refresh` token.
