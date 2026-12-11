from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title="Vantage Retail API",
    version="1.0.0",
    description="Multi-Branch Retail Analytics & RBAC Operations API",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", tags=["System"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "environment": settings.app_env}


app.include_router(auth.router)
app.include_router(branches.router)
app.include_router(products.router)
app.include_router(inventory.router)
app.include_router(suppliers.router)
app.include_router(purchase_orders.router)
app.include_router(analytics.router)
app.include_router(festivals.router)
app.include_router(forecasting.router)
app.include_router(retail.router)
app.include_router(transfers.router)
app.include_router(admin.router)
app.include_router(verification.router)
