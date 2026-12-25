# Database Schema Design – Smart HR and Employee Management System

## 1. Database Engine & Conventions

- **Database Engine:** Supabase PostgreSQL (`django.db.backends.postgresql` via `psycopg` with `DB_SSLMODE=require`)
- **Primary Key Strategy:** `BIGINT` auto-incrementing surrogate keys (`BigAutoField`)
- **Timestamps:** Every domain table inherits `created_at` (`TIMESTAMPTZ`, indexed) and `updated_at` (`TIMESTAMPTZ`) from `apps.core.models.TimeStampedModel`.

---

## 2. Implementation Status Summary

| Table Name | Django Model | Model & Migration Status | Live Supabase DB Apply |
| :--- | :--- | :--- | :--- |
| `accounts_user` | `apps.accounts.models.User` | **Implemented** (`0001_initial`, `0002_user_phone`) | **Applied & Verified** (25 Dec 2026) |
| `departments_department` | `apps.departments.models.Department` | **Implemented** (`0001_initial`, `0002_initial`) | **Applied & Verified** (25 Dec 2026) |
| `departments_designation` | `apps.departments.models.Designation` | **Implemented** (`0001_initial`, `0002_initial`) | **Applied & Verified** (25 Dec 2026) |
| `employees_employee` | `apps.employees.models.Employee` | **Implemented** (`0001_initial`) | **Applied & Verified** (25 Dec 2026) |
| `attendance_attendancerecord` | `apps.attendance.models.AttendanceRecord` | **Implemented** (`0001_initial`) | **Applied & Verified** (25 Dec 2026) |
| `leaves_leavetype` | `apps.leaves.models.LeaveType` | **Implemented** (`0001_initial`) | **Applied & Verified** (25 Dec 2026) |
| `leaves_leavebalance` | `apps.leaves.models.LeaveBalance` | **Implemented** (`0001_initial`) | **Applied & Verified** (25 Dec 2026) |
| `leaves_leaverequest` | `apps.leaves.models.LeaveRequest` | **Implemented** (`0001_initial`) | **Applied & Verified** (25 Dec 2026) |
| `payroll_salarystructure` | `apps.payroll.models.SalaryStructure` | **Implemented** (`0001_initial`) | **Applied & Verified** (25 Dec 2026) |
| `payroll_payrollrecord` | `apps.payroll.models.PayrollRecord` | **Implemented** (`0001_initial`) | **Applied & Verified** (25 Dec 2026) |
| `notifications_notification` | `apps.notifications.models.Notification` | **Implemented** (`0001_initial`) | **Applied & Verified** (25 Dec 2026) |
| `audit_logs_auditlog` | `apps.audit_logs.models.AuditLog` | **Implemented** (`0001_initial`) | **Applied & Verified** (25 Dec 2026) |

---

## 3. Implemented Tables & Constraints

### 3.1 `accounts_user` (`apps.accounts.models.User`)
- **Fields:** `id` (PK), `password`, `email` (`UNIQUE`, `INDEX`), `first_name`, `last_name`, `phone`, `role` (`ADMIN | HR_MANAGER | EMPLOYEE`, `INDEX`), `is_active` (`INDEX`), `is_staff`, `is_superuser`, `last_login`, `created_at`, `updated_at`.
- **Indexes:** `idx_user_role_active` on `(role, is_active)`.

### 3.2 `departments_department` & `departments_designation`
- **`departments_department`:** `id` (PK), `name` (`UNIQUE`), `code` (`UNIQUE`, auto `DEPT001`), `description`, `manager_id` (`FK -> employees_employee`, `SET NULL`), `is_active`, `created_at`, `updated_at`.
- **`departments_designation`:** `id` (PK), `department_id` (`FK -> departments_department`, `PROTECT`, nullable for standalone titles), `title`, `code` (`UNIQUE`, auto `DES001`), `level`, `description`, `is_active`, `created_at`, `updated_at`.
- **Constraint:** `uq_designation_department_title` on `(department_id, title)`.

