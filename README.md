# IoT Data Ingestion & Streaming Service

FastAPI-based backend for authenticated user management, IoT data ingestion, historical retrieval, and real-time updates over WebSockets.

## Tech Stack

- Python 3.10+ (tested with 3.11)
- FastAPI (async)
- MongoDB (Motor async driver)
- Redis pub/sub (for WS broadcast scaling)
- JWT authentication
- Docker + docker-compose
- Pytest

## Features

- Auth
  - `POST /api/v1/auth/signup`
  - `POST /api/v1/auth/login`
- User management
  - `POST /api/v1/users`
  - `PUT /api/v1/users/{user_id}`
  - `GET /api/v1/users/{user_id}`
- IoT ingestion
  - REST: `POST /api/v1/iot/data`
  - WS: `WS /api/v1/ws/ingest`
- Data retrieval
  - Latest: `GET /api/v1/users/{user_id}/iot/latest`
  - History: `GET /api/v1/users/{user_id}/iot/history?limit=50`
- Real-time subscription
  - `WS /api/v1/ws/subscribe?user_id=U1001`
- Mandatory auth for all REST and WS APIs except signup/login.

## Data Validation Rules

- `metric_1`: `0..100`
- `metric_2`: `0..200`
- `timestamp`: cannot be in the future
- user must exist and be `active` before ingestion

## Design Decisions

- Single `users` collection stores both auth users and managed IoT users using `is_auth_user` discriminator.
- `iot_data` is append-only time-series style with index on `(user_id, timestamp desc)`.
- WebSocket broadcast uses in-process fan-out plus Redis pub/sub to support horizontal scaling.
- JWT validated at WS connect, and token expiry force-disconnects the socket.

## Local Setup (Without Docker)

1. Create and activate virtual environment
   - `python -m venv .venv`
   - `source .venv/bin/activate`
2. Install dependencies
   - `pip install -r requirements.txt`
3. Start MongoDB and Redis locally.
4. Create `.env` from `.env.example`
   - `cp .env.example .env`
   - If local DB is outside docker, set:
     - `MONGO_URI=mongodb://localhost:27017`
     - `REDIS_URL=redis://localhost:6379/0`
5. Run app
   - `uvicorn app.main:app --reload`

OpenAPI docs: `http://localhost:8000/docs`

## Docker Setup

1. Copy env file:
   - `cp .env.example .env`
2. Start stack:
   - `docker compose up --build`
3. App is available at:
   - `http://localhost:8000`

## Auth Flow

- On startup, default admin auth user is auto-seeded:
  - username: `admin`
  - password: `password`
- Login:

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"password"}'
```

- Use returned JWT:

```bash
TOKEN="<JWT_TOKEN>"
curl http://localhost:8000/api/v1/users/U1001 \
  -H "Authorization: Bearer $TOKEN"
```

## REST API Examples

Create IoT user:

```bash
curl -X POST http://localhost:8000/api/v1/users \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"U1001","name":"Test User","status":"active"}'
```

Ingest IoT data:

```bash
curl -X POST http://localhost:8000/api/v1/iot/data \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"U1001","metric_1":34.5,"metric_2":78,"metric_3":1,"timestamp":1710000000}'
```

Latest:

```bash
curl http://localhost:8000/api/v1/users/U1001/iot/latest \
  -H "Authorization: Bearer $TOKEN"
```

History:

```bash
curl "http://localhost:8000/api/v1/users/U1001/iot/history?limit=50" \
  -H "Authorization: Bearer $TOKEN"
```

## WebSocket Examples

### Ingest

`ws://localhost:8000/api/v1/ws/ingest?token=<JWT_TOKEN>`

Send:

```json
{
  "user_id": "U1001",
  "metric_1": 45.2,
  "metric_2": 88,
  "metric_3": 0,
  "timestamp": 1710000100
}
```

### Subscribe

`ws://localhost:8000/api/v1/ws/subscribe?user_id=U1001&token=<JWT_TOKEN>`

Receive:

```json
{
  "event": "NEW_DATA",
  "data": {
    "user_id": "U1001",
    "metric_1": 45.2,
    "metric_2": 88,
    "metric_3": 0,
    "timestamp": 1710000100
  }
}
```

## Testing

Run:

```bash
pytest -q
```
