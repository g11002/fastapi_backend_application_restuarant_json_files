# Restaurant Food API - Launch Guide

> **Project Path** : `/media/jeevananil/datadrive/test-workspace/fastapi/test00`
> **Python**       : 3.10+
> **Framework**    : FastAPI 0.115.0
> **ASGI Server**  : Uvicorn 0.30.6
> **Date**         : 2026-03-06

---

## 1. Prerequisites

### 1.1 Verify Python Installation

```bash
python3 --version
```

### 1.2 Navigate to the Project

```bash
cd /media/jeevananil/datadrive/test-workspace/fastapi/test00
```

### 1.3 Install Dependencies (Globally - No venv)

```bash
pip install -r requirements.txt
```

This installs `fastapi`, `uvicorn`, and `pydantic` directly on your system Python. No virtual environment is needed.

> **Note:** If `pip` points to Python 2, use `pip3` instead.

---

## 2. Launch Methods

### Method A: Using Uvicorn (Recommended)

#### Development Mode (with auto-reload)

```bash
python3 -m uvicorn app.main:app --reload
```

| Property    | Value                        |
|-------------|------------------------------|
| URL         | http://127.0.0.1:8000        |
| Auto-reload | Yes (restarts on code change)|
| Use for     | Local development            |

#### Development Mode (custom host and port)

```bash
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```

| Property    | Value                                  |
|-------------|----------------------------------------|
| URL         | http://0.0.0.0:8080                    |
| Accessible  | From other devices on the same network |
| Use for     | Testing from other machines / mobile   |

#### Production Mode (single worker)

```bash
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

| Property    | Value                      |
|-------------|----------------------------|
| Auto-reload | No                         |
| Use for     | Simple production deploys  |

#### Production Mode (multiple workers)

```bash
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

| Property    | Value                                                  |
|-------------|--------------------------------------------------------|
| Workers     | 4 (recommended formula: `2 * CPU_CORES + 1`)          |
| Use for     | High-traffic production environments                   |

#### With SSL / HTTPS

```bash
python3 -m uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 443 \
    --ssl-keyfile ./key.pem \
    --ssl-certfile ./cert.pem
```

#### With Custom Log Level

```bash
python3 -m uvicorn app.main:app --reload --log-level debug
```

Available log levels: `critical` | `error` | `warning` | `info` (default) | `debug` | `trace`

---

### Method B: Using FastAPI Dev CLI

FastAPI provides a built-in development CLI (requires `fastapi-cli`):

#### Install FastAPI CLI

```bash
pip install "fastapi[standard]"
```

#### Launch with FastAPI Dev

```bash
fastapi dev app/main.py
```

| Property    | Value                         |
|-------------|-------------------------------|
| URL         | http://127.0.0.1:8000         |
| Auto-reload | Yes (enabled by default)      |
| Use for     | Quick local development       |

#### Launch with Custom Host and Port

```bash
fastapi dev app/main.py --host 0.0.0.0 --port 8080
```

#### Launch in Production Mode

```bash
fastapi run app/main.py
```

| Property    | Value                         |
|-------------|-------------------------------|
| URL         | http://0.0.0.0:8000           |
| Auto-reload | No                            |
| Use for     | Production deployments        |

#### Launch in Production with Custom Workers

```bash
fastapi run app/main.py --workers 4
```

---

### Method A vs Method B - Comparison

| Feature              | `uvicorn` (Method A)                   | `fastapi dev/run` (Method B)          |
|----------------------|----------------------------------------|---------------------------------------|
| Command              | `python3 -m uvicorn app.main:app`      | `fastapi dev app/main.py`             |
| Auto-reload          | Manual (`--reload` flag)               | Auto-enabled in `dev` mode            |
| Production mode      | Remove `--reload` flag                 | Use `fastapi run` instead of `dev`    |
| Multi-worker support | `--workers N`                          | `--workers N`                         |
| SSL support          | `--ssl-keyfile` / `--ssl-certfile`     | Not directly supported                |
| Fine-grained control | Full uvicorn flag access               | Simplified, fewer options             |
| Install requirement  | `uvicorn` (included in requirements)   | `fastapi[standard]` (extra install)   |
| Best for             | Full control & production              | Quick prototyping & development       |

---

## 3. Verifying the Server

Once launched, you should see:

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using StatReload
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Health Check

```bash
curl http://localhost:8000/health
```

Expected response:

```json
{"status": "healthy"}
```

### Root Endpoint

```bash
curl http://localhost:8000/
```

Expected response:

