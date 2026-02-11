"""
Billing router - quota, subscriptions, webhooks
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_active_user
from app.models.user import User, UserPlan
from app.schemas import QuotaResponse, QuotaDetail, UpgradeRequest, UpgradeResponse
from app.services.quota import get_quota_usage

router = APIRouter(tags=["Billing"])


@router.get("/quota", response_model=QuotaResponse)
async def get_quota(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's quota information"""
    quotas = await get_quota_usage(current_user.id, current_user.plan)
    return QuotaResponse(plan=current_user.plan, quotas=quotas)


@router.post("/billing/upgrade", response_model=UpgradeResponse)
async def upgrade_plan(
    request: UpgradeRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create checkout session for plan upgrade"""
    # TODO: Implement Stripe checkout
    # For now, return a placeholder
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Billing integration coming soon"
    )


@router.post("/billing/webhook")
async def webhook(request: Request):
    """Handle Stripe webhooks"""
    # TODO: Implement Stripe webhook handling
    payload = await request.body()
    # Process webhook
    return {"status": "received"}
