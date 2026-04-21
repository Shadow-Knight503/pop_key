# Smart Storage Locker Management System

A high-performance Django REST backend for managing smart storage lockers. This system features role-based access control, distributed caching with Redis, and atomic transaction handling to ensure data integrity in high-concurrency environments.

## Features

- **Authentication:** Secure JWT-based login and registration.
- **Role-Based Access Control (RBAC):** - **Admin:** Full CRUD on lockers and oversight of all reservations.
  - **User:** View available lockers and manage personal reservations.
- **Locker Management:** Real-time tracking of locker statuses (`AVAILABLE`, `OCCUPIED`, `DEACTIVATED`).
- **Distributed Caching:** **Cache-Aside pattern** for locker availability queries using Redis (60s TTL).
- **Concurrency Protection:** Database-level row locking (`select_for_update`) to prevent double-booking of lockers.
- **Observability:** Structured JSON logging via `django-structlog`, pre-configured for Kibana integration.

## Tech Stack

- **Framework:** Django & Django REST Framework (DRF)
- **Database:** PostgreSQL (Recommended) or MySQL
- **Cache:** Redis
- **Auth:** SimpleJWT
- **Logging:** Structlog (JSON format for Kibana)

## API Endpoints

### Authentication
| Method | Endpoint | Description | Access |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register/` | Create a new user | Public |
| `POST` | `/api/auth/login/` | Obtain Access & Refresh JWT | Public |
| `POST` | `/api/auth/refresh/` | Refresh expired access token | Authenticated |

### Locker Management
| Method | Endpoint | Description | Access |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/lockers/` | Create a new locker | Admin |
| `GET` | `/api/lockers/` | List all lockers | Authenticated |
| `GET` | `/api/lockers/available/` | List available lockers (Redis Cached) | Authenticated |
| `DELETE` | `/api/lockers/<id>/` | Deactivate/Delete locker | Admin |

### Reservation Management
| Method | Endpoint | Description | Access |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/reservations/` | Reserve a specific locker | Authenticated |
| `GET` | `/api/reservations/` | List reservations (Own/All) | User/Admin |
| `PUT` | `/api/reservations/<id>/release/` | Release a locker | Owner |

## Setup & Installation

### 1. Prerequisites
- Python 3.10+
- Docker (for Redis)

### 2. Environment Setup
```bash
# Clone the repository
git clone <your-repo-url>
cd smart-locker-system

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Infrastructure
Start the Redis container:
```bash
docker run -p 6379:6379 -d redis
```

### 4. Database & Admin
```bash
python manage.py makemigrations
python manage.py migrate

# Create an Admin user to manage lockers
python manage.py createsuperuser
```

## Design Decisions

### Concurrency Handling
To prevent race conditions where two users might book the same locker at the exact same millisecond, the system utilizes `transaction.atomic()` combined with `select_for_update()`. This ensures the locker record is locked at the database level until the reservation is confirmed.

### Caching Strategy
The `/api/lockers/available/` endpoint follows the **Cache-Aside** logic:
1. Hit Redis for the `available_lockers` key.
2. If absent (Cache Miss), query the database and populate Redis with a 60-second TTL.
3. If present (Cache Hit), return immediately.

### Logging for Kibana
Application logs are output in structured JSON format. This allows Logstash or Filebeat to ship logs to Elasticsearch without complex parsing, enabling immediate visualization of reservation trends and system errors in Kibana.