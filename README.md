# Istighfar Backend

REST API for the **Istighfar** tasbih app. It serves the list of adhkar (remembrances) that the mobile app displays and counts.

Built with **FastAPI**, **Pydantic**, and **uv**.

> **Status:** early stage. Data is held in memory and resets when the server restarts. PostgreSQL support is planned.

---

## Features

- `GET /adhkar`: list of adhkar with Arabic text and transliteration
- `GET /health`: health check for monitoring and deployments
- Interactive API docs at `/docs`
- Layered architecture (router → service → repository) for easy storage swaps
- Fully typed (`mypy --strict`), linted (`ruff`), and tested (`pytest`)

---

## Tech Stack

| Tool | Purpose |
|---|---|
| [Python 3.12](https://www.python.org/) | Language |
| [FastAPI](https://fastapi.tiangolo.com/) | Web framework |
| [Pydantic](https://docs.pydantic.dev/) | Data validation and schemas |
| [uv](https://docs.astral.sh/uv/) | Dependency and environment management |
| [pytest](https://docs.pytest.org/) | Testing |
| [ruff](https://docs.astral.sh/ruff/) | Linting and formatting |
| [mypy](https://mypy-lang.org/) | Static type checking |

---

## Getting Started

### Prerequisites

- [uv](https://docs.astral.sh/uv/getting-started/installation/) installed (it installs Python 3.12 for you if needed)

### Installation

```bash
git clone https://github.com/<your-username>/istighfar-backend.git
cd istighfar-backend
uv sync
```

### Run the server

```bash
uv run fastapi dev main.py
```

The API is now running at **http://127.0.0.1:8000**.

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

---

## API Reference

### `GET /health`

Checks that the service is running.

```json
{ "status": "ok" }
```

### `GET /adhkar`

Returns all adhkar.

```json
[
  {
    "id": 1,
    "text": "أستغفر الله",
    "transliteration": "Astaghfirullah",
    "target_count": null
  },
  {
    "id": 2,
    "text": "سبحان الله",
    "transliteration": "SubhanAllah",
    "target_count": null
  }
]
```

| Field | Type | Description |
|---|---|---|
| `id` | `int` | Unique identifier |
| `text` | `string` | Arabic text of the dhikr |
| `transliteration` | `string \| null` | Latin-script pronunciation |
| `target_count` | `int \| null` | Optional number of repetitions to aim for |

---

## Project Structure

```
istighfar-backend/
├── main.py                 # App entry point, registers routers
├── app/
│   ├── health/
│   │   └── router.py       # GET /health
│   └── adhkar/
│       ├── schemas.py      # Pydantic models (Dhikr)
│       ├── repository.py   # Data storage (in-memory for now)
│       ├── service.py      # Business logic
│       └── router.py       # GET /adhkar
├── tests/
│   ├── conftest.py         # Test client + fresh repository per test
│   ├── test_health.py
│   └── test_adhkar.py
└── pyproject.toml          # Dependencies and tool config
```

### Architecture

Each feature is split into layers with a single responsibility:

```
HTTP request → Router → Service → Repository → Data
```

- **Router**: handles HTTP (paths, status codes, response models)
- **Service**: holds business rules
- **Repository**: reads and writes data
- **Schemas**: define the data shape

The layers are connected through FastAPI's `Depends`, so any layer can be replaced, for example swapping the in-memory repository for a PostgreSQL one, without changing the others. Tests use the same mechanism (`app.dependency_overrides`) to get an isolated repository per test.

---

## Development

```bash
# Run tests
uv run pytest

# Lint (and auto-fix)
uv run ruff check . --fix

# Format
uv run ruff format .

# Type check
uv run mypy .
```

Please make sure all four pass before opening a pull request.

### Adding a new feature

1. Define the schema in `schemas.py`
2. Add data access in `repository.py`
3. Add logic in `service.py`
4. Expose the endpoint in `router.py`
5. Register the router in `main.py` (new modules only)
6. Write tests in `tests/`

---

## Roadmap

- [ ] PostgreSQL storage
- [ ] Move default adhkar to a seed script
- [ ] Create / update / delete adhkar
- [ ] Per-user counters and progress tracking
- [ ] Authentication
- [ ] Docker setup and deployment

---

## Contributing

1. Fork the repository
2. Create a branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m "Add my feature"`
4. Push the branch: `git push origin feature/my-feature`
5. Open a pull request

---

## License

No license has been chosen yet. Add a `LICENSE` file (for example MIT) before accepting outside contributions.
# istighfar_app_backend
