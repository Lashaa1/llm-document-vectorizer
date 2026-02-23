"""
Entry point for the extract-embed vectorization service.

Can be run directly (python main.py) or via gunicorn (gunicorn main:app).
"""

import os

from src.app import app

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true")
