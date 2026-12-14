# Smart HR and Employee Management System

A secure, modular, and scalable Human Resources & Employee Management platform built with **Django**, **Django REST Framework**, and **PostgreSQL**, designed for collaborative full-stack development.

## Project Team

- **Team Lead / Backend & Architecture:** Kamalesh S
- **Frontend & UI/UX:** Teammate (Frontend developed independently inside `frontend/`)

## Repository Structure

```text
Smart_HR_and_Employee_Management_System/
├── backend/       # Django REST Framework backend & PostgreSQL configuration
├── frontend/      # Reserved for frontend application (React/Next/Vite etc.)
├── docs/          # Architecture, database schema, ER diagrams, API contract & daily reports
├── .gitignore
└── README.md
```

## Git Branching Strategy

- `main`: Stable production-ready releases
- `develop`: Integration branch
- `feature/backend`: Backend development branch
- `feature/frontend`: Frontend development branch

## Core Technology Stack (Backend)

- Python 3.11+ (verified on Python 3.13.7)
- Django & Django REST Framework
- PostgreSQL (via `psycopg`)
- Simple JWT (`djangorestframework-simplejwt`)
- `django-cors-headers`
- `drf-spectacular` (OpenAPI 3 / Swagger UI)
- `python-dotenv`
- `pytest` & `pytest-django`

## Documentation

- [Project Overview](docs/PROJECT_OVERVIEW.md)
- [System Architecture](docs/SYSTEM_ARCHITECTURE.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [ER Diagram](docs/ER_DIAGRAM.md)
- [API Contract (Frontend Collaboration)](docs/API_CONTRACT.md)
- [Team Responsibilities](docs/TEAM_RESPONSIBILITIES.md)
- [Development Roadmap](docs/DEVELOPMENT_ROADMAP.md)
- [Project Context](docs/PROJECT_CONTEXT.md)
