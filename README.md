# FlowLeave — Employee Leave Management System

A full-stack web application for managing employee leave requests.  
Employees apply for leave; managers approve or reject requests in real time.

---

## Table of Contents

1. [How to Run](#how-to-run)
2. [Architecture](#architecture)
3. [Project Structure](#project-structure)
4. [Database Schema](#database-schema)
5. [API Reference](#api-reference)
6. [State Transition Model](#state-transition-model)
7. [Technical Decisions](#technical-decisions)
8. [Tradeoffs](#tradeoffs)
9. [Testing Strategy](#testing-strategy)
10. [AI Usage](#ai-usage)

---

## How to Run

### Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.10 + | Backend runtime |
| Node.js | 18 + | Frontend runtime |
| MySQL | 8.0 + | Production database |

---

### Step 1 — Clone & enter the project

```bash
cd flowleave
```

---

### Step 2 — Backend setup

```bash
cd backend
pip install -r requirements.txt
```

Edit `backend/.env` with your MySQL credentials:

```env
DB_ENGINE=mysql
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password_here
DB_NAME=flowleave
JWT_SECRET=jwt-secret-change-in-production
SECRET_KEY=dev-secret-key-change-in-production
```

Create the MySQL database (run once):

```bash
python -c "
import mysql.connector
conn = mysql.connector.connect(host='localhost', user='root', password='YOUR_PASSWORD')
conn.cursor().execute('CREATE DATABASE IF NOT EXISTS flowleave CHARACTER SET utf8mb4')
print('Database ready')
conn.close()
"
```

Start the backend:

```bash
python app.py
# API runs on http://localhost:5000
```

> **No MySQL?** Set `DB_ENGINE=sqlite` in `.env` to use the built-in SQLite fallback with zero extra setup.

---

### Step 3 — Frontend setup

```bash
cd frontend
npm install
npm start
# Opens http://localhost:3000
```

---

### Step 4 — Run tests

```bash
cd backend
pytest tests/ -v
# Expected output: 12 passed
```

> Tests always use SQLite `:memory:` — no MySQL required.

---

### Step 5 — Try it out

1. Open **http://localhost:3000**  
2. Register an **Employee** account → apply for leave  
3. Register a **Manager** account → approve or reject requests  
4. Observe leave balance decreasing automatically on approval

---

## Architecture

```
┌──────────────────────────────────────────────────────────┐
│                    Browser (port 3000)                    │
│                                                           │
│   React SPA  ─── axios (JWT header) ──►  Flask API        │
│  ┌──────────┐   ┌───────────┐   ┌──────────────────────┐ │
│  │LoginPage │   │ Employee  │   │  Manager             │ │
│  │          │   │ Dashboard │   │  Dashboard           │ │
│  └──────────┘   └───────────┘   └──────────────────────┘ │
│                        │                                  │
│                  port 5000 (Flask)                        │
│                        │                                  │
│            ┌───────────┴────────────┐                     │
│            │   MySQL 8.0 (flowleave)│                     │
│            │   tables: users, leaves│                     │
│            └────────────────────────┘                     │
└──────────────────────────────────────────────────────────┘
```

### Request lifecycle

```
HTTP Request
    │
    ▼
Route  (routes/auth.py  |  routes/leave.py)
    │  • Parse JSON body
    │  • Verify JWT via @jwt_required
    │  • Call schema validator
    │
    ▼
Schema  (schemas/__init__.py)
    │  • Validate types, required fields, date format
    │  • Raise ValidationError → HTTP 400
    │
    ▼
Service  (services/auth_service.py  |  services/leave_service.py)
    │  • Enforce all business rules
    │  • Raise ValueError  → HTTP 400
    │  • Raise PermissionError → HTTP 403
    │
    ▼
DB Layer  (models/__init__.py)
    │  • get_conn() returns _Connection wrapper
    │  • MySQL in production, SQLite in tests
    │  • Same .execute() / .commit() interface for both
    │
    ▼
MySQL (production)  /  SQLite :memory: (tests)
```

---

## Project Structure

```
flowleave/
│
├── README.md
│
├── backend/
│   ├── app.py                  # Flask app factory
│   │                           # Registers blueprints, CORS, global error handlers
│   │                           # Calls init_db(app.config) and create_tables()
│   │
│   ├── config.py               # Config and TestingConfig classes
│   │                           # Reads all DB_* and JWT_* values from .env via dotenv
│   │
│   ├── .env                    # ← fill in MySQL password here (not committed to git)
│   ├── requirements.txt        # Flask, PyJWT, Flask-Cors, mysql-connector-python, pytest
│   │
│   ├── models/
│   │   └── __init__.py         # DB abstraction layer
│   │                           # _Connection wraps MySQL/SQLite with unified API
│   │                           # get_conn()      – lazy per-thread connection
│   │                           # create_tables() – idempotent DDL for both engines
│   │                           # reset_conn()    – used by test fixtures
│   │
│   ├── routes/
│   │   ├── auth.py             # POST /register
│   │   │                       # POST /login
│   │   └── leave.py            # GET  /leave/balance
│   │                           # POST /leave/apply
│   │                           # GET  /leave/my
│   │                           # GET  /leave/pending   (manager only)
│   │                           # POST /leave/<id>/approve
│   │                           # POST /leave/<id>/reject
│   │
│   ├── schemas/
│   │   └── __init__.py         # validate_register()    – name, email, password, role
│   │                           # validate_login()       – email, password
│   │                           # validate_apply_leave() – start_date, end_date, reason
│   │                           # All raise ValidationError with field-level messages
│   │
│   ├── services/
│   │   ├── auth_service.py     # register() – hash password (sha256+salt), INSERT user
│   │   │                       # login()    – verify hash, return user dict
│   │   └── leave_service.py    # apply_leave()        – enforces all date/balance rules
│   │                           # approve_leave()      – manager-only, deducts balance
│   │                           # reject_leave()       – manager-only, no balance change
│   │                           # get_balance()        – SELECT leave_balance
│   │                           # get_my_leaves()      – all leaves for current user
│   │                           # get_pending_leaves() – all PENDING (manager-only)
│   │
│   ├── utils/
│   │   ├── auth.py             # create_token(user_id, role) – signs HS256 JWT
│   │   │                       # decode_token(token)         – verifies and parses
│   │   │                       # @jwt_required               – decorator, sets
│   │   │                       #   request.current_user_id and request.current_user_role
│   │   └── logger.py           # StructuredLogger – emits JSON lines to stdout
│   │                           # get_logger(name) – factory for per-module loggers
│   │
│   └── tests/
│       ├── conftest.py         # app fixture  – TestingConfig (SQLite :memory:)
│       │                       # client       – Flask test client
│       │                       # employee_token / manager_token – pre-registered JWTs
│       └── test_leave.py       # 12 integration tests (see Testing Strategy)
│
└── frontend/
    ├── package.json            # React 18, axios, react-scripts
    │
    └── src/
        ├── index.js            # ReactDOM.createRoot mount
        ├── App.jsx             # Reads user from localStorage
        │                       # Routes: LoginPage / EmployeeDashboard / ManagerDashboard
        │
        ├── api/
        │   ├── client.js       # Axios instance
        │   │                   # baseURL = http://localhost:5000
        │   │                   # Request interceptor – attaches Bearer token
        │   │                   # Response interceptor – clears storage on 401
        │   ├── auth.js         # login(data), register(data)
        │   └── leave.js        # getBalance(), applyLeave(), getMyLeaves(),
        │                       # getPendingLeaves(), approveLeave(id), rejectLeave(id)
        │
        ├── pages/
        │   ├── LoginPage.jsx         # mode="login" | "register" toggle
        │   │                         # Stores token+user in localStorage on success
        │   ├── EmployeeDashboard.jsx # Shows balance, apply form, leave history table
        │   └── ManagerDashboard.jsx  # Shows pending leaves with approve/reject buttons
        │
        └── components/
            ├── LeaveTable.jsx        # Generic table; showActions and showEmployee props
            ├── StatusBadge.jsx       # Colour-coded PENDING / APPROVED / REJECTED pill
            └── ErrorMessage.jsx      # Red error banner
```

---

## Database Schema

```sql
-- Holds all registered users (employees and managers)
CREATE TABLE users (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    name           VARCHAR(120)  NOT NULL,
    email          VARCHAR(254)  NOT NULL UNIQUE,
    password_hash  VARCHAR(255)  NOT NULL,          -- stored as "salt:sha256hash"
    role           ENUM('EMPLOYEE','MANAGER') NOT NULL DEFAULT 'EMPLOYEE',
    leave_balance  INT           NOT NULL DEFAULT 20,
    CHECK (leave_balance >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Holds every leave request submitted
CREATE TABLE leaves (
    id          INT  AUTO_INCREMENT PRIMARY KEY,
    user_id     INT  NOT NULL,
    start_date  DATE NOT NULL,
    end_date    DATE NOT NULL,
    reason      TEXT NOT NULL,
    status      ENUM('PENDING','APPROVED','REJECTED') NOT NULL DEFAULT 'PENDING',
    created_at  DATETIME NOT NULL,
    CHECK (end_date >= start_date),
    FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Indexes for fast queries
CREATE INDEX idx_users_email    ON users(email);
CREATE INDEX idx_leaves_user_id ON leaves(user_id);
CREATE INDEX idx_leaves_status  ON leaves(status);
```

**Relationship:** One user → many leave requests (1 : N).

---

## API Reference

All `/leave/*` endpoints require: `Authorization: Bearer <token>`

### Auth endpoints

| Method | Path | Request body | Success |
|--------|------|-------------|---------|
| `POST` | `/register` | `{name, email, password, role}` | `201 {user}` |
| `POST` | `/login` | `{email, password}` | `200 {token, user}` |

### Leave endpoints

| Method | Path | Role required | Success |
|--------|------|--------------|---------|
| `GET`  | `/leave/balance` | Any | `200 {leave_balance}` |
| `POST` | `/leave/apply` | Any | `201 {leave}` |
| `GET`  | `/leave/my` | Any | `200 {leaves:[...]}` |
| `GET`  | `/leave/pending` | MANAGER | `200 {leaves:[...]}` |
| `POST` | `/leave/<id>/approve` | MANAGER | `200 {leave}` |
| `POST` | `/leave/<id>/reject` | MANAGER | `200 {leave}` |

### Error envelope

```json
{ "error": "Human readable message" }
{ "error": "Validation failed", "details": { "field": "reason" } }
```

---

## State Transition Model

Every leave request is a finite state machine with three states and strict one-way transitions.

```
                  Employee calls POST /leave/apply
                              │
                              ▼
              ┌───────────────────────────────┐
              │           PENDING             │
              │  (initial state on creation)  │
              └───────────────────────────────┘
                      │               │
        Manager calls │               │ Manager calls
     /approve         │               │ /reject
                      ▼               ▼
                  APPROVED         REJECTED
              (terminal state)  (terminal state)
```

**Transition rules enforced in `leave_service.py`:**

| Transition | Allowed? | Rule |
|-----------|---------|------|
| `PENDING → APPROVED` | ✅ MANAGER only | Deducts duration from `leave_balance` |
| `PENDING → REJECTED` | ✅ MANAGER only | No balance change |
| `APPROVED → anything` | ❌ | Raises `ValueError` — "Only PENDING leaves can be approved" |
| `REJECTED → anything` | ❌ | Raises `ValueError` — "Only PENDING leaves can be rejected" |
| Any transition by EMPLOYEE | ❌ | Raises `PermissionError` → HTTP 403 |

**Business rules enforced on `apply_leave()`:**

```
1. start_date >= today          (cannot book leave in the past)
2. end_date > start_date        (at least 1 day)
3. duration <= leave_balance    (cannot overdraw balance)
```

---

## Technical Decisions

### 1. Raw SQL over ORM

SQLAlchemy was deliberately avoided. Raw `sqlite3` / `mysql.connector` with a thin `_Connection` wrapper keeps every query visible and explicit — no hidden N+1 queries, no migration files, no magic. The `?` → `%s` placeholder normalisation in `_Connection.execute()` is the only abstraction needed.

### 2. Dual-engine DB layer (MySQL in production, SQLite in tests)

A `DB_ENGINE` config switch lets the same application code run against MySQL (production) and SQLite `:memory:` (tests) without any code changes. The `_Connection` wrapper handles the only dialect difference: placeholder syntax. This means tests never need a running MySQL server — CI/CD works anywhere.

### 3. Stateless JWT authentication

JWT tokens are issued at login and verified on every protected request by the `@jwt_required` decorator. No server-side sessions — the backend can scale horizontally without shared session storage.

### 4. `hashlib` password hashing (sha256 + random salt)

`bcrypt` is the production standard but requires a compiled C extension that fails on some Python 3.14 builds. The replacement stores `salt:sha256(salt+password)` with a 16-byte random salt per user. Functionally secure for a coursework environment; a production system would use `bcrypt` or `argon2-cffi`.

### 5. `dotenv` for configuration

All sensitive values (DB credentials, JWT secret) are read from a `.env` file via `python-dotenv`. The `.env` file is listed in `.gitignore` — secrets never enter version control. `TestingConfig` overrides these values in-code for test isolation.

### 6. Input validation in a dedicated `schemas/` layer

Validation is separated from both routes and services so responsibilities are clear:
- **Schema** → *Is the payload well-formed?* (types, required fields, date format)
- **Service** → *Do the domain rules permit this action?* (balance, dates, role)

This prevents domain logic from being polluted with HTTP concerns and makes each layer independently testable.

---

## Tradeoffs

| Decision | Benefit | Cost / Limitation |
|----------|---------|-------------------|
| Raw SQL instead of ORM | Full query visibility; zero migration tooling | Schema changes require manual DDL; no query builder |
| SQLite for tests | Zero-dependency CI; fast test runs | Slight SQL dialect differences (handled by `_Connection` wrapper) |
| `hashlib` password hashing | No native C compilation needed | Weaker than `bcrypt`/`argon2` for production |
| Stateless JWT, no refresh token | Simple, scalable | Token cannot be revoked before 24h expiry |
| `DB_ENGINE` env switch | Easy dev/prod toggle | Developer must remember to set the `.env` |
| Inline styles in React | No CSS toolchain dependency | Harder to theme; no responsive breakpoints |
| Integration tests only | High confidence end-to-end; catches wiring bugs | Slower than unit tests; cannot isolate a single layer |
| Manager table shows `user_id` not name | Simpler query; no JOIN needed | Less readable for real users |
| No pagination | Simpler code | Will slow down with large datasets |

---

## Testing Strategy

All tests are in `backend/tests/test_leave.py` and run as **integration tests** — they exercise the full stack from HTTP request through to the database, using the Flask test client.

### Test matrix

| Test | Scenario | Expected |
|------|---------|---------|
| `test_apply_leave_success` | Valid future leave | `201`, `status=PENDING` |
| `test_cannot_apply_leave_in_past` | `start_date` < today | `400`, error contains "past" |
| `test_end_date_must_be_after_start_date` | `end_date <= start_date` | `400` |
| `test_cannot_exceed_leave_balance` | 30-day leave, 20-day balance | `400`, error contains "balance" |
| `test_only_manager_can_approve` | Employee calls `/approve` | `403` |
| `test_manager_can_approve` | Manager calls `/approve` | `200`, `status=APPROVED` |
| `test_balance_decreases_on_approval` | Approve a 3-day leave | `balance = initial - 3` |
| `test_cannot_approve_already_approved` | Approve twice | `400` |
| `test_cannot_reject_already_rejected` | Reject twice | `400` |
| `test_unauthorized_access_blocked` | No token on `/balance` | `401` |
| `test_invalid_state_transition` | Approve then reject | `400` |
| `test_leave_starts_as_pending` | Any new leave | `status=PENDING` |

### Test isolation

Every test function receives a **fresh SQLite `:memory:` database** via the `app` fixture in `conftest.py`. Tables are re-created and `reset_conn()` is called after each test — no shared state between tests.

### Why integration tests over unit tests

Business rules span multiple layers (route → schema → service → DB). Mocking each layer in isolation would require extensive setup and would not catch wiring bugs. Integration tests exercise all layers together with minimal code.

### Running tests

```bash
cd backend
pytest tests/ -v
# 12 passed — no MySQL required
```

---

## AI Usage

GitHub Copilot (Claude Sonnet) was used throughout this project as a development assistant. All generated code was reviewed and verified against the test suite before being accepted.

| Area | What AI contributed |
|------|-------------------|
| **Diagnosing import errors** | Found that `schemas/__init__.py` was empty and services referenced SQLAlchemy which was never installed — rewrote both layers from scratch |
| **MySQL integration** | Designed the `_Connection` wrapper, MySQL DDL, and the `try/except` workaround for MySQL's lack of `CREATE INDEX IF NOT EXISTS` |
| **CORS fix** | Diagnosed `Access-Control-Allow-Origin` error, added `Flask-CORS` with correct `origins` config |
| **Test conftest rewrite** | Original `conftest.py` imported a non-existent `extensions` module — rewrote it to use `TestingConfig` and `reset_conn()` |
| **Status code consistency** | Identified that `ValueError` in services was mapped to `422` in routes but tests expected `400` — fixed all handlers |
| **Deprecation fixes** | Replaced `datetime.utcnow()` → `datetime.now(timezone.utc)` across logger, auth utilities, and leave service |
| **Architecture & README** | Generated this README including architecture diagrams, state machine, tradeoff tables, and API reference |