```json
{
  "message": "Restaurant Food API",
  "version": "1.0.0",
  "docs": "/docs",
  "redoc": "/redoc",
  "endpoints": {
    "restaurants": "/api/v1/restaurants",
    "categories": "/api/v1/categories",
    "menus": "/api/v1/menus",
    "customers": "/api/v1/customers",
    "orders": "/api/v1/orders",
    "reviews": "/api/v1/reviews",
    "analytics": "/api/v1/analytics"
  }
}
```

---

## 4. API Documentation (Auto-Generated)

| Type                    | URL                                    |
|-------------------------|----------------------------------------|
| Swagger UI (Interactive)| http://localhost:8000/docs             |
| ReDoc (Read-only)       | http://localhost:8000/redoc            |
| OpenAPI JSON Schema     | http://localhost:8000/openapi.json     |

---

## 5. Available API Endpoints

**Base URL:** `http://localhost:8000/api/v1`

| Router         | Path                    | Endpoints |
|----------------|-------------------------|-----------|
| Restaurants    | `/api/v1/restaurants`   | 12        |
| Categories     | `/api/v1/categories`    | 6         |
| Menus          | `/api/v1/menus`         | 8         |
| Customers      | `/api/v1/customers`     | 10        |
| Orders         | `/api/v1/orders`        | 6         |
| Reviews        | `/api/v1/reviews`       | 7         |
| Analytics      | `/api/v1/analytics`     | 6         |
| **Total**      |                         | **57**    |

---

## 6. Quick Test Commands

```bash
# List all restaurants
curl http://localhost:8000/api/v1/restaurants/

# Get a specific restaurant
curl http://localhost:8000/api/v1/restaurants/1

# Search menus by keyword
curl "http://localhost:8000/api/v1/menus/search?q=chicken"

# Filter vegetarian menu items
curl "http://localhost:8000/api/v1/menus/?vegetarian=true"

# Filter by price range
curl "http://localhost:8000/api/v1/menus/?price_min=5&price_max=15"

# Get all orders with status 'delivered'
curl "http://localhost:8000/api/v1/orders/?status=delivered"

# Get analytics dashboard
curl http://localhost:8000/api/v1/analytics/dashboard

# Get top spenders
curl http://localhost:8000/api/v1/analytics/customers/top-spenders

# Get restaurant stats
curl http://localhost:8000/api/v1/restaurants/1/stats
```

---

## 7. Stopping the Server

**If running in foreground:**

```
Press CTRL+C
```

**If running in background:**

```bash
# Find and kill the process on port 8000
kill $(lsof -t -i:8000)
```

---

## 8. Uvicorn Flags Reference

| Flag                   | Description                    | Default     |
|------------------------|--------------------------------|-------------|
| `--host HOST`          | Bind address                   | `127.0.0.1` |
| `--port PORT`          | Bind port                      | `8000`      |
| `--reload`             | Enable auto-reload             | Disabled    |
| `--workers N`          | Number of worker processes     | `1`         |
| `--log-level LEVEL`    | Log verbosity level            | `info`      |
| `--ssl-keyfile PATH`   | SSL key file path              | None        |
| `--ssl-certfile PATH`  | SSL certificate file path      | None        |
| `--timeout-keep-alive` | Keep-alive timeout (seconds)   | `5`         |
| `--limit-concurrency`  | Max concurrent connections     | None        |
| `--limit-max-requests` | Max requests before restart    | None        |

---

## 9. FastAPI CLI Flags Reference

| Flag                   | Description                    | Default     |
|------------------------|--------------------------------|-------------|
| `--host HOST`          | Bind address                   | `127.0.0.1` |
| `--port PORT`          | Bind port                      | `8000`      |
| `--reload / --no-reload` | Toggle auto-reload           | On for `dev`|
| `--workers N`          | Number of worker processes     | `1`         |

---

## 10. Troubleshooting

| Issue                                        | Solution                                           |
|----------------------------------------------|----------------------------------------------------|
| `command not found: python3`                 | Install Python 3.10+ from python.org               |
| `No module named 'fastapi'`                  | Run `pip install -r requirements.txt`              |
| `No module named 'uvicorn'`                  | Run `pip install uvicorn[standard]`                |
| `Address already in use (port 8000)`         | Kill existing process: `kill $(lsof -t -i:8000)`   |
| `ModuleNotFoundError: No module named 'app'` | Ensure you are in the project root directory       |
| `command not found: fastapi`                 | Run `pip install "fastapi[standard]"`              |
| Permission denied on port 443                | Use `sudo` or choose a port above 1024             |