### 3.3 `employees_employee`
- **Fields:** `id` (PK), `user_id` (`OneToOne -> accounts_user`, `SET NULL`, nullable), `employee_code` (`UNIQUE`, auto `EMP001`), `first_name`, `last_name`, `email` (`UNIQUE`), `phone`, `department_id` (`FK -> departments_department`, `PROTECT`), `designation_id` (`FK -> departments_designation`, `PROTECT`), `manager_id` (`FK -> self`, `SET NULL`), `date_of_birth`, `date_of_joining`, `employment_type`, `employment_status`, `is_active`, `address`, `emergency_contact_name`, `emergency_contact_phone`, `created_at`, `updated_at`.
- **Indexes:** `idx_emp_dept_status`, `idx_emp_active_status`.
- **Validation:** Self-reporting prevented; `date_of_joining >= date_of_birth`.

### 3.4 `attendance_attendancerecord`
- **Fields:** `id` (PK), `employee_id` (`FK -> employees_employee`, `CASCADE`), `date` (`INDEX`), `check_in_time` (`TIMESTAMPTZ`), `check_out_time` (`TIMESTAMPTZ`), `work_hours` (`DECIMAL(5,2)`), `status` (`PRESENT | ABSENT | HALF_DAY | LATE | ON_LEAVE | HOLIDAY`), `notes`, `created_at`, `updated_at`.
- **Constraint & Index:** `uq_attendance_employee_date` on `(employee_id, date)`; `idx_att_date_status`.

### 3.5 `leaves_leavetype`, `leaves_leavebalance`, `leaves_leaverequest`
- **`leaves_leavetype`:** `id` (PK), `name` (`UNIQUE`), `code` (`UNIQUE`, auto `LV001`), `default_days_per_year`, `is_paid`, `carry_forward_allowed`, `max_carry_forward_days`, `is_active`, `created_at`, `updated_at`.
- **`leaves_leavebalance`:** `id` (PK), `employee_id` (`CASCADE`), `leave_type_id` (`PROTECT`), `year`, `allocated_days`, `used_days`, `remaining_days`, `created_at`, `updated_at`. Unique `(employee_id, leave_type_id, year)`.
- **`leaves_leaverequest`:** `id` (PK), `employee_id` (`CASCADE`), `leave_type_id` (`PROTECT`), `start_date`, `end_date`, `total_days`, `reason`, `status` (`PENDING | APPROVED | REJECTED | CANCELLED`), `reviewed_by_id` (`FK -> accounts_user`, `SET NULL`), `reviewed_at`, `review_comment`, `created_at`, `updated_at`. Indexes `idx_leave_emp_status`, `idx_leave_dates`.

### 3.6 `payroll_salarystructure` & `payroll_payrollrecord`
- **`payroll_salarystructure`:** `id` (PK), `employee_id` (`OneToOne -> employees_employee`, `CASCADE`), `basic_salary` (`DECIMAL(12,2)`), `allowances` (`DECIMAL(12,2)`), `deductions` (`DECIMAL(12,2)`), `currency`, `effective_from`, `is_active`, `created_at`, `updated_at`.
- **`payroll_payrollrecord`:** `id` (PK), `employee_id` (`PROTECT`), `salary_structure_id` (`PROTECT`), `pay_period_month`, `pay_period_year`, `working_days`, `payable_days`, `basic_salary`, `allowances`, `gross_salary`, `total_deductions`, `net_salary`, `payment_status` (`DRAFT | FINALIZED | PAID`), `paid_at`, `generated_by_id` (`FK -> accounts_user`, `SET NULL`), `created_at`, `updated_at`. Unique `(employee_id, pay_period_month, pay_period_year)`.

### 3.7 `notifications_notification` & `audit_logs_auditlog`
- **`notifications_notification`:** `id` (PK), `recipient_id` (`FK -> accounts_user`, `CASCADE`), `title`, `message`, `notification_type` (`LEAVE | PAYROLL | ATTENDANCE | SYSTEM`), `is_read`, `read_at`, `reference_type`, `reference_id`, `created_at`, `updated_at`. Index `idx_notif_recip_read`.
- **`audit_logs_auditlog`:** `id` (PK), `actor_id` (`FK -> accounts_user`, `SET NULL`), `action`, `entity_type`, `entity_id`, `changes` (`JSONB` with sensitive keys redacted), `ip_address` (`INET`), `user_agent`, `created_at`, `updated_at`. Indexes `idx_audit_entity`, `idx_audit_actor_time`.
