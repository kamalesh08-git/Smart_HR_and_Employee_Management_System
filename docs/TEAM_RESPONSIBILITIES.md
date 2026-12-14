# Team Responsibilities

## Team Structure

- **Team Size:** 2 Members
- **Repository:** `https://github.com/kamalesh08-git/Smart_HR_and_Employee_Management_System.git`

## 1. Kamalesh S (Team Lead – Backend & Architecture)

- **Branch:** `feature/backend`
- **Workspace Folder:** `backend/` and shared `docs/`
- **Core Responsibilities:**
  - System architecture and modular Django application design
  - PostgreSQL database schema design, migrations, indexing, and integrity constraints
  - RESTful API development using Django REST Framework
  - Custom User model, JWT authentication, and Role-Based Access Control (RBAC)
  - Security hardening (environment-based secrets, CORS, input validation, audit logging)
  - OpenAPI / Swagger documentation (`drf-spectacular`) and frontend API contract maintenance
  - Backend unit and integration testing (`pytest` & `pytest-django`)
  - GitHub repository governance (`main`, `develop`, PR reviews, integration, and deployment)

## 2. Frontend Teammate (Frontend & UI/UX)

- **Branch:** `feature/frontend`
- **Workspace Folder:** `frontend/`
- **Core Responsibilities:**
  - UI/UX design and responsive component architecture
  - Role-specific dashboard interfaces (Administrator, HR Manager, Employee)
  - Frontend integration with backend REST APIs as documented in `docs/API_CONTRACT.md`
  - JWT token storage, refresh handling, and route guards
  - Frontend unit/component and end-to-end testing

## 3. Collaboration Rules

1. Backend and frontend teams work independently on `feature/backend` and `feature/frontend`.
2. Neither teammate edits the other's application folder without prior coordination.
3. All API changes are documented in `docs/API_CONTRACT.md` before or alongside implementation.
4. No unfinished work is merged directly into `develop` or `main`.
5. Secrets (`.env`, API keys, database passwords) are never committed to Git.
