# api/routes/customers.py
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.models.customer import Customer

router = APIRouter()


@router.get("")
async def get_customers(
    cluster: str = Query(None),
    limit: int = Query(50),
    db: AsyncSession = Depends(get_db)
):
    query = select(Customer)
    if cluster:
        query = query.where(Customer.dna_cluster == cluster)
    query = query.limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/stats")
async def get_customer_stats(db: AsyncSession = Depends(get_db)):
    total = await db.scalar(select(func.count(Customer.id)))
    avg_spend = await db.scalar(select(func.avg(Customer.total_spend))) or 0
    
    # Count by cluster
    result = await db.execute(
        select(Customer.dna_cluster, func.count(Customer.id))
        .group_by(Customer.dna_cluster)
    )
    clusters = [{"cluster": row[0], "count": row[1]} for row in result.all()]
    
    return {
        "total": total,
        "avg_lifetime_value": round(avg_spend, 2),
        "clusters": clusters
    }
