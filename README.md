# URL Shortener API

FastAPI-based URL shortener with JWT authentication, PostgreSQL persistence, URL management, analytics, custom aliases, expiration support, and Redis-backed logout revocation.

## Features

- User registration, login, and logout with JWT access tokens backed by Redis revocation.
- Create short links with auto-generated or custom aliases.
- Redirect short URLs to the original destination.
- List, update, and delete a user's own links.
- View click count and last accessed time for each URL.
- URL expiration support.

## Tech Stack

- FastAPI
- SQLAlchemy + Alembic
- PostgreSQL
- Redis
- Docker + Docker Compose

## Run With Docker

```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000`.

## Database Schema

The relational schema uses three core tables:

- `users`: application users with unique email addresses and hashed passwords.
- `urls`: shortened links owned by a user, with `short_code`, `original_url`, `expires_at`, `click_count`, and `last_accessed_at`.
- `clicks`: click events linked to a short URL for analytics and audit history.

Relationships:

- `users.id -> urls.user_id`
- `urls.id -> clicks.url_id`

## API Overview

Auth endpoints:

- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/logout`

URL endpoints:

- `POST /api/urls`
- `GET /api/urls`
- `PATCH /api/urls/{short_code}`
- `DELETE /api/urls/{short_code}`
- `GET /api/urls/{short_code}/analytics`

Redirect endpoint:

- `GET /{short_code}`

## Curl Testing

Set the base URL first:

```bash
export BASE_URL=http://localhost:8000
```

### 1) Register

```bash
curl -s -X POST "$BASE_URL/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@example.com","password":"DemoPass123!"}'
```

### 2) Login

```bash
curl -s -X POST "$BASE_URL/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@example.com","password":"DemoPass123!"}'
```

### 3) Create a short URL

```bash
curl -s -X POST "$BASE_URL/api/urls" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"original_url":"https://example.com/very/long/path","expires_at":"2026-12-31T23:59:59Z"}'
```

### 4) Create a short URL with a custom alias

```bash
curl -s -X POST "$BASE_URL/api/urls" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"original_url":"https://www.python.org/","custom_alias":"python-home"}'
```

### 5) List your URLs

```bash
curl -s "$BASE_URL/api/urls" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

### 6) Update a URL alias

```bash
curl -s -X PATCH "$BASE_URL/api/urls/$SHORT_CODE" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"custom_alias":"new-alias"}'
```

### 7) Check analytics

```bash
curl -s "$BASE_URL/api/urls/$SHORT_CODE/analytics" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

### 8) Redirect through the short URL

```bash
curl -s -D - -o /dev/null "$BASE_URL/$SHORT_CODE"
```

### 9) Delete a URL

```bash
curl -i -X DELETE "$BASE_URL/api/urls/$SHORT_CODE" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

### 10) Logout

```bash
curl -s -X POST "$BASE_URL/api/auth/logout" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

### 11) Confirm the revoked token no longer works

```bash
curl -i "$BASE_URL/api/urls" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

## Test Script

Run the scripted flow:

```bash
bash scripts/test_api.sh
```

## Environment Variables

- `DATABASE_URL`
- `JWT_SECRET_KEY`
- `JWT_ISSUER`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `BASE_URL`
- `REDIS_URL`

## Notes

- `docker-compose up --build` runs the Alembic migration automatically before the API starts.
