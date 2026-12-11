"""Central application configuration.

Every tunable knob lives in this single module so it is obvious where to
change behaviour (database location, currency symbol, page size, secret
key).  Values can be overridden with environment variables, and tests
override them by passing a dict to ``create_app()``.
"""

import os
from pathlib import Path

#: Project root (the folder that contains this file).
BASE_DIR = Path(__file__).resolve().parent


class Config:
    """Default configuration, overridable via environment variables."""

    # Used to sign Flask sessions / flash messages - set a real value in
    # production (e.g. `python -c "import secrets; print(secrets.token_hex())"`).
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")

    # SQLite database file.  Override with $EXPENSE_TRACKER_DB to point at
    # a different location (useful for tests, demos and container volumes).
    DATABASE = os.environ.get(
        "EXPENSE_TRACKER_DB", str(BASE_DIR / "expense_tracker.db")
    )

    # Symbol shown next to amounts (cosmetic only - amounts are plain numbers).
    CURRENCY = os.environ.get("EXPENSE_TRACKER_CURRENCY", "$")

    # How many expenses to show per page in the list view.
    EXPENSES_PER_PAGE = 10
