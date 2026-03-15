from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.routers import (
    alerts_router,
    dashboard_router,
    hosts_router,
    latency_router,
    probes_router,
    ssl_router,
    topology_router,
    traceroute_router,
)


@asynccontextmanager
async def lifespan(application: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="NetProbe",
    description="Network monitoring and diagnostics API",
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_prefix = "/api/v1"

app.include_router(hosts_router, prefix=api_prefix)
app.include_router(probes_router, prefix=api_prefix)
app.include_router(latency_router, prefix=api_prefix)
app.include_router(traceroute_router, prefix=api_prefix)
app.include_router(alerts_router, prefix=api_prefix)
app.include_router(ssl_router, prefix=api_prefix)
app.include_router(topology_router, prefix=api_prefix)
app.include_router(dashboard_router, prefix=api_prefix)


@app.get("/")
async def health_check():
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
    }
