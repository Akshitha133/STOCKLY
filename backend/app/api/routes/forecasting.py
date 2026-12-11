from datetime import date, datetime, timezone
import math
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import (
    require_any_permission,
    require_business_scope,
    resolve_branch_scope,
)
from app.core.rbac import Role, has_permission
from app.db.session import get_db
from app.models.entities import User
from app.schemas.forecasting import (
    ForecastEvaluationResponse,
    ProductForecastListResponse,
)
from app.services.forecasting import (
    evaluate_forecast_models,
    generate_product_forecasts,
)

router = APIRouter(prefix="/api/forecasting", tags=["Demand Forecasting"])


@router.get("/products", response_model=ProductForecastListResponse)
def list_product_forecasts(
    branch_id: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    data_basis: Optional[str] = Query(default=None),
    only_reorder_needed: bool = Query(default=False),
    as_of_date: Optional[date] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(
        require_any_permission("forecasts:read", "suggestions:view", "alerts:view")
    ),
    db: Session = Depends(get_db),
) -> ProductForecastListResponse:
    biz_id = require_business_scope(current_user)
    scoped_branch_id = resolve_branch_scope(branch_id, current_user, db)
    all_items, eval_res = generate_product_forecasts(
        db,
        branch_id=scoped_branch_id,
        business_id=biz_id,
        category=category,
        search=search,
        data_basis_filter=data_basis,
        only_reorder_needed=only_reorder_needed,
        as_of_date=as_of_date,
    )

    total = len(all_items)
    total_pages = max(1, math.ceil(total / page_size))
    safe_page = min(page, total_pages)
    start = (safe_page - 1) * page_size
    page_items = all_items[start : start + page_size]

    if not has_permission(Role(current_user.role), "products:view_cost"):
        for item in page_items:
            item.unit_cost = None
            item.estimated_purchase_cost = None

    historical_count = sum(1 for it in all_items if not it.is_insufficient_history)
    insufficient_count = sum(1 for it in all_items if it.is_insufficient_history)
    reorder_needed_count = sum(1 for it in all_items if it.recommended_order_qty > 0)

    active_name = (
        eval_res.candidate_model.name
        if eval_res.active_model_selected == "candidate"
        else eval_res.baseline_model.name
    )

    return ProductForecastListResponse(
        scope="all" if scoped_branch_id is None else scoped_branch_id,
        as_of_date=as_of_date or datetime.now(timezone.utc).date(),
        latest_pos_sale_date=eval_res.latest_pos_sale_date,
        data_lag_days=eval_res.data_lag_days,
        is_stale_data=eval_res.is_stale_data,
        any_branch_stale=eval_res.any_branch_stale,
        any_branch_missing_history=eval_res.any_branch_missing_history,
        active_branch_count=eval_res.active_branch_count,
        fresh_branch_count=eval_res.fresh_branch_count,
        stale_branch_count=eval_res.stale_branch_count,
        missing_history_branch_count=eval_res.missing_history_branch_count,
        branch_freshness=eval_res.branch_freshness,
        stale_data_warning=eval_res.stale_data_warning,
        replenishment_paused=eval_res.is_stale_data,
        active_model_name=active_name,
        model_beats_baseline=eval_res.beats_baseline,
        page=safe_page,
        page_size=page_size,
        total=total,
        total_pages=total_pages,
        historical_count=historical_count,
        insufficient_history_count=insufficient_count,
        reorder_needed_count=reorder_needed_count,
        items=page_items,
    )


@router.get("/evaluation", response_model=ForecastEvaluationResponse)
def get_forecast_evaluation(
    branch_id: Optional[str] = Query(default=None),
    holdout_days: int = Query(default=7, ge=3, le=30),
    as_of_date: Optional[date] = Query(default=None),
    current_user: User = Depends(
        require_any_permission("forecasts:read", "suggestions:view", "alerts:view")
    ),
    db: Session = Depends(get_db),
) -> ForecastEvaluationResponse:
    biz_id = require_business_scope(current_user)
    scoped_branch_id = resolve_branch_scope(branch_id, current_user, db)
    return evaluate_forecast_models(
        db,
        branch_id=scoped_branch_id,
        business_id=biz_id,
        as_of_date=as_of_date,
        holdout_days=holdout_days,
    )
