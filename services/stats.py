from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from models.property import Property, PropertyStatus
from models.user import User

class StatsService:
    @staticmethod
    async def get_user_stats(db: AsyncSession, user_id: int) -> dict:
        # Active
        active = await db.execute(
            select(func.count(Property.id)).where(
                Property.user_id == user_id,
                Property.status == PropertyStatus.SATILIR
            )
        )
        active_count = active.scalar() or 0
        
        # Sold
        sold = await db.execute(
            select(func.count(Property.id)).where(
                Property.user_id == user_id,
                Property.status == PropertyStatus.SATILIB
            )
        )
        sold_count = sold.scalar() or 0
        
        # Rented
        rented = await db.execute(
            select(func.count(Property.id)).where(
                Property.user_id == user_id,
                Property.status.in_([PropertyStatus.ICARE_VERILIR, PropertyStatus.ICARE_VERILIB])
            )
        )
        rented_count = rented.scalar() or 0
        
        # Total portfolio value (active only)
        value = await db.execute(
            select(func.sum(Property.qiymet)).where(
                Property.user_id == user_id,
                Property.status == PropertyStatus.SATILIR
            )
        )
        total_value = value.scalar() or 0
        
        return {
            "active": active_count,
            "sold": sold_count,
            "rented": rented_count,
            "total_value": total_value
        }

    @staticmethod
    async def get_global_stats(db: AsyncSession) -> dict:
        total_props = await db.execute(select(func.count(Property.id)))
        total = total_props.scalar() or 0
        
        active = await db.execute(
            select(func.count(Property.id)).where(Property.status == PropertyStatus.SATILIR)
        )
        
        return {
            "total": total,
            "active": active.scalar() or 0
        }
