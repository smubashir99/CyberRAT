"""
CyberRAT — Flask Extensions
================================
Author  : Syed Mubashir Ahmed Hashmi (20089221)
Project : CRAF Dissertation — DBS Dublin
Purpose : Instantiate all Flask extensions OUTSIDE the app factory
          to avoid circular imports.

Pattern: Extensions are created here (no app bound yet), then
         initialised with the app inside create_app() using
         extension.init_app(app).

Extensions:
  db       — SQLAlchemy ORM (database access for all models)
  jwt      — Flask-JWT-Extended (JSON Web Token management)
  limiter  — Flask-Limiter (rate limiting on auth endpoints)
  mail     — Flask-Mail (OTP email delivery)
"""

from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask import request
from flask_limiter import Limiter
from flask_mail import Mail

# ---- SQLAlchemy — database ORM ----
# All models import `db` from here.
db = SQLAlchemy()

# ---- JWTManager — stateless authentication ----
# Handles: token creation, verification, refresh, revocation hooks.
jwt = JWTManager()

# ---- Flask-Limiter — rate limiting ----
# Key = the real client IP. On Render every request reaches the app
# through Render's proxy, so request.remote_addr is the proxy's address
# and all users would share one limit. The real IP is the first entry
# of the X-Forwarded-For header that the proxy adds.
def client_ip() -> str:
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.remote_addr or "127.0.0.1"


# Specific limits are set per-route with @limiter.limit("X per minute")
limiter = Limiter(
    key_func=client_ip,
    default_limits=["2000 per day", "500 per hour"],
    storage_uri="memory://",
)


@limiter.request_filter
def _not_rate_limited() -> bool:
    """
    Never rate-limit:
      - CORS preflight requests (OPTIONS): the browser sends one before
        many API calls; counting them doubles every user's usage.
      - /api/health: Render calls it every few seconds. If it is limited
        it returns 429, Render marks the service unhealthy and restarts it.
    """
    return request.method == "OPTIONS" or request.path == "/api/health"


# ---- Flask-Mail — email delivery for OTP codes ----
# Configured via MAIL_* env variables or config.py MAIL_* keys.
mail = Mail()