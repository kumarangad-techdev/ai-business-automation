from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from .api.v1.router import api_router
from .core.config import CORS_ORIGINS

app = FastAPI(title="AI Business Automation", version="1.0.0")
if CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=CORS_ORIGINS,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "Authorization"],
    )

# `/api/v1` is the canonical API. Unversioned routes remain as compatibility aliases.
app.include_router(api_router, prefix="/api/v1")
app.include_router(api_router, include_in_schema=False)


FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if FRONTEND_DIST.is_dir():
    app.mount("/ui", StaticFiles(directory=FRONTEND_DIST, html=True), name="ui")
else:
    @app.get("/ui", include_in_schema=False)
    @app.get("/ui/", include_in_schema=False)
    def frontend_not_built():
        return HTMLResponse(
            """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Build the React UI</title>
<body style="font:16px/1.6 system-ui,sans-serif;max-width:680px;margin:12vh auto;padding:0 24px;color:#172437">
<h1>React frontend is not built yet</h1><p>Start the Vite development server from the frontend folder:</p>
<pre style="padding:16px;background:#f2f5f9;border-radius:8px">npm install\nnpm run dev</pre>
<p>For FastAPI to serve the UI, create the production build with <code>npm run build</code>.</p>
</body></html>""",
            status_code=503,
        )


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/ui/")
