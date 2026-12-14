# Database Schema Design – Smart HR and Employee Management System

## 1. Database Engine & Conventions

- **Database Engine:** Supabase PostgreSQL (`django.db.backends.postgresql` via `psycopg` with SSL enabled)
- **Primary Key Strategy:** `BIGINT` auto-incrementing surrogate keys (`BigAutoField`)
- **Timestamps:** Every domain table inherits `created_at` (`TIMESTAMPTZ`, auto-populated on insert) and `updated_at` (`TIMESTAMPTZ`, auto-updated on save) from `apps.core.models.TimeStampedModel`.
- **Naming Convention:** Standard Django `<app_label>_<model_name>` table naming.

---

## 2. Implementation Status Summary

| Table Name | Django Model | Status | Notes |
| :--- | :--- | :--- | :--- |
| `accounts_user` | `apps.accounts.models.User` | **Implemented (Day 1)** | Model & initial migration created; DB apply pending PostgreSQL setup |
| `departments_department` | `apps.departments.models.Department` | Planned | Scheduled for Phase 3 |
| `departments_designation` | `apps.departments.models.Designation` | Planned | Scheduled for Phase 3 |
| `employees_employee` | `apps.employees.models.Employee` | Planned | Scheduled for Phase 3 |
| `attendance_attendancerecord` | `apps.attendance.models.AttendanceRecord` | Planned | Scheduled for Phase 4 |
| `leaves_leavetype` | `apps.leaves.models.LeaveType` | Planned | Scheduled for Phase 4 |
| `leaves_leavebalance` | `apps.leaves.models.LeaveBalance` | Planned | Scheduled for Phase 4 |
| `leaves_leaverequest` | `apps.leaves.models.LeaveRequest` | Planned | Scheduled for Phase 4 |
| `payroll_salarystructure` | `apps.payroll.models.SalaryStructure` | Planned | Scheduled for Phase 5 |
| `payroll_payrollrecord` | `apps.payroll.models.PayrollRecord` | Planned | Scheduled for Phase 5 |
| `notifications_notification` | `apps.notifications.models.Notification` | Planned | Scheduled for Phase 5 |
| `audit_logs_auditlog` | `apps.audit_logs.models.AuditLog` | Planned | Scheduled for Phase 6 |

---

## 3. Implemented Tables (Day 1)

### 3.1 `accounts_user` (`apps.accounts.models.User`)

Custom `AUTH_USER_MODEL` using email as the authentication identifier (`USERNAME_FIELD = "email"`).

