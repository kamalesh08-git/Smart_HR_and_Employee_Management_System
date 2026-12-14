# Project Overview – Smart HR and Employee Management System

## 1. Summary

The **Smart HR and Employee Management System** is an internship project designed to provide organizations with a centralized, secure, and scalable platform for managing core Human Resources operations, employee records, attendance, leave workflows, payroll processing, notifications, workforce analytics, and audit trails.

## 2. Project Metadata

- **Project Name:** Smart HR and Employee Management System
- **Project Type:** Internship Project 1
- **Team Size:** 2 Members
- **Team Lead / Backend Architect:** Kamalesh S
- **Frontend & UI/UX Lead:** Teammate (developed independently in `frontend/`)
- **Development Methodology:** Collaborative, modular, day-wise incremental delivery

## 3. Core User Roles

1. **Administrator (`ADMIN`):** Full system governance, role and user administration, system configuration, audit oversight, and cross-module access.
2. **HR Manager (`HR_MANAGER`):** Workforce management, department/designation configuration, leave approvals, attendance monitoring, payroll generation, and HR analytics.
3. **Employee (`EMPLOYEE`):** Self-service access to personal profile, attendance check-in/out and history, leave requests/balances, payslips, and notifications.

## 4. Planned System Modules

1. **Authentication and Role-Based Access Control (`accounts`):** Custom email-based user authentication, JWT token lifecycle, role-based permissions.
2. **Employee Management (`employees`):** Employee profiles, onboarding details, employment status, manager hierarchies, document references.
3. **Department Management (`departments`):** Organizational departments and job designations.
4. **Attendance Management (`attendance`):** Daily check-in/check-out records, work hours, status tracking (present, absent, half-day, late, on leave).
5. **Leave Management (`leaves`):** Configurable leave types, leave balances per employee/year, leave request submission and approval workflow.
6. **Payroll Management (`payroll`):** Salary structures (basic, allowances, deductions) and monthly payroll runs/payslip records.
7. **Notifications (`notifications`):** In-app notifications for leave decisions, payroll updates, and announcements (future SMTP/async support).
8. **Dashboard and Analytics (`analytics`):** Aggregated workforce metrics, attendance trends, leave utilization, and payroll summaries.
9. **Reports and Audit Logs (`audit_logs`):** Immutable audit trail of sensitive actions and exportable HR/compliance reports.
10. **Shared Core (`core`):** Reusable base models, standardized API responses, exception handlers, permission classes, and service health checks.
