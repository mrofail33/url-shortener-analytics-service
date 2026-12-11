# URL Shortener & Analytics Service

[![CI](https://github.com/mrofail33/url-shortener-analytics-service/actions/workflows/ci.yml/badge.svg)](https://github.com/mrofail33/url-shortener-analytics-service/actions/workflows/ci.yml)

A FastAPI URL shortener with PostgreSQL persistence, Redis lookup caching, and click analytics.

![API documentation](docs/screenshots/openapi-docs.png)

## Request flow

- `POST /api/urls`: validate an HTTP/HTTPS URL, generate a short code, and persist its mapping.
- `GET /{short_code}`: read Redis or fall back to the database, record click metadata, and return a redirect.
- `GET /api/urls/{short_code}/stats`: return click count and recent events.
- `GET /health`: basic API health check.

PostgreSQL is the source of truth. Cache connection failures, malformed JSON, and incomplete cache entries fall back to the database. Redis is an optimization; no cache speedup is claimed without a successful benchmark.

## Run locally

```bash
# Copy .env.example to .env first.
docker compose up --build
```

Open http://localhost:8000/docs for interactive examples.

## Tests

```bash
python -m venv .venv
# Activate .venv for your shell.
pip install -r requirements.txt
python -m pytest -q
```

Tests use in-memory SQLite and controlled Redis substitutes; no running database or cache is required. Cases cover creation, redirect status/location, saved click metadata, analytics, invalid input, unknown codes, Redis outages, malformed cache values, and cached redirects.

The CI workflow installs the declared dependencies and runs pytest on pushes and pull requests. These tests do not establish PostgreSQL/Redis integration performance.

## Benchmark and deployment boundaries

`scripts/benchmark_redirects.py` contains benchmark tooling. The archived September 2026 benchmark was blocked by unavailable Docker services; it does not support latency or cache-hit-rate claims. Docker and AWS deployment files are included, but a deployment configuration is not evidence of a live service.

See [deployment notes](docs/deployment-proof.md), [AWS setup](docs/aws-deployment-cloudwatch.md), and [security notes](docs/security-notes.md).

## Limitations

The service does not implement rate limiting, user authentication, or database migrations. It is a development project rather than a production URL service.

## License

MIT, see [LICENSE](LICENSE).
