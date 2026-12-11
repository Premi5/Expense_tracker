"""Development entry point.

Run from the project root:

    python app.py

then open http://127.0.0.1:5000 .  Host, port and debug mode are
controlled with the HOST, PORT and FLASK_DEBUG environment variables.
"""

import os

from expense_tracker import create_app

app = create_app()

if __name__ == "__main__":
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG", "0") == "1",
    )
