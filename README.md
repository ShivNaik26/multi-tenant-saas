# Multi-Tenant SaaS API

A locally developed multi-tenant SaaS backend built using **Python, FastAPI, PostgreSQL, Docker, and AWS Cognito**.

The project demonstrates authentication, tenant-based data isolation, and secure task management through REST APIs.

## 1. Project Overview

This project implements a multi-tenant backend where multiple companies use the same application while accessing only their own data.

Each authenticated user is mapped to a tenant using their AWS Cognito identity (`sub`). The backend retrieves the tenant ID from PostgreSQL and applies tenant-scoped database queries.

## 2. Architecture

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
       v
 JWT Verification
       |
       v
 Cognito User Mapping
       |
       v
 PostgreSQL
       |
   +---+---+
   |       |
Tenant A  Tenant B
   |       |
Own Tasks Own Tasks
```

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| PostgreSQL | Relational database |
| Docker | Local database environment |
| AWS Cognito | User authentication |
| SQLAlchemy | Database connectivity |
| PyJWT | JWT verification |
| Mangum | FastAPI Lambda adapter |
| Pytest | Automated testing |
| GitHub Actions | CI workflow |
| Git & GitHub | Version control |

## 4. Key Features

- AWS Cognito authentication.
- JWT signature and claims verification.
- User-to-tenant mapping.
- Tenant-scoped task access.
- Task creation, retrieval, updating, and deletion.
- PostgreSQL database integration.
- Swagger API documentation.
- Automated API and tenant-isolation tests.
- GitHub Actions workflow for automated testing.
- Mangum Lambda handler prepared for deployment packaging.

## 5. Database Structure

### Tenants
- `id`
- `name`
- `created_at`

### Users
- `id`
- `tenant_id`
- `email`
- `cognito_sub`
- `created_at`

### Tasks
- `id`
- `tenant_id`
- `title`
- `description`
- `status`
- `created_at`

## 6. API Endpoints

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

Swagger documentation: `http://127.0.0.1:8000/docs`

## 7. Multi-Tenant Isolation Testing

Two separate company accounts were used for manual testing.

| Test | Result |
|---|---|
| Company A retrieves its own tasks | Passed |
| Company B retrieves its own tasks | Passed |
| Company B attempts to update Company A's task | HTTP 404 |
| Company A attempts to update Company B's task | HTTP 404 |
| Original task records remain unchanged | Verified |

These results demonstrate tenant-scoped access for the tested operations.

## 8. Automated Testing

The project uses Pytest and FastAPI TestClient.

Run the tests:

```powershell
python -m pytest -v --timeout=10
```

### Test coverage

| Test file | Test cases | Purpose |
|---|---:|---|
| `test_auth.py` | 2 | Authentication and invalid token handling |
| `test_health.py` | 2 | Root and health endpoints |
| `test_tasks.py` | 6 | Task CRUD and cross-tenant restrictions |
| `test_tenant_isolation.py` | 2 | Tenant mapping and unmapped users |
| `test_lambda_handler.py` | 1 | Lambda handler response |
| **Total** | **13** | |

Previously recorded local test result:

```text
13 passed
```

The automated tests use mocked database sessions and token verification where applicable. They test application logic without modifying real database records. They do not replace integration testing against live services.

## 9. GitHub Actions CI

A GitHub Actions workflow is configured at:

```text
.github/workflows/ci.yml
```

It is configured to run on pushes and pull requests targeting `main`.

The workflow:
- Checks out the repository.
- Sets up Python 3.13.
- Installs development dependencies.
- Runs the Pytest suite.

**CI status:** Workflow configured. Latest successful GitHub Actions run still needs verification.

## 10. AWS Lambda Packaging

The project includes:

```text
backend/lambda_handler.py
```

The handler uses Mangum to adapt the FastAPI application for AWS Lambda.

A local deployment ZIP was prepared:

```text
lambda-deployment.zip
```

The generated package and ZIP are excluded from Git using `.gitignore`.

**Important:** The Lambda handler and deployment package were prepared locally. The application has not been deployed to AWS Lambda. API Gateway and RDS integration are also not completed.

## 11. Local Setup

### Clone the repository

```powershell
git clone https://github.com/ShivNaik26/multi-tenant-saas.git
cd multi-tenant-saas
```

### Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
pip install -r backend/requirements.txt
pip install -r requirements-dev.txt
```

### Start PostgreSQL

Use PostgreSQL 16 through Docker.

Local database configuration:

- Database: `saas_db`
- Username: `saas_admin`
- Port: `5432`

### Configure environment variables

Create `backend/.env` locally:

```env
DATABASE_URL=your_postgresql_connection_string
COGNITO_REGION=your_aws_region
COGNITO_USER_POOL_ID=your_user_pool_id
COGNITO_CLIENT_ID=your_app_client_id
COGNITO_DOMAIN=your_cognito_domain
APP_SECRET_KEY=your_private_random_key
```

Use your own values. Never commit `.env` or authentication secrets.

Configure the Cognito callback URL:

```text
http://127.0.0.1:8000/callback
```

### Start FastAPI

```powershell
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Access:

- API: `http://127.0.0.1:8000/`
- Health: `http://127.0.0.1:8000/health`
- Swagger: `http://127.0.0.1:8000/docs`

## 12. Project Structure

```text
multi-tenant-saas/
├── .github/
│   └── workflows/
│       └── ci.yml
├── backend/
│   ├── auth.py
│   ├── main.py
│   ├── lambda_handler.py
│   └── requirements.txt
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_health.py
│   ├── test_tasks.py
│   ├── test_tenant_isolation.py
│   └── test_lambda_handler.py
├── requirements-dev.txt
├── .gitignore
└── README.md
```

## 13. Current Project Status

- FastAPI backend implemented.
- Local PostgreSQL database configured through Docker.
- AWS Cognito authentication tested.
- User-to-tenant mapping implemented.
- Task CRUD operations tested.
- Cross-tenant access restrictions tested.
- Automated test suite implemented.
- Mangum Lambda handler prepared.
- Local Lambda deployment ZIP prepared.
- GitHub Actions CI workflow configured.
- Source code maintained in GitHub.

**Deployment status:** Local implementation and testing completed. AWS Lambda, API Gateway, and RDS deployment have not been completed.

## 14. Future Improvements

- Deploy the backend to AWS Lambda.
- Integrate Amazon API Gateway.
- Configure Amazon RDS.
- Add production-grade session management.
- Implement HTTPS and CSRF protection.
- Add production logging and monitoring.

## Author

**Shivaprasad Naik**

GitHub: https://github.com/ShivNaik26

Repository: https://github.com/ShivNaik26/multi-tenant-saas