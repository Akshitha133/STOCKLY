from typing import Optional

from fastapi import Depends, FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.routes import (
    admin,
    analytics,
    auth,
    branches,
    festivals,
    forecasting,
    inventory,
    products,
    purchase_orders,
    retail,
    suppliers,
    transfers,
    verification,
)
from app.core.config import Settings, get_settings
from app.db.session import get_db


def create_app(settings_override: Optional[Settings] = None) -> FastAPI:
    active_settings = settings_override or get_settings()
    is_production = active_settings.app_env.strip().lower() == "production"

    application = FastAPI(
        title="Vantage Retail API",
        version="1.0.0",
        description="Multi-Branch Retail Analytics & RBAC Operations API",
        docs_url=None if is_production else "/docs",
        redoc_url=None if is_production else "/redoc",
        openapi_url=None if is_production else "/openapi.json",
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=active_settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.get("/api/health", tags=["System"])
    def health_check(db: Session = Depends(get_db)):
        try:
            db.execute(text("SELECT 1"))
        except Exception:
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content={
                    "status": "error",
                    "database": "unavailable",
                    "environment": active_settings.app_env,
                },
            )
        return {
            "status": "ok",
            "database": "ok",
            "environment": active_settings.app_env,
        }

    application.include_router(auth.router)
    application.include_router(branches.router)
    application.include_router(products.router)
    application.include_router(inventory.router)
    application.include_router(suppliers.router)
    application.include_router(purchase_orders.router)
    application.include_router(analytics.router)
    application.include_router(festivals.router)
    application.include_router(forecasting.router)
    application.include_router(retail.router)
    application.include_router(transfers.router)
    application.include_router(admin.router)
    application.include_router(verification.router)
    return application


app = create_app()
