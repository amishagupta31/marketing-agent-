"""Central configuration for the GoMax backend.

Every environment variable the backend reads is named here once, so the
deployment checklist and the audit have a single source of truth.
No secret value is ever logged or returned by this module.
"""
import os

# --- Supabase -------------------------------------------------------------
SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")
# Anon / publishable key: used for user-facing auth calls (sign in, refresh).
SUPABASE_ANON_KEY = os.environ.get("SUPABASE_ANON_KEY", "")
# Legacy HS256 projects only. Asymmetric projects are verified through JWKS.
SUPABASE_JWT_SECRET = os.environ.get("SUPABASE_JWT_SECRET", "")

# --- App ------------------------------------------------------------------
SITE_URL = os.environ.get("SITE_URL", "http://localhost:3000")
ALLOWED_ORIGINS = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "http://localhost:3000").split(",") if o.strip()]
ENVIRONMENT = os.environ.get("ENVIRONMENT", "development")

# --- Session cookies ------------------------------------------------------
ACCESS_COOKIE = "cr_at"
REFRESH_COOKIE = "cr_rt"
# Cookies are only sent over https outside local development.
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "1" if ENVIRONMENT != "development" else "0") == "1"
COOKIE_SAMESITE = os.environ.get("COOKIE_SAMESITE", "lax")
COOKIE_DOMAIN = os.environ.get("COOKIE_DOMAIN") or None
# Supabase default access-token lifetime is 1 h; refresh tokens roll for 30 d.
ACCESS_COOKIE_MAX_AGE = int(os.environ.get("ACCESS_COOKIE_MAX_AGE", 60 * 60))
REFRESH_COOKIE_MAX_AGE = int(os.environ.get("REFRESH_COOKIE_MAX_AGE", 60 * 60 * 24 * 30))

# --- Machine credentials (never sent to a browser) ------------------------
CRON_SECRET = os.environ.get("CRON_SECRET", "")

# --- Meta / Instagram -----------------------------------------------------
META_APP_ID = os.environ.get("META_APP_ID", "")
META_APP_SECRET = os.environ.get("META_APP_SECRET", "")
META_CONFIG_ID = os.environ.get("META_CONFIG_ID", "")
META_GRAPH_VERSION = os.environ.get("META_GRAPH_VERSION", "v23.0")
META_REDIRECT_URI = os.environ.get("META_REDIRECT_URI", "")

# --- Upload-Post (existing provider for connected accounts) ---------------
UPLOAD_POST_API_KEY = os.environ.get("UPLOAD_POST_API_KEY", "")

# --- Publishing -----------------------------------------------------------
# The atomic publish claim lives in the database (supabase/publish_claim.sql).
# Set to "0" only in a deployment that has not yet applied that migration.
REQUIRE_PUBLISH_CLAIM = os.environ.get("REQUIRE_PUBLISH_CLAIM", "1") == "1"
PUBLISH_CLAIM_TTL_SECONDS = int(os.environ.get("PUBLISH_CLAIM_TTL_SECONDS", 900))


def missing(*names: str) -> list[str]:
    """Names of the given settings that are empty — for /health, never values."""
    return [n for n in names if not globals().get(n)]
