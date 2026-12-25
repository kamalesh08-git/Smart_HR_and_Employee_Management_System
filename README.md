# Smart HR and Employee Management System

A secure, modular, and scalable Human Resources & Employee Management platform built with **Django**, **Django REST Framework**, and **PostgreSQL (Supabase)**, designed for collaborative full-stack development.

## Project Team

- **Team Lead / Backend & Architecture:** Kamalesh S
- **Frontend & UI/UX:** Srilatha (Frontend developed independently inside `frontend/` on `feature/frontend`)

## Repository Structure

```text
Smart_HR_and_Employee_Management_System/
├── backend/       # Django REST Framework backend & Supabase PostgreSQL configuration
├── frontend/      # Reserved for frontend React + Vite application
├── docs/          # Architecture, database schema, ER diagrams, API contract, integration guide & reports
├── .gitignore
└── README.md
```

## Git Branching Strategy

- `main`: Stable production-ready releases
- `develop`: Integration branch
- `feature/backend`: Backend development branch
- `feature/frontend`: Frontend development branch

## Core Technology Stack (Backend)

- Python 3.13.7 (3.11+ required)
- Django 5.2.20 & Django REST Framework 3.18.3
- PostgreSQL on Supabase (`psycopg` 3.3.10, `sslmode=require`)
- Simple JWT (`djangorestframework-simplejwt` 5.5.1 with refresh rotation & token blacklist)
- `django-cors-headers` 4.9.0
- `drf-spectacular` 0.30.0 (OpenAPI 3 / Swagger UI)
- `reportlab` 5.2.0 (PDF payslip generation)
- `python-dotenv` 1.2.4
- `pytest` 9.2.0 & `pytest-django` 4.14.0

## Quick Start (Backend)

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
# Copy .env.example to .env and configure your PostgreSQL/Supabase credentials
python manage.py migrate
python manage.py seed_dev_data --password "<dev-password>"
python manage.py runserver 127.0.0.1:8000
```

- **Health Check:** `GET http://127.0.0.1:8000/api/v1/health/`
- **Swagger UI:** `GET http://127.0.0.1:8000/api/docs/`
- **OpenAPI Schema:** `GET http://127.0.0.1:8000/api/schema/`

## Documentation

- [Project Overview](docs/PROJECT_OVERVIEW.md)
- [System Architecture](docs/SYSTEM_ARCHITECTURE.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [ER Diagram](docs/ER_DIAGRAM.md)
- [API Contract](docs/API_CONTRACT.md)
- [Frontend Integration Guide](docs/FRONTEND_INTEGRATION_GUIDE.md)
- [Backend Recovery Report](docs/BACKEND_RECOVERY_REPORT.md)
- [Team Responsibilities](docs/TEAM_RESPONSIBILITIES.md)
- [Development Roadmap](docs/DEVELOPMENT_ROADMAP.md)
- [Project Context](docs/PROJECT_CONTEXT.md)
