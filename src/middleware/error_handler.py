"""Error handling middleware for Flask application."""

import logging
import traceback
from functools import wraps

from flask import jsonify

logger = logging.getLogger(__name__)


class VectorizationError(Exception):
    """Base exception for vectorization service errors."""

    def __init__(self, message: str, status_code: int = 500):
        super().__init__(message)
        self.status_code = status_code


class ValidationError(VectorizationError):
    """Input validation errors (400)."""

    def __init__(self, message: str):
        super().__init__(message, status_code=400)


class NotFoundError(VectorizationError):
    """Resource not found errors (404)."""

    def __init__(self, message: str):
        super().__init__(message, status_code=404)


class UnsupportedFormatError(VectorizationError):
    """Unsupported file format errors (415)."""

    def __init__(self, message: str):
        super().__init__(message, status_code=415)


def register_error_handlers(app):
    """Register error handlers on a Flask app.

    Provides consistent JSON error responses for all exception types.
    """

    @app.errorhandler(VectorizationError)
    def handle_vectorization_error(error):
        logger.warning(f"VectorizationError ({error.status_code}): {error}")
        return jsonify({
            "error": str(error),
            "status": "error",
            "code": error.status_code,
        }), error.status_code

    @app.errorhandler(404)
    def handle_not_found(error):
        return jsonify({
            "error": "Resource not found",
            "status": "error",
            "code": 404,
        }), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        return jsonify({
            "error": "Method not allowed",
            "status": "error",
            "code": 405,
        }), 405

    @app.errorhandler(500)
    def handle_internal_error(error):
        logger.error(f"Internal error: {error}\n{traceback.format_exc()}")
        return jsonify({
            "error": "Internal server error",
            "status": "error",
            "code": 500,
        }), 500
