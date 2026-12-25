# Frontend Integration Guide – Smart HR and Employee Management System

**Prepared for:** Srilatha (Frontend Developer)  
**Backend Branch:** `feature/backend`  
**Frontend Branch:** `feature/frontend`  
**Backend Base URL:** `http://127.0.0.1:8000`  
**API Base Prefix:** `http://127.0.0.1:8000/api/v1`  
**Swagger UI:** `http://127.0.0.1:8000/api/docs/`  
**OpenAPI Schema:** `http://127.0.0.1:8000/api/schema/`

> **Important Security Note:** Never use or share the primary production/Supabase database credentials for local frontend testing. Configure an isolated development PostgreSQL/Supabase project in your own local `backend/.env`, or connect to a dedicated staging API URL.

---

## 1. Local Backend Setup (For Frontend Testing)

### 1.1 Clone & Switch Branch
```powershell
git clone https://github.com/kamalesh08-git/Smart_HR_and_Employee_Management_System.git
cd Smart_HR_and_Employee_Management_System
git checkout feature/backend
```

### 1.2 Python Virtual Environment & Dependencies
Requires **Python 3.11+**.
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 1.3 Environment Variable Configuration (`backend/.env`)
Copy `backend/.env.example` to `backend/.env` and fill in your **own isolated development PostgreSQL/Supabase credentials**:
```env
DJANGO_SECRET_KEY=<generate-random-key>
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=postgres
DB_USER=postgres.<your-dev-supabase-ref>
DB_PASSWORD=<your-dev-db-password>
DB_HOST=<your-dev-supabase-session-pooler-host>
DB_PORT=5432
DB_SSLMODE=require

CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000

JWT_ACCESS_TOKEN_LIFETIME_MINUTES=30
JWT_REFRESH_TOKEN_LIFETIME_DAYS=7
```

### 1.4 Database Migrations & Development Seeding
```powershell
python manage.py migrate
python manage.py seed_dev_data --password "YourDevSeedPassword123!"
```
This idempotent command seeds test accounts for all three roles:
- **Administrator:** `admin@smarthr.local` (`ADMIN`)
- **HR Manager:** `hr@smarthr.local` (`HR_MANAGER`)
- **Employee:** `employee@smarthr.local` (`EMPLOYEE`), `arjun@smarthr.local` (`EMPLOYEE`)

### 1.5 Start Backend Server
```powershell
python manage.py runserver 127.0.0.1:8000 --nothreading
```
*(Note: `--nothreading` reuses a single persistent Supabase Session Pooler connection cleanly during local development.)*
Verify health: open `http://127.0.0.1:8000/api/v1/health/` (expects HTTP `200` with `"database": "connected"`).

---

## 2. Frontend Environment Variables (`frontend/.env`)

Create `frontend/.env` (untracked by Git) for Vite:
```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```
Access it in React via `import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1"`.

---

## 3. Authentication & JWT Workflow

1. **Login (`POST /api/v1/auth/login/`):**
   ```json
   { "email": "hr@smarthr.local", "password": "<password>" }
   ```
   **Response (`200 OK`):**
   ```json
   {
     "access": "<jwt_access_token>",
     "refresh": "<jwt_refresh_token>",
     "user": {
       "id": 2,
       "email": "hr@smarthr.local",
       "first_name": "Priya",
       "last_name": "Sharma",
       "full_name": "Priya Sharma",
       "phone": "",
       "role": "HR_MANAGER",
       "role_display": "HR Manager",
       "is_active": true
     }
   }
   ```
2. **Attach Token to All Protected Requests:**
   ```http
   Authorization: Bearer <access_token>
   Content-Type: application/json
   ```
3. **Refresh Access Token (`POST /api/v1/auth/refresh/`):**
   Send `{"refresh": "<refresh_token>"}` on `401 Unauthorized` to obtain a fresh `access` token (and rotated `refresh` token).
4. **Logout (`POST /api/v1/auth/logout/`):**
   Send `{"refresh": "<refresh_token>"}` with `Authorization: Bearer <access_token>` to blacklist the refresh token, then clear stored tokens in the browser.

---

## 4. Complete API Endpoint List & Integration Examples

