# 💸 Personal Expense Tracker

A small but complete web application for tracking personal expenses, built with
**Python 3 / Flask / SQLite**. It records everyday spending in five categories
(food, travel, shopping, education, others), calculates daily, weekly and
monthly totals, and visualises where the money goes with category, daily and
monthly-trend charts.

The project is intentionally organised the way a production Flask app would
be: an application factory, a blueprint for routing, a dedicated
data-access layer, a validation layer, a reporting (analytics) layer, and a
test suite that covers all of it.

---

## Features

| # | Requirement | Where it lives |
|---|-------------|----------------|
| 1 | Responsive web interface (mobile → desktop, dark mode) | `templates/`, `static/css/style.css` |
| 2 | Add / edit / delete expenses | `routes.py` (`add_expense`, `edit_expense`, `delete_expense`) |
| 3 | Five categories: food, travel, shopping, education, others | `validation.CATEGORIES` (single source of truth) |
| 4 | Daily, weekly and monthly totals | `analytics.snapshot()` — "Today / This week / This month" cards |
| 5 | Category-wise expense charts (doughnut, daily bars, 6-month trend) | `analytics.category_breakdown / daily_series / monthly_trend`, rendered by `static/js/app.js` |
| 6 | Monthly expense summaries (per-category table, share %, Δ vs previous month) | `analytics.monthly_summary()` |
| 7 | Input validation and error handling (client + server + SQL constraints) | `validation.py`, HTML5 attributes, `CHECK` constraints in `db.py` |
| 8 | SQLite persistence | `db.py`, `repository.py` |
| 9 | Reusable, single-purpose modules | see the structure below |
| 10 | Complete source, requirements.txt, README | this repository |

Extras: a JSON API (`/api/expenses`, `/api/summary`), a health endpoint
(`/healthz`), a demo-data seeder, and an end-to-end smoke test that boots the
real server and exercises every feature with curl.

## Screens

- **Dashboard** — Today / This week / This month cards; doughnut chart of the
  selected month by category; bar chart of daily spending; line chart of the
  last six months; a monthly summary table with shares and change vs the
  previous month; the five most recent expenses; and a month picker.
- **Expenses** — filterable (category, date range, text search) and paginated
  table with inline Edit / Delete actions.
- **Add / Edit form** — validated number, date, category and description
  fields, with server-side errors listed inline and the user's input kept.

## Tech stack

- **Backend**: Python 3.10+ (developed on 3.12), Flask 3, sqlite3 (standard
  library - no ORM required for an app this size).
