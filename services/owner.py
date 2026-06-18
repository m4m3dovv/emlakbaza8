from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from models.owner import Owner
from models.property import Property

class OwnerService:
    @staticmethod
    async def get_or_create_owner(
        db: AsyncSession, 
        full_name: str, 
        primary_phone: str, 
        secondary_phone: Optional[str] = None,
        whatsapp: Optional[str] = None,
        notes: Optional[str] = None
    ) -> Owner:
        result = await db.execute(
            select(Owner).where(Owner.primary_phone == primary_phone)
        )
        owner = result.scalars().first()
        
        if owner:
            # Update if new info
            if full_name and full_name != owner.full_name:
                owner.full_name = full_name
            if secondary_phone:
                owner.secondary_phone = secondary_phone
            if whatsapp:
                owner.whatsapp = whatsapp
            if notes:
                owner.notes = notes
            await db.commit()
            await db.refresh(owner)
            return owner
        
        owner = Owner(
            full_name=full_name,
            primary_phone=primary_phone,
            secondary_phone=secondary_phone,
            whatsapp=whatsapp,
            notes=notes
        )
        db.add(owner)
        await db.commit()
        await db.refresh(owner)
        return owner

    @staticmethod
    async def get_owner_by_phone(db: AsyncSession, phone: str) -> Optional[Owner]:
        result = await db.execute(
            select(Owner).where(Owner.primary_phone == phone)
        )
        return result.scalars().first()

    @staticmethod
    async def get_all_owners(db: AsyncSession, limit: int = 50) -> List[Owner]:
        result = await db.execute(
            select(Owner).order_by(Owner.full_name).limit(limit)
        )
        return result.scalars().all()

    @staticmethod
    async def get_owner_properties_count(db: AsyncSession, owner_id: int) -> int:
        result = await db.execute(
            select(func.count(Property.id)).where(Property.owner_id == owner_id)
        )
        return result.scalar() or 0

    @staticmethod
    async def get_owner_last_property_date(db: AsyncSession, owner_id: int) -> Optional[str]:
        result = await db.execute(
            select(func.max(Property.created_at)).where(Property.owner_id == owner_id)
        )
        date = result.scalar()
        return date.strftime("%d.%m.%Y") if date else None

    @staticmethod
    async def search_owners(db: AsyncSession, query: str) -> List[Owner]:
        result = await db.execute(
            select(Owner).where(
                (Owner.full_name.ilike(f"%{query}%")) |
                (Owner.primary_phone.ilike(f"%{query}%"))
            ).order_by(Owner.full_name)
        )
        return result.scalars().all()
