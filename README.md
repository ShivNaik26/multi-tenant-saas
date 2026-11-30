# Multi-Tenant SaaS API

A locally developed Multi-Tenant SaaS backend built using **Python, FastAPI, PostgreSQL, Docker, and AWS Cognito**.

The project demonstrates user authentication, tenant-based data isolation, and secure task management through REST APIs.

## Project Overview

This project implements a multi-tenant backend where multiple companies can use the same application while accessing only their own data.

Each authenticated user is mapped to a tenant using their AWS Cognito user identity (`sub`).

The backend retrieves the tenant ID from PostgreSQL and uses it to restrict database queries.

## Architecture

```text
                 Client / Browser
                        |
                        v
                 AWS Cognito
                 Authentication
                        |
                        v
                 FastAPI Backend
                        |
                 JWT Verification
                        |
                        v
               Cognito User Mapping
                        |
                        v
                   PostgreSQL
                        |
              +---------+---------+
              |                   |
           Company A           Company B
           Tenant A            Tenant B
              |                   |
          Own Tasks            Own Tasks
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| PostgreSQL | Relational database |
| Docker | Local database environment |
| AWS Cognito | User authentication |
| SQLAlchemy | Database connectivity |
| PyJWT | JWT verification |
| Pytest | Automated testing |
| Git & GitHub | Version control |

## Key Features

- AWS Cognito authentication.
- JWT-based identity verification.
- Automatic user-to-tenant mapping.
- Multi-tenant data isolation.
- Task creation, retrieval, updating, and deletion.
- PostgreSQL database integration.
- REST API documentation using Swagger UI.
- Automated API and tenant-isolation tests.

## Database Structure

### Tenants

Stores company or tenant information.

- `id`
- `name`
- `created_at`

### Users

Stores user information and tenant mapping.

- `id`
- `tenant_id`
- `email`
- `cognito_sub`
- `created_at`

### Tasks

Stores tenant-specific task information.

- `id`
- `tenant_id`
- `title`
- `description`
- `status`
- `created_at`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Database health check |
| GET | `/login` | Start Cognito login |
| GET | `/callback` | Cognito authentication callback |
| GET | `/auth/status` | Check authentication status |
| POST | `/tasks` | Create a task |
| GET | `/tasks` | Retrieve tenant tasks |
| PUT | `/tasks/{task_id}` | Update a task |
| DELETE | `/tasks/{task_id}` | Delete a task |

Swagger documentation:

`http://127.0.0.1:8000/docs`

## Multi-Tenant Isolation Testing

Two separate company accounts were used for manual testing.

| Test | Result |
|---|---|
| Company A retrieves its own tasks | Passed |
| Company B retrieves its own tasks | Passed |
| Company B attempts to update Company A's task | HTTP 404 |
| Company A attempts to update Company B's task | HTTP 404 |
| Original task records remain unchanged | Verified |

These tests demonstrate tenant-scoped task access for the tested API operations.

## Automated Testing

The project includes automated tests using **Pytest and FastAPI TestClient**.

Run all tests:

```powershell
python -m pytest -v --timeout=10
```

### Test Coverage

| Test File | Test Cases | Purpose |
|---|---:|---|
| `test_auth.py` | 2 | Authentication and invalid token handling |
| `test_health.py` | 2 | Root and health endpoints |
| `test_tasks.py` | 6 | Task CRUD and cross-tenant restrictions |
| `test_tenant_isolation.py` | 2 | Tenant mapping and unmapped user handling |
| **Total** | **12** | |

### Latest Test Results

```text
12 passed, 0 failed
```

The automated tests use mocked database sessions and token verification where applicable. They verify application logic and expected API responses without modifying real database records.

They do not replace integration testing against live Cognito and PostgreSQL services.

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/ShivNaik26/multi-tenant-saas.git
cd multi-tenant-saas
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

For application dependencies:

```powershell
pip install -r backend/requirements.txt
```

For development and testing dependencies:

```powershell
pip install -r requirements-dev.txt
```

### 4. Start PostgreSQL using Docker

The local development database uses PostgreSQL 16.

Configure a PostgreSQL container with:

- Database: `saas_db`
- Username: `saas_admin`
- Port: `5432`

### 5. Configure environment variables

Create `backend/.env` locally.

Configure the following variables using your own credentials and values:

```env
DATABASE_URL=your_postgresql_connection_string

COGNITO_REGION=your_aws_region
COGNITO_USER_POOL_ID=your_user_pool_id
COGNITO_CLIENT_ID=your_app_client_id
COGNITO_DOMAIN=your_cognito_domain

APP_SECRET_KEY=your_private_random_key
```

Never commit `.env` or authentication secrets to GitHub.

Configure the Cognito callback URL as:

```text
http://127.0.0.1:8000/callback
```

### 6. Start FastAPI

From the project root:

```powershell
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

### 7. Access the application

Health check:

`http://127.0.0.1:8000/health`

Swagger UI:

`http://127.0.0.1:8000/docs`

## Project Structure

```text
multi-tenant-saas/
│
├── backend/
│   ├── auth.py
│   ├── main.py
│   └── requirements.txt
│
├── database/
├── Docs/
├── infrastructure/
│
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_health.py
│   ├── test_tasks.py
│   └── test_tenant_isolation.py
│
├── requirements-dev.txt
├── .gitignore
└── README.md
```

## Current Project Status

- Local FastAPI backend implemented.
- PostgreSQL database running through Docker.
- AWS Cognito authentication tested.
- Tenant mapping implemented using Cognito user identity.
- Task CRUD operations tested.
- Cross-tenant update and delete restrictions tested.
- 12 automated tests passing.
- Source code and documentation uploaded to GitHub.

**Deployment status:** This is currently a locally tested implementation. Deployment to AWS Lambda, API Gateway, and RDS has not been completed.

## Future Improvements

- AWS Lambda integration.
- Amazon API Gateway integration.
- Amazon RDS deployment.
- Production-grade session management.
- HTTPS and CSRF protection.
- CI/CD pipeline.
- Production deployment and monitoring.

## Author

**Shivaprasad Naik**

GitHub: https://github.com/ShivNaik26

Project Repository: https://github.com/ShivNaik26/multi-tenant-saas
