"""Standardised error response helper."""
from flask import jsonify


def api_error(code: str, message: str, status: int = 400):
    return jsonify({"error_code": code, "message": message}), status
