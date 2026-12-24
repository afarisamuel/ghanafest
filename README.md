# GhanaFest Saskatchewan 2027

Official web platform for **GhanaFest Saskatchewan Event Productions Inc.** (August 2027 • Regina, Saskatchewan), built with **Python Django**, **Jinja2**, **Stripe Checkout (CAD)**, and **Django Unfold Admin**.

## Local Development

```bash
uv sync
uv run python manage.py migrate
uv run python manage.py seed_festival
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

- **Public Site**: `http://127.0.0.1:8000/`
- **Unfold Admin**: `http://127.0.0.1:8000/admin/`
- **Staff Gate QR Check-In**: `http://127.0.0.1:8000/check-in/`

## Stripe Checkout & Webhooks (CAD)

Copy `.env.example` to `.env` (or export environment variables) and set `STRIPE_SECRET_KEY`, `STRIPE_PUBLISHABLE_KEY`, and `STRIPE_WEBHOOK_SECRET`.

For local webhook testing with the Stripe CLI:

```bash
stripe listen --forward-to http://127.0.0.1:8000/stripe/webhook/
```

## Periodic Maintenance & Production (SQLite WAL Mode)

SQLite is configured with `WAL` journal mode, `IMMEDIATE` transactions, and a 20-second busy timeout for production concurrency. Set `SQLITE_DB_PATH` to a persistent volume path in production.

Create an online-safe SQLite backup anytime:

```bash
uv run python manage.py backup_sqlite
```

Expired 15-minute ticket holds are cleaned up automatically on `/tickets/`, or manually via:

```bash
uv run python manage.py release_expired_holds
```

Collect static files for WhiteNoise before deploying with `DJANGO_DEBUG=False`:

```bash
uv run python manage.py collectstatic --noinput
uv run python manage.py check --deploy
```

## Running Tests

```bash
uv run python manage.py test
```