### System & Auth
- `GET /api/v1/health/` (Public)
- `POST /api/v1/auth/login/` (Public)
- `POST /api/v1/auth/refresh/` (Public)
- `POST /api/v1/auth/logout/` (Authenticated)
- `GET / PATCH /api/v1/auth/me/` (Authenticated)
- `POST /api/v1/auth/change-password/` (Authenticated)
- `GET / POST /api/v1/users/` and `GET / PATCH /api/v1/users/{id}/` (`ADMIN` only)

### Departments, Designations & Employees
- `GET / POST /api/v1/departments/`, `GET / PATCH / DELETE /api/v1/departments/{id}/`
- `GET / POST /api/v1/designations/`, `GET / PATCH / DELETE /api/v1/designations/{id}/`
- `GET / POST /api/v1/employees/?search=...&department=...&status=...&page=1&page_size=5`
- `GET / PATCH /api/v1/employees/{id}/`
- `POST /api/v1/employees/{id}/deactivate/` (`ADMIN`, `HR_MANAGER`)
- `GET /api/v1/employees/me/` (Authenticated)

### Attendance & Leaves
- `POST /api/v1/attendance/check-in/` (Authenticated)
- `POST /api/v1/attendance/check-out/` (Authenticated)
- `GET /api/v1/attendance/my-records/?date=YYYY-MM-DD&month=YYYY-MM&status=PRESENT`
- `GET /api/v1/attendance/summary/`
- `GET / POST / PATCH /api/v1/attendance/` (`ADMIN`, `HR_MANAGER`)
- `GET / POST /api/v1/leaves/types/`
- `GET /api/v1/leaves/balances/me/`
- `GET / POST /api/v1/leaves/requests/` (Accepts `leave_type` by ID or name, `start_date`/`from_date`, `end_date`/`to_date`, `reason`)
- `GET /api/v1/leaves/summary/`
- `POST /api/v1/leaves/requests/{id}/approve/` (`ADMIN`, `HR_MANAGER`)
- `POST /api/v1/leaves/requests/{id}/reject/` (`ADMIN`, `HR_MANAGER`, body: `{"rejection_reason": "..."}`)
- `POST /api/v1/leaves/requests/{id}/cancel/` (Owner or `ADMIN`/`HR_MANAGER`)

### Payroll & Payslips
- `GET / POST / PATCH /api/v1/payroll/salary-structures/` (`ADMIN`, `HR_MANAGER`)
- `POST /api/v1/payroll/generate/` (`ADMIN`, `HR_MANAGER`, body: `{"month": 12, "year": 2026, "working_days": 22}`)
- `GET /api/v1/payroll/records/?month=12&year=2026&department=...&status=DRAFT` (`ADMIN`, `HR_MANAGER`)
- `GET /api/v1/payroll/records/summary/` (`ADMIN`, `HR_MANAGER`)
- `POST /api/v1/payroll/records/{id}/finalize/` (`ADMIN`, `HR_MANAGER`)
- `POST /api/v1/payroll/records/{id}/release/` (`ADMIN`, `HR_MANAGER`)
- `GET /api/v1/payroll/my-salary/` (Authenticated)
- `GET /api/v1/payroll/my-payslips/` (Authenticated)
- `GET /api/v1/payroll/my-payslips/{id}/pdf/` (Returns `application/pdf` binary attachment)

### Dashboard Analytics (`GET /api/v1/analytics/dashboard/`)
Query params for `ADMIN` / `HR_MANAGER`: `?period=7d|30d|90d&department=All|IT|<id>` (or `&start_date=YYYY-MM-DD&end_date=YYYY-MM-DD`).

**Admin / HR Manager Response Shape (aligned directly with `dashboard.jsx` Recharts):**
```json
{
  "role": "HR_MANAGER",
  "date_range": { "start_date": "2026-12-19", "end_date": "2026-12-25" },
  "total_employees": 4,
  "active_employees": 4,
  "present_today": 2,
  "on_leave_today": 0,
  "pending_leave_requests": 1,
  "approved_leave_requests": 0,
  "rejected_leave_requests": 0,
  "monthly_payroll_total": "33000.00",
  "cards": [
    { "title": "Total Employees", "value": "4", "count": 4 },
    { "title": "Present Today", "value": "2", "count": 2 },
    { "title": "On Leave", "value": "0", "count": 0 },
    { "title": "Pending Leave Requests", "value": "1", "count": 1 }
  ],
  "department_distribution": [
    { "department": "Finance", "employees": 1 },
    { "department": "HR", "employees": 1 },
    { "department": "IT", "employees": 2 }
  ],
  "attendance_trends": [
    { "day": "2026-12-24", "date": "2026-12-24", "present": 1, "absent": 0 }
  ],
  "leave_status_summary": [
    { "status": "Approved", "requests": 0 },
    { "status": "Pending", "requests": 1 },
    { "status": "Rejected", "requests": 0 }
  ],
  "monthly_payroll_overview": [
    { "month": "Dec", "year": 2026, "month_number": 12, "amount": 33000.0 }
  ]
}
```

