# Entity-Relationship (ER) Diagram

> **Implementation Status Legend:**
> - **Implemented (Day 1):** `accounts_user`
> - **Planned (Days 2–10):** All remaining domain tables (`departments_*`, `employees_*`, `attendance_*`, `leaves_*`, `payroll_*`, `notifications_*`, `audit_logs_*`)

```mermaid
erDiagram
    ACCOUNTS_USER ||--o| EMPLOYEES_EMPLOYEE : "has profile (1:0..1)"
    ACCOUNTS_USER ||--o{ LEAVES_LEAVEREQUEST : "reviews (1:N)"
    ACCOUNTS_USER ||--o{ PAYROLL_PAYROLLRECORD : "generates (1:N)"
    ACCOUNTS_USER ||--o{ NOTIFICATIONS_NOTIFICATION : "receives (1:N)"
    ACCOUNTS_USER ||--o{ AUDIT_LOGS_AUDITLOG : "performs (1:N)"

    DEPARTMENTS_DEPARTMENT ||--o{ DEPARTMENTS_DESIGNATION : "contains (1:N)"
    DEPARTMENTS_DEPARTMENT ||--o{ EMPLOYEES_EMPLOYEE : "employs (1:N)"
    DEPARTMENTS_DEPARTMENT o|--o| EMPLOYEES_EMPLOYEE : "managed by (0..1:1)"
    DEPARTMENTS_DESIGNATION ||--o{ EMPLOYEES_EMPLOYEE : "assigned to (1:N)"

    EMPLOYEES_EMPLOYEE o|--o{ EMPLOYEES_EMPLOYEE : "reports to (manager)"
    EMPLOYEES_EMPLOYEE ||--o{ ATTENDANCE_ATTENDANCERECORD : "logs (1:N)"
    EMPLOYEES_EMPLOYEE ||--o{ LEAVES_LEAVEBALANCE : "holds (1:N)"
    EMPLOYEES_EMPLOYEE ||--o{ LEAVES_LEAVEREQUEST : "submits (1:N)"
    EMPLOYEES_EMPLOYEE ||--o| PAYROLL_SALARYSTRUCTURE : "has structure (1:0..1)"
    EMPLOYEES_EMPLOYEE ||--o{ PAYROLL_PAYROLLRECORD : "receives (1:N)"

    LEAVES_LEAVETYPE ||--o{ LEAVES_LEAVEBALANCE : "allocates (1:N)"
    LEAVES_LEAVETYPE ||--o{ LEAVES_LEAVEREQUEST : "categorizes (1:N)"

    PAYROLL_SALARYSTRUCTURE ||--o{ PAYROLL_PAYROLLRECORD : "basis for (1:N)"

    ACCOUNTS_USER {
        bigint id PK
        varchar email UK "Unique login identifier"
        varchar first_name
        varchar last_name
        varchar role "ADMIN | HR_MANAGER | EMPLOYEE"
        boolean is_active
        boolean is_staff
        boolean is_superuser
        timestamptz last_login
        timestamptz created_at
        timestamptz updated_at
    }

    DEPARTMENTS_DEPARTMENT {
        bigint id PK
        varchar name UK
        varchar code UK
        text description
        bigint manager_id FK "Nullable -> EMPLOYEES_EMPLOYEE"
        boolean is_active
        timestamptz created_at
        timestamptz updated_at
    }

    DEPARTMENTS_DESIGNATION {
        bigint id PK
        bigint department_id FK
        varchar title
        varchar level
        text description
        boolean is_active
        timestamptz created_at
        timestamptz updated_at
    }

    EMPLOYEES_EMPLOYEE {
        bigint id PK
        bigint user_id FK,UK "OneToOne -> ACCOUNTS_USER"
        varchar employee_code UK
        bigint department_id FK
        bigint designation_id FK
        bigint manager_id FK "Nullable self-FK"
        varchar phone
        date date_of_birth
        date date_of_joining
        varchar employment_type
        varchar employment_status
        text address
        varchar emergency_contact_name
        varchar emergency_contact_phone
        timestamptz created_at
        timestamptz updated_at
    }

    ATTENDANCE_ATTENDANCERECORD {
        bigint id PK
        bigint employee_id FK
        date date
        timestamptz check_in_time
        timestamptz check_out_time
        decimal work_hours
        varchar status "PRESENT | ABSENT | HALF_DAY | LATE | ON_LEAVE | HOLIDAY"
        text notes
        timestamptz created_at
        timestamptz updated_at
    }

    LEAVES_LEAVETYPE {
        bigint id PK
        varchar name UK
        varchar code UK
        int default_days_per_year
        boolean is_paid
        boolean carry_forward_allowed
        int max_carry_forward_days
        boolean is_active
        timestamptz created_at
        timestamptz updated_at
    }

    LEAVES_LEAVEBALANCE {
        bigint id PK
        bigint employee_id FK
        bigint leave_type_id FK
        int year
        decimal allocated_days
        decimal used_days
        decimal remaining_days
        timestamptz created_at
        timestamptz updated_at
    }

    LEAVES_LEAVEREQUEST {
        bigint id PK
        bigint employee_id FK
        bigint leave_type_id FK
        date start_date
        date end_date
        decimal total_days
        text reason
        varchar status "PENDING | APPROVED | REJECTED | CANCELLED"
        bigint reviewed_by_id FK "Nullable -> ACCOUNTS_USER"
        timestamptz reviewed_at
        text review_comment
        timestamptz created_at
        timestamptz updated_at
    }

    PAYROLL_SALARYSTRUCTURE {
        bigint id PK
        bigint employee_id FK,UK "OneToOne -> EMPLOYEES_EMPLOYEE"
        decimal basic_salary
        decimal hra
        decimal allowances
        decimal tax_deduction
        decimal pf_deduction
        decimal other_deductions
        varchar currency
        date effective_from
        boolean is_active
        timestamptz created_at
        timestamptz updated_at
    }

    PAYROLL_PAYROLLRECORD {
        bigint id PK
        bigint employee_id FK
        bigint salary_structure_id FK
        int pay_period_month
        int pay_period_year
        int working_days
        decimal payable_days
        decimal gross_salary
        decimal total_deductions
        decimal net_salary
        varchar payment_status "DRAFT | PROCESSED | PAID"
        timestamptz paid_at
        bigint generated_by_id FK
        timestamptz created_at
        timestamptz updated_at
    }

    NOTIFICATIONS_NOTIFICATION {
        bigint id PK
        bigint recipient_id FK
        varchar title
        text message
        varchar notification_type "LEAVE | PAYROLL | ATTENDANCE | SYSTEM"
        boolean is_read
        timestamptz read_at
        varchar reference_type
        bigint reference_id
        timestamptz created_at
        timestamptz updated_at
    }

    AUDIT_LOGS_AUDITLOG {
        bigint id PK
        bigint actor_id FK "Nullable -> ACCOUNTS_USER"
        varchar action
        varchar entity_type
        varchar entity_id
        jsonb changes
        inet ip_address
        text user_agent
        timestamptz created_at
        timestamptz updated_at
    }
```
