"""
Global CORS middleware for Odoo 18.

Monkey-patches Application.__call__ to inject Access-Control-Allow-*
headers on every HTTP response, including built-in routes like
/web/session/authenticate and /web/dataset/call_kw.
"""

import logging
from werkzeug.wrappers import Response
from odoo.http import Application

_logger = logging.getLogger(__name__)
_original_call = Application.__call__

def _get_cors_headers(environ):
  # Reflect the requesting origin, otherwise set to *
  origin = environ.get("HTTP_ORIGIN", "*")

  return {
    "Access-Control-Allow-Origin": origin,
    "Access-Control-Allow-Methods": "GET, POST, PUT, PATCH, DELETE, OPTIONS",
    "Access-Control-Allow-Headers": "Origin, X-Requested-With, Content-Type, Accept, Authorization, Cookie",
    "Access-Control-Allow-Credentials": "true",
    "Access-Control-Expose-Headers": "Set-Cookie, Cookie, Authorization, X-OpenERP-Session-Id",
    "Access-Control-Max-Age": "86400",
  }

def _cors_start_response_wrapper(environ, original_start_response):
  """Return a start_response that appends CORS headers."""
  def wrapped(status, response_headers, exc_info=None):
    existing = {h[0].lower() for h in response_headers}
    for key, value in _get_cors_headers(environ).items():
      if key.lower() not in existing:
        response_headers.append((key, value))
    return original_start_response(status, response_headers, exc_info)
  return wrapped


def _patched_call(self, environ, start_response):
  """Application.__call__ with global CORS support."""
  if environ.get("REQUEST_METHOD") == "OPTIONS":
    response = Response(status=204)
    for key, value in _get_cors_headers(environ).items():
      response.headers[key] = value
    return response(environ, start_response)

  return _original_call(self, environ, _cors_start_response_wrapper(environ, start_response))


Application.__call__ = _patched_call
_logger.info("Global CORS middleware installed (allow-origin=dynamic)")