### CSV Exports & Notifications / Audit Logs
- `GET /api/v1/reports/employees/csv/` (`ADMIN`, `HR_MANAGER`)
- `GET /api/v1/reports/attendance/csv/` (`ADMIN`, `HR_MANAGER`)
- `GET /api/v1/reports/leaves/csv/` (`ADMIN`, `HR_MANAGER`)
- `GET /api/v1/reports/payroll/csv/` (`ADMIN`, `HR_MANAGER`)
- `GET /api/v1/reports/departments/csv/` (`ADMIN`, `HR_MANAGER`)
- `GET /api/v1/notifications/`, `GET /api/v1/notifications/unread-count/`, `PATCH /api/v1/notifications/{id}/read/`, `POST /api/v1/notifications/mark-all-read/`
- `GET /api/v1/audit-logs/` (`ADMIN` only)

---

## 5. CSV & PDF Download Instructions (Browser `fetch`)

Because CSV and PDF endpoints require `Authorization: Bearer <access_token>`, do **not** use `<a href="...">` directly. Fetch as a `Blob`:
```javascript
const downloadReport = async (endpoint, filename, acceptHeader = "*/*") => {
  const token = localStorage.getItem("access_token");
  const res = await fetch(`${import.meta.env.VITE_API_BASE_URL}${endpoint}`, {
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: acceptHeader,
    },
  });
  if (!res.ok) throw new Error("Download failed");
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
};
```

---

## 6. Frontend Changes Needed for Full Integration

1. **Create `frontend/src/services/api.js`** wrapping `fetch` with base URL, `Authorization: Bearer` header, automatic `401` refresh retry, and parsing `error.message` from `{"success": false, "error": {...}}`.
2. **Update `App.jsx` & `RoleDashboard.jsx`:**
   - Replace mock login with `POST /api/v1/auth/login/` and remove the temporary top-right role switcher dropdown once live auth is wired.
   - Map backend `user.role` (`ADMIN`, `HR_MANAGER`, `EMPLOYEE`) or use `user.role_display` (`"HR Manager"`, `"Employee"`, and map `"Administrator"`/`"ADMIN"` → `"Admin"` in sidebar menus).
3. **Replace local demo arrays** in `CreateAccount.jsx`, `Profile.jsx`, `ChangePassword.jsx`, `Employees.jsx`, `Departments.jsx`, `Designations.jsx`, `Attendance.jsx`, `ApplyLeave.jsx`, `LeaveRequests.jsx`, `Payroll.jsx`, `Salary.jsx`, `Payslips.jsx`, `Reports.jsx`, and `dashboard.jsx` with live API calls.
4. **Update `dashboard.jsx` & `Payslips.jsx` downloads:**
   - Point the 4 CSV buttons to `/reports/departments/csv/`, `/reports/attendance/csv/`, `/reports/leaves/csv/`, and `/reports/payroll/csv/`.
   - Point `Payslips.jsx` print/download action to `/payroll/my-payslips/{id}/pdf/`.

---

## 7. Common Integration Errors & Solutions

| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| CORS error in browser console | Frontend port not in `CORS_ALLOWED_ORIGINS` | Ensure Vite runs on `http://localhost:5173` or add origin to `backend/.env` |
| `401 Unauthorized` | Missing/expired `Bearer` token | Send `Authorization: Bearer <access>` or refresh via `/auth/refresh/` |
| `403 Forbidden` | Role lacks access (e.g., `EMPLOYEE` hitting `/reports/payroll/csv/`) | Gate UI buttons by `user.role` (`ADMIN` / `HR_MANAGER`) |
| `400 Bad Request` on Leave | Past date, `end_date < start_date`, overlap, or low balance | Display `response.error.message` / `response.error.details` |
| `409 Conflict` on Payroll | Monthly payroll already generated for that `(month, year)` | Query `GET /api/v1/payroll/records/?month=...&year=...` instead |
