"""
Billing and subscription API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from pydantic import BaseModel
from datetime import datetime, timedelta

from core.database import get_db
from models.billing import Subscription, Invoice, UsageRecord
from models.organization import Organization
from api.routes.auth import get_current_user
from sqlalchemy import select

router = APIRouter()


class SubscriptionCreate(BaseModel):
    organization_id: int
    plan: str
    billing_cycle: str = "monthly"
    payment_method_id: Optional[str] = None


@router.post("/subscriptions", status_code=status.HTTP_201_CREATED)
async def create_subscription(
    sub_data: SubscriptionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a subscription"""
    # Verify organization access
    result = await db.execute(
        select(Organization).where(
            Organization.id == sub_data.organization_id,
            Organization.owner_id == current_user["user_id"]
        )
    )
    org = result.scalar_one_or_none()
    
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    # Plan pricing
    plan_pricing = {
        "starter": {"monthly": 99.0, "annual": 990.0},
        "professional": {"monthly": 499.0, "annual": 4990.0},
        "business": {"monthly": 1999.0, "annual": 19990.0},
    }
    
    amount = plan_pricing.get(sub_data.plan, {}).get(sub_data.billing_cycle, 0.0)
    if amount == 0.0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid plan or billing cycle"
        )
    
    # Calculate period
    now = datetime.utcnow()
    if sub_data.billing_cycle == "annual":
        period_end = now + timedelta(days=365)
    else:
        period_end = now + timedelta(days=30)
    
    subscription = Subscription(
        organization_id=sub_data.organization_id,
        user_id=current_user["user_id"],
        plan=sub_data.plan,
        billing_cycle=sub_data.billing_cycle,
        amount=amount,
        current_period_start=now,
        current_period_end=period_end,
        payment_method_id=sub_data.payment_method_id,
        status="active"
    )
    
    db.add(subscription)
    
    # Update organization plan
    org.plan = sub_data.plan
    
    await db.commit()
    await db.refresh(subscription)
    
    return {
        "message": "Subscription created",
        "subscription_id": subscription.id,
        "plan": subscription.plan,
        "amount": subscription.amount,
        "period_end": subscription.current_period_end.isoformat()
    }


@router.get("/subscriptions/{org_id}")
async def get_subscription(
    org_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get subscription for organization"""
    result = await db.execute(
        select(Subscription).where(
            Subscription.organization_id == org_id
        )
    )
    subscription = result.scalar_one_or_none()
    
    if not subscription:
        return {"plan": "free", "status": "active"}
    
    return {
        "plan": subscription.plan,
        "status": subscription.status,
        "amount": subscription.amount,
        "billing_cycle": subscription.billing_cycle,
        "current_period_end": subscription.current_period_end.isoformat(),
        "cancel_at_period_end": subscription.cancel_at_period_end
    }


@router.get("/invoices/{org_id}")
async def list_invoices(
    org_id: int,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List invoices for organization"""
    result = await db.execute(
        select(Invoice).where(
            Invoice.organization_id == org_id
        ).order_by(Invoice.created_at.desc()).offset(skip).limit(limit)
    )
    invoices = result.scalars().all()
    
    return [
        {
            "id": inv.id,
            "invoice_number": inv.invoice_number,
            "amount": inv.amount,
            "total": inv.total,
            "status": inv.status,
            "due_date": inv.due_date.isoformat() if inv.due_date else None,
            "created_at": inv.created_at.isoformat()
        }
        for inv in invoices
    ]


@router.get("/usage/{org_id}")
async def get_usage(
    org_id: int,
    days: int = 30,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get usage statistics"""
    since = datetime.utcnow() - timedelta(days=days)
    
    result = await db.execute(
        select(UsageRecord).where(
            UsageRecord.organization_id == org_id,
            UsageRecord.period_start >= since
        )
    )
    records = result.scalars().all()
    
    # Aggregate by metric
    usage_by_metric = {}
    for record in records:
        if record.metric not in usage_by_metric:
            usage_by_metric[record.metric] = {
                "total": 0,
                "cost": 0.0
            }
        usage_by_metric[record.metric]["total"] += record.quantity
        usage_by_metric[record.metric]["cost"] += record.quantity * record.unit_price
    
    return {
        "period_days": days,
        "usage": usage_by_metric,
        "total_cost": sum(m["cost"] for m in usage_by_metric.values())
    }

