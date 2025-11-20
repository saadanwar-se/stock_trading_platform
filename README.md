## Stock Trading Platform – Backend

Modern Django backend implementing the project requirements for a stock trading system. The codebase mirrors the layered layout (handlers → serializers → services → tables) from the provided context project to keep business logic isolated and testable.

### Features
- JWT-authenticated REST API (DRF + drf-spectacular for Swagger UI).
- PostgreSQL storage with custom user, balances, stocks, and trade order tables.
- Stock listings plus custom Redis-driven rate limiting middleware.
- Celery workers (with Flower) used to validate and execute trades asynchronously.
- Pagination, filtering, and caching for stock queries.
- pytest test-suite with Celery eager mode for deterministic coverage.
- Poetry, Docker Compose, Makefile, and pre-commit configuration (ruff, black, mypy).

### Project Structure
```
src/
  api/                  # API views grouped by version
  config/               # Django settings, URLs, ASGI/WSGI and Celery app
  core/                 # Shared responses, middleware, cache + rate limit utilities
  accounts/             # User + balance tables, handlers, serializers, services
  markets/              # Stock ingestion/listing domain logic
  trading/              # Trade order lifecycle, validation, portfolio adjustments
  worker/               # Celery task modules
tests/                  # pytest-based unit & integration tests
```

### Running Locally
```bash
cd stock_trading_platform
cp example.env .env  # adjust secrets as needed
poetry install
poetry run python src/manage.py migrate
poetry run python src/manage.py createsuperuser
poetry run python src/manage.py runserver 0.0.0.0:8000
```

### Docker Compose
```bash
docker compose up --build
```
**Services included:**
- `api` - Django API server (Gunicorn)
- `worker` - Celery worker for async task processing
- `beat` - Celery beat scheduler
- `flower` - Celery monitoring dashboard (http://localhost:5555)
- `redis` - Redis server for caching and Celery broker

**Note:** PostgreSQL is not included in docker-compose. You need to run PostgreSQL separately or add it to docker-compose.yml. Update `DATABASE_URL` in `example.env` to point to your PostgreSQL instance.

### Caching & Rate Limiting
- Custom middleware-enforced, Redis-backed rate limiting (default 60 requests/minute per user/IP) protects all `/api/` routes.
- Redis is used for Celery broker and result backend, as well as rate limiting.

### Testing & Quality

#### Running Tests

The project uses `pytest` with `pytest-django` for testing. Tests are located in the `tests/` directory.

**Prerequisites:**
- Ensure you have a test database configured (SQLite in-memory is used by default in test settings)
- Redis is not required for tests (uses in-memory cache)

**Basic Test Commands:**

```bash
# Run all tests
poetry run pytest

# Run tests with verbose output
poetry run pytest -v

# Run tests with coverage report
poetry run pytest --cov=src --cov-report=term-missing

# Run tests in parallel (faster)
poetry run pytest -n auto
```

**Test Structure:**
- `tests/conftest.py` - Shared fixtures (api_client, user, auth_client, stock)
- `tests/test_accounts_registration.py` - User registration tests
- `tests/test_markets_stock_filtering.py` - Stock listing and filtering tests
- `tests/test_trading_transactions.py` - Trade order submission and processing tests

**Test Configuration:**
- Test settings are in `src/config/settings/test.py`
- Uses SQLite in-memory database (no setup required)
- Celery tasks run synchronously (eager mode) for deterministic testing
- Redis cache is replaced with in-memory cache for tests

#### Code Quality

```bash
# Linting
poetry run ruff check src tests
poetry run mypy src

# Formatting
poetry run black src tests

# Or use Makefile
make lint
make format
```

### API Highlights
- `POST /api/v1/auth/register/` – create account with optional initial deposit.
- `POST /api/v1/auth/login/` & `/refresh/` – JWT authentication.
- `GET /api/v1/auth/me/` & `/balance/` – profile and account balance.
- `GET /api/v1/stocks/` & `POST /api/v1/stocks/ingest/` – stock ingestion/query with filtering.
- `POST /api/v1/trading/orders/submit/` – enqueue buy/sell order (Celery processed).
- `GET /api/v1/trading/orders/` – list user transactions.
- `GET /api/docs/` – interactive Swagger documentation.

### Environment Variables

**All Environment Variables:**
See `example.env` for a complete list. Key variables:
- `SECRET_KEY` - Django secret key (required)
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `DJANGO_DEBUG` - Debug mode (True/False)
- `RATE_LIMIT_REQUESTS` - Rate limit requests per window
- `RATE_LIMIT_WINDOW` - Rate limit window in seconds

### Notes
- Rate limiting defaults to 60 requests/minute per user/IP; adjust via `RATE_LIMIT_*` env vars.
- Celery tasks handle validation (balance & holdings), locking/unlocking funds, and portfolio updates.

