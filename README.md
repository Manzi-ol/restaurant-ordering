# Restaurant Ordering

> Project #71 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A table-side ordering app: browse the menu by category, build a cart, place an
order, then follow it across the kitchen status board.

## Features

- Menu grouped by category with prices and sold-out items
- Session cart with quantity limits and live totals
- Checkout validation for customer name and table
- Kitchen board with New, Preparing and Ready columns
- One-click status advance through to Served
- Prices snapshotted on each order line
- Demo menu seeded automatically on first run

## Install and run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate --run-syncdb
python manage.py runserver
```

Menu: http://127.0.0.1:8000 - Kitchen: http://127.0.0.1:8000/board

## Test

```bash
python manage.py test -v 2
```

## Structure

| Path | Purpose |
|------|---------|
| `config/settings.py` | Minimal Django settings (SQLite) |
| `core/models.py` | Category, MenuItem, Order, OrderItem |
| `core/views.py` | Menu, cart, checkout and board |
| `core/seed.py` | Demo menu and orders |
| `templates/` | Menu, cart, order and board pages |
| `core/tests.py` | Unit tests |

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 4: Full Stack & Impact.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/restaurant-ordering)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t restaurant-ordering .
docker run -p 8000:8000 -e PORT=8000 restaurant-ordering
```
