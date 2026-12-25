"""GoMax Control Room API.

Authentication and authorization live in one place:
  core/security.py      verify a Supabase identity (signature, never the payload)
  core/permissions.py   the role model, unchanged: 'owner' and 'team'
  dependencies/auth.py  the dependencies every protected route uses
No router does its own role check.
"""
import logging

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

from core import config  # noqa: E402
from routers import admin, auth, data, ig, nudge, reply  # noqa: E402

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

app = FastAPI(title="GoMax Marketing Agent API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_credentials=True,          # the session cookies
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "x-cron-secret"],
)

app.include_router(reply.router)
app.include_router(nudge.router)
app.include_router(ig.router)
app.include_router(admin.router)
app.include_router(auth.router)
app.include_router(data.router)


@app.get("/health")
async def health():
    """Liveness plus which settings are missing — names only, never values."""
    return {
        "ok": True,
        "version": app.version,
        "missing_config": config.missing(
            "SUPABASE_URL", "SUPABASE_SERVICE_KEY", "SUPABASE_ANON_KEY", "CRON_SECRET",
        ),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