- **Frontend**: server-rendered Jinja2 templates, a hand-written responsive
  stylesheet (CSS Grid, custom properties, dark mode via
  `prefers-color-scheme`), vanilla JS, and [Chart.js 4](https://www.chartjs.org/)
  vendored locally under `static/vendor/` so the app works fully offline.
- **Tests**: pytest (unit + integration), plus a curl-based smoke test.

## Project structure

```
expense-tracker/
├── app.py                     # development entry point (python app.py)
├── config.py                  # all configuration knobs in one place
├── requirements.txt           # runtime dependencies (just Flask)
├── requirements-dev.txt       # + pytest for development
├── pytest.ini                 # test discovery / path setup
├── .gitignore
├── expense_tracker/           # the application package
│   ├── __init__.py            # create_app() application factory
│   ├── db.py                  # SQLite connection management + schema
│   ├── repository.py          # ALL SQL lives here (data-access layer)
│   ├── validation.py          # input validation (single source of truth)
│   ├── analytics.py           # period maths + dashboard figures
│   ├── routes.py              # HTTP endpoints (blueprint)
│   ├── templates/
│   │   ├── base.html          # layout: nav, flash messages, footer
│   │   ├── index.html         # dashboard
│   │   ├── expenses.html      # filterable, paginated list
│   │   ├── expense_form.html  # shared add/edit form
│   │   └── errors/404.html, 500.html
│   └── static/
│       ├── css/style.css      # responsive stylesheet (dark mode included)
│       ├── js/app.js          # Chart.js wiring, confirm dialogs, flash UX
│       └── vendor/chart.umd.js
├── scripts/
│   ├── seed_demo.py           # fill the DB with 30 sample expenses
│   └── smoke_test.sh          # end-to-end HTTP test of every feature
└── tests/                     # 111 pytest cases
    ├── conftest.py            # fixtures: app, client, seed
    ├── test_validation.py     # validation layer, parametrised
    ├── test_repository.py     # CRUD, filters, aggregates (in-memory SQLite)
    ├── test_analytics.py     # period maths, summaries, chart series
    └── test_routes.py         # HTTP behaviour of every endpoint
```

## Quick start

```bash
# 1. get the code and enter the folder
cd expense-tracker

# 2. (recommended) create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. install dependencies
pip install -r requirements.txt

# 4. run the app
python app.py
```

Then open **http://127.0.0.1:5000**. The SQLite database is created
automatically on first start (`expense_tracker.db` in the project root).

Want to see it with data first?

```bash
python scripts/seed_demo.py      # adds 30 sample expenses
```

### Configuration (environment variables)

| Variable | Default | Purpose |
|----------|---------|---------|
| `EXPENSE_TRACKER_DB` | `./expense_tracker.db` | Path of the SQLite file |
| `EXPENSE_TRACKER_CURRENCY` | `$` | Symbol shown next to amounts |
| `SECRET_KEY` | `dev-only-change-me` | Signs sessions/flash messages — set a real one if others can reach your server |
| `HOST` / `PORT` | `127.0.0.1` / `5000` | Bind address of `app.py` |
| `FLASK_DEBUG` | `0` | `1` enables auto-reload |

## Database schema

```sql
CREATE TABLE expenses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    amount      REAL NOT NULL CHECK (amount > 0),
    category    TEXT NOT NULL CHECK (category IN
                ('food','travel','shopping','education','others')),
    description TEXT NOT NULL DEFAULT '',
    date_spent  TEXT NOT NULL,            -- ISO date 'YYYY-MM-DD'
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX idx_expenses_date     ON expenses (date_spent);
CREATE INDEX idx_expenses_category ON expenses (category);
```

Notes: ISO dates sort correctly as plain text (`BETWEEN '2026-12-01' AND
'2026-12-31'` just works); the two indexes back the range and category
filters; the `CHECK` constraints are a last line of defence behind the Python
validators.

## REST API

| Endpoint | Description |
|----------|-------------|
| `GET /api/expenses?category=food&q=ticket&date_from=…&date_to=…&page=1` | Filtered, paginated expense list (JSON) |
| `GET /api/summary?month=2026-12` | Period totals, per-category amounts and shares, change vs previous month |
| `GET /healthz` | Liveness probe |

Example:

```console
$ curl -s "http://127.0.0.1:5000/api/summary?month=2026-12"
{"by_category":[{"category":"food","pct":34.3,"total":132.0}, ...
 "change_pct":12.5,"expense_count":9,"grand_total":384.7,
 "label":"December 2026","month":"2026-12","previous_month_total":341.9, ...}
```

## Testing

```bash
pip install -r requirements-dev.txt   # pytest

python -m pytest          # 111 unit + integration tests
bash scripts/smoke_test.sh  # end-to-end: boots the real server, ~36 HTTP checks
```

What is covered where:

- `test_validation.py` — amount/category/date/description rules, including
  edge cases like `nan`, `inf`, 3 decimal places, future dates, 29 Feb on
  non-leap years, and multi-error collection.
- `test_repository.py` — CRUD round-trips, every filter, LIKE-wildcard
  escaping, pagination, all aggregate queries, and CHECK-constraint
  rejection of bad rows.
- `test_analytics.py` — week/month boundary maths, snapshot totals, monthly
  summaries (including the change %), zero-filled chart series.
- `test_routes.py` — every endpoint through Flask's test client: redirects,
  400/404/405 status codes, error re-rendering, open-redirect protection,
  pagination and JSON shapes.

## Python & Flask concepts used (and why)

- **Application factory** (`create_app()` in `expense_tracker/__init__.py`) —
  building the app from a function instead of a module-level `app = Flask()`
  lets tests create many isolated instances, each with its own throwaway
  database. This is the pattern Flask itself recommends.
- **Blueprints** (`routes.py`) — URL routes grouped in a registerable object,
  keeping the factory small and making a future split into several
  blueprints (e.g. `auth`, `api`) trivial.
- **Layered architecture** — HTTP (`routes.py`) → validation
  (`validation.py`) → data access (`repository.py`) / reporting
  (`analytics.py`). Each layer is importable and testable without the ones
  above it; `test_repository.py` runs against plain `sqlite3` with no Flask
  involved.
- **Parameterised SQL everywhere** — user input is always bound with `?`
  placeholders, never formatted into the SQL string. Combined with the
  whitelisted WHERE fragments in `repository.list()`, SQL injection is
  impossible by construction. Search input additionally escapes LIKE
  wildcards (`%`, `_`) so users can search for literal characters.
- **`g` + `teardown_appcontext`** (`db.py`) — the canonical Flask pattern for
  raw sqlite3: one lazily-opened connection per request, closed
  automatically when the request ends, reused if a request touches the DB
  several times.
- **Dataclasses** (`Expense`, `ExpenseInput`, `MonthlySummary`, `Totals`) —
  typed, self-documenting value objects; `frozen=True` makes them immutable
  after validation.
- **Custom exception with a message list** (`ValidationError`) — the UI can
  show *all* problems with a submission at once instead of one per round
  trip, while still being a `ValueError` subclass.
- **`Decimal` for money** — floats cannot represent 0.1 exactly
  (`0.1 + 0.2 == 0.30000000000000004`); amounts are parsed with `Decimal`,
  quantised to 2 places, and only then stored as REAL (see trade-offs
  below).
- **Decorators as registration** — `@bp.get()`, `@app.errorhandler()`,
  `@app.template_filter()`, `@app.context_processor()` are all functions
  that take your function and register it somewhere. Same idea as
  `@pytest.fixture`.
- **Template inheritance & context** — pages `extend base.html` and fill
  `blocks`; a `context_processor` injects the category list into every
  template; the `money` filter formats amounts once, centrally.
- **Error handling** — friendly 404/500 pages (JSON errors for `/api/*`
  paths), 400 re-renders that keep the user's typed values, flash messages
  for feedback, and HTTP-verb discipline (mutations are POST-only, so
  `GET /expenses/1/delete` correctly returns 405).
- **Testing fixtures** — `tmp_path`-scoped app/database per test,
  Flask's `test_client()` for real WSGI requests without a socket, and
  `pytest.mark.parametrize` for validation tables.
- **Responsive CSS** — CSS Grid with `auto-fit`/`minmax` reflows every
  section without media-query bookkeeping; custom properties give a dark
  theme via one `prefers-color-scheme` block; wide tables scroll inside
  `.table-wrap` containers instead of stretching the page; the viewport
  meta tag makes phones render at their real width.

## Design decisions & trade-offs

- **sqlite3 instead of an ORM.** For a single-user local tool, Flask-SQLAlchemy
  would add a dependency and indirection without benefit. The repository
  class confines all SQL to one file, so switching to an ORM later touches
  exactly one module.
- **Money stored as REAL.** SQLite has no Decimal type. We keep the window of
  float exposure tiny: input is validated with `Decimal`, quantised to 2
  places, and all display goes through `%.2f` formatting. For a
  multi-currency, multi-user product you would store integer cents instead —
  noted here deliberately.
- **Chart data embedded as JSON** (`<script type="application/json">`) rather
  than fetched via AJAX — one source of truth, fewer moving parts, and the
  numbers in the DOM are exactly what the server computed.
- **Vendored Chart.js** — no CDN required, works offline; bump the version by
  replacing one file.
- **Auth/CSRF left out.** This is a personal, single-user, localhost tool;
  `SECRET_KEY` and CSRF matter the moment it faces other users. The layering
  makes adding them straightforward.
- **Schema auto-creation on startup** (`CREATE TABLE IF NOT EXISTS`) — zero
  manual setup steps for a local app; migrations would be the answer for a
  product with deployed instances.

## Possible extensions

Budgets per category with progress bars · CSV/JSON export & import ·
recurring expenses · multiple users with authentication · tests for the
JS (Playwright) · swap the `repository` for PostgreSQL behind the same
interface.

---

*Built as a demonstration of idiomatic Flask structure: application factory,
blueprints, layered modules, parameterised SQL, thorough validation and a
fully automated test suite.*