| Column | Type | Constraints / Indexes | Validation / Business Rules |
| :--- | :--- | :--- | :--- |
| `id` | `BIGINT` | `PRIMARY KEY` | Auto-generated |
| `password` | `VARCHAR(128)` | `NOT NULL` | Django PBKDF2/Argon2 password hash |
| `email` | `VARCHAR(254)` | `UNIQUE`, `NOT NULL`, `INDEX` | Normalized lowercase email |
| `first_name` | `VARCHAR(150)` | `NOT NULL`, default `""` | Trimmed string |
| `last_name` | `VARCHAR(150)` | `NOT NULL`, default `""` | Trimmed string |
| `role` | `VARCHAR(20)` | `NOT NULL`, `INDEX`, default `'EMPLOYEE'` | Enum: `ADMIN`, `HR_MANAGER`, `EMPLOYEE` |
| `is_active` | `BOOLEAN` | `NOT NULL`, `INDEX`, default `TRUE` | Soft disable without deleting history |
| `is_staff` | `BOOLEAN` | `NOT NULL`, default `FALSE` | Django admin site access |
| `is_superuser` | `BOOLEAN` | `NOT NULL`, default `FALSE` | Django superuser flag |
| `last_login` | `TIMESTAMPTZ` | `NULLABLE` | Managed by Django auth |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | Auto-set on creation |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL` | Auto-updated on save |

---

## 4. Planned Tables (Future Days)

### 4.1 `departments_department` (Planned)

- **PK:** `id` (`BIGINT`)
- **Columns:** `name` (`VARCHAR(100)`, `UNIQUE`), `code` (`VARCHAR(20)`, `UNIQUE`), `description` (`TEXT`), `manager_id` (`FK -> employees_employee.id`, `ON DELETE SET NULL`, `NULLABLE`), `is_active` (`BOOLEAN`), `created_at`, `updated_at`.
- **Indexes:** `(code)`, `(is_active)`.

### 4.2 `departments_designation` (Planned)

- **PK:** `id` (`BIGINT`)
- **Columns:** `department_id` (`FK -> departments_department.id`, `ON DELETE PROTECT`), `title` (`VARCHAR(100)`), `level` (`VARCHAR(50)`), `description` (`TEXT`), `is_active` (`BOOLEAN`), `created_at`, `updated_at`.
- **Constraints:** `UNIQUE (department_id, title)`.

### 4.3 `employees_employee` (Planned)

- **PK:** `id` (`BIGINT`)
- **Columns:** `user_id` (`OneToOne -> accounts_user.id`, `ON DELETE CASCADE`, `UNIQUE`), `employee_code` (`VARCHAR(30)`, `UNIQUE`), `department_id` (`FK -> departments_department.id`, `ON DELETE PROTECT`), `designation_id` (`FK -> departments_designation.id`, `ON DELETE PROTECT`), `manager_id` (`FK -> employees_employee.id`, `ON DELETE SET NULL`, `NULLABLE`), `phone` (`VARCHAR(20)`), `date_of_birth` (`DATE`), `date_of_joining` (`DATE`), `employment_type` (`VARCHAR(20)`), `employment_status` (`VARCHAR(20)`), `address` (`TEXT`), `emergency_contact_name` (`VARCHAR(150)`), `emergency_contact_phone` (`VARCHAR(20)`), `created_at`, `updated_at`.
- **Validation & Indexes:** `manager_id != id` (cannot report to self); `date_of_joining >= date_of_birth`; indexes on `(employee_code)`, `(department_id, employment_status)`.

### 4.4 `attendance_attendancerecord` (Planned)

- **PK:** `id` (`BIGINT`)
- **Columns:** `employee_id` (`FK -> employees_employee.id`, `ON DELETE CASCADE`), `date` (`DATE`), `check_in_time` (`TIMESTAMPTZ`, `NULLABLE`), `check_out_time` (`TIMESTAMPTZ`, `NULLABLE`), `work_hours` (`DECIMAL(5,2)`, default `0.00`), `status` (`VARCHAR(20)`), `notes` (`TEXT`), `created_at`, `updated_at`.
- **Constraints & Validation:** `UNIQUE (employee_id, date)`; `check_out_time > check_in_time` when both present; `work_hours >= 0`; index on `(date, status)`.

### 4.5 `leaves_leavetype` (Planned)

- **PK:** `id` (`BIGINT`)
- **Columns:** `name` (`VARCHAR(80)`, `UNIQUE`), `code` (`VARCHAR(20)`, `UNIQUE`), `default_days_per_year` (`INTEGER`, `>= 0`), `is_paid` (`BOOLEAN`), `carry_forward_allowed` (`BOOLEAN`), `max_carry_forward_days` (`INTEGER`, `>= 0`), `is_active` (`BOOLEAN`), `created_at`, `updated_at`.

### 4.6 `leaves_leavebalance` (Planned)

- **PK:** `id` (`BIGINT`)
- **Columns:** `employee_id` (`FK -> employees_employee.id`, `ON DELETE CASCADE`), `leave_type_id` (`FK -> leaves_leavetype.id`, `ON DELETE PROTECT`), `year` (`INTEGER`), `allocated_days` (`DECIMAL(5,2)`), `used_days` (`DECIMAL(5,2)`), `remaining_days` (`DECIMAL(5,2)`), `created_at`, `updated_at`.
- **Constraints & Validation:** `UNIQUE (employee_id, leave_type_id, year)`; `allocated_days >= 0`, `used_days >= 0`, `remaining_days >= 0`.

### 4.7 `leaves_leaverequest` (Planned)

- **PK:** `id` (`BIGINT`)
- **Columns:** `employee_id` (`FK -> employees_employee.id`, `ON DELETE CASCADE`), `leave_type_id` (`FK -> leaves_leavetype.id`, `ON DELETE PROTECT`), `start_date` (`DATE`), `end_date` (`DATE`), `total_days` (`DECIMAL(5,2)`), `reason` (`TEXT`), `status` (`VARCHAR(20)`), `reviewed_by_id` (`FK -> accounts_user.id`, `ON DELETE SET NULL`, `NULLABLE`), `reviewed_at` (`TIMESTAMPTZ`, `NULLABLE`), `review_comment` (`TEXT`), `created_at`, `updated_at`.
- **Validation & Indexes:** `end_date >= start_date`; `total_days > 0`; prevent overlapping approved/pending requests; indexes on `(employee_id, status)`, `(start_date, end_date)`.

### 4.8 `payroll_salarystructure` (Planned)

- **PK:** `id` (`BIGINT`)
- **Columns:** `employee_id` (`OneToOne -> employees_employee.id`, `ON DELETE CASCADE`, `UNIQUE`), `basic_salary` (`DECIMAL(12,2)`), `hra` (`DECIMAL(12,2)`), `allowances` (`DECIMAL(12,2)`), `tax_deduction` (`DECIMAL(12,2)`), `pf_deduction` (`DECIMAL(12,2)`), `other_deductions` (`DECIMAL(12,2)`), `currency` (`VARCHAR(3)`, default `'INR'`), `effective_from` (`DATE`), `is_active` (`BOOLEAN`), `created_at`, `updated_at`.
- **Validation:** All monetary components `>= 0`.

### 4.9 `payroll_payrollrecord` (Planned)

- **PK:** `id` (`BIGINT`)
- **Columns:** `employee_id` (`FK -> employees_employee.id`, `ON DELETE PROTECT`), `salary_structure_id` (`FK -> payroll_salarystructure.id`, `ON DELETE PROTECT`), `pay_period_month` (`SMALLINT`, `1..12`), `pay_period_year` (`SMALLINT`), `working_days` (`SMALLINT`, `>= 0`), `payable_days` (`DECIMAL(5,2)`, `>= 0`), `gross_salary` (`DECIMAL(12,2)`), `total_deductions` (`DECIMAL(12,2)`), `net_salary` (`DECIMAL(12,2)`), `payment_status` (`VARCHAR(20)`), `paid_at` (`TIMESTAMPTZ`, `NULLABLE`), `generated_by_id` (`FK -> accounts_user.id`, `ON DELETE PROTECT`), `created_at`, `updated_at`.
- **Constraints & Indexes:** `UNIQUE (employee_id, pay_period_month, pay_period_year)`; `net_salary >= 0`; index on `(pay_period_year, pay_period_month, payment_status)`.

### 4.10 `notifications_notification` (Planned)

- **PK:** `id` (`BIGINT`)
- **Columns:** `recipient_id` (`FK -> accounts_user.id`, `ON DELETE CASCADE`), `title` (`VARCHAR(200)`), `message` (`TEXT`), `notification_type` (`VARCHAR(20)`), `is_read` (`BOOLEAN`, default `FALSE`), `read_at` (`TIMESTAMPTZ`, `NULLABLE`), `reference_type` (`VARCHAR(50)`), `reference_id` (`BIGINT`, `NULLABLE`), `created_at`, `updated_at`.
- **Indexes:** `(recipient_id, is_read, created_at)`.

### 4.11 `audit_logs_auditlog` (Planned)

- **PK:** `id` (`BIGINT`)
- **Columns:** `actor_id` (`FK -> accounts_user.id`, `ON DELETE SET NULL`, `NULLABLE`), `action` (`VARCHAR(30)`), `entity_type` (`VARCHAR(100)`), `entity_id` (`VARCHAR(64)`), `changes` (`JSONB`), `ip_address` (`INET`, `NULLABLE`), `user_agent` (`TEXT`), `created_at`, `updated_at`.
- **Indexes:** `(entity_type, entity_id)`, `(actor_id, created_at)`.
