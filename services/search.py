from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from models.property import Property, PropertyType, PropertyStatus
from models.owner import Owner
from models.user import User


class SearchService:
    @staticmethod
    async def smart_search(db: AsyncSession, query_text: str, user_id: Optional[int] = None) -> List[Property]:
        """Ağıllı axtarış: "Yasamal 3 otaq 120000", "Xırdalan həyət evi" kimi"""
        q = query_text.lower().strip()
        import re

        filters = []

        # Rayonlar
        rayonlar = ["yasamal", "nərimanov", "xırdalan", "abşeron", "binəqədi",
                    "sabunçu", "suraxanı", "xətai", "qaradağ", "pirallahı", "nizami", "neftçala"]
        for r in rayonlar:
            if r in q:
                filters.append(Property.rayon.ilike(f"%{r}%"))
                break

        # Otaq sayı
        otaq_match = re.search(r'(\d+)\s*(otaq|otaqlı)', q)
        if otaq_match:
            filters.append(Property.otaq_sayi == int(otaq_match.group(1)))

        # Qiymət
        price_match = re.search(r'(\d{4,8})', q)
        if price_match:
            price = int(price_match.group(1))
            filters.append(Property.qiymet >= price * 0.85)
            filters.append(Property.qiymet <= price * 1.15)

        # Əmlak növü
        if "həyət" in q or "ev" in q:
            filters.append(Property.property_type == PropertyType.HEYET_EVI)
        elif "torpaq" in q:
            filters.append(Property.property_type == PropertyType.TORPAQ)
        elif "obyekt" in q or "mağaza" in q or "ofis" in q:
            filters.append(Property.property_type == PropertyType.OBYEKT)
        elif "villa" in q:
            filters.append(Property.property_type == PropertyType.VILLA)
        elif "bina" in q or "mənzil" in q:
            filters.append(Property.property_type == PropertyType.BINAMANZIL)

        # Sahə m²
        sahe_match = re.search(r'(\d+)\s*(m²|m2|kv|sq)', q)
        if sahe_match:
            sahe = float(sahe_match.group(1))
            filters.append(Property.umumi_sahe.between(sahe * 0.8, sahe * 1.2))

        # Sahə sot
        sot_match = re.search(r'(\d+)\s*(sot)', q)
        if sot_match:
            sot = float(sot_match.group(1))
            filters.append(Property.sot_sahe.between(sot * 0.8, sot * 1.2))

        query = select(Property).where(Property.status == PropertyStatus.SATILIR)
        if filters:
            query = query.where(and_(*filters))
        if user_id:
            query = query.where(Property.user_id == user_id)

        query = query.order_by(Property.created_at.desc()).limit(30)
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def advanced_filter(
        db: AsyncSession,
        rayon: Optional[str] = None,
        qesebe: Optional[str] = None,
        otaq_min: Optional[int] = None,
        otaq_max: Optional[int] = None,
        sahe_min: Optional[float] = None,
        sahe_max: Optional[float] = None,
        sot_min: Optional[float] = None,
        sot_max: Optional[float] = None,
        qiymet_min: Optional[float] = None,
        qiymet_max: Optional[float] = None,
        kupca: Optional[bool] = None,
        temir: Optional[str] = None,
        sened_novu: Optional[str] = None,
        property_type: Optional[PropertyType] = None,
        status: Optional[PropertyStatus] = None,
        owner_name: Optional[str] = None,
        owner_phone: Optional[str] = None,
        user_name: Optional[str] = None,
        limit: int = 50
    ) -> List[Property]:
        conditions = []

        if rayon:
            conditions.append(Property.rayon.ilike(f"%{rayon}%"))
        if qesebe:
            conditions.append(Property.qesebe.ilike(f"%{qesebe}%"))
        if otaq_min is not None:
            conditions.append(Property.otaq_sayi >= otaq_min)
        if otaq_max is not None:
            conditions.append(Property.otaq_sayi <= otaq_max)
        if sahe_min is not None:
            conditions.append(Property.umumi_sahe >= sahe_min)
        if sahe_max is not None:
            conditions.append(Property.umumi_sahe <= sahe_max)
        if sot_min is not None:
            conditions.append(Property.sot_sahe >= sot_min)
        if sot_max is not None:
            conditions.append(Property.sot_sahe <= sot_max)
        if qiymet_min is not None:
            conditions.append(Property.qiymet >= qiymet_min)
        if qiymet_max is not None:
            conditions.append(Property.qiymet <= qiymet_max)
        if kupca is not None:
            conditions.append(Property.kupca == kupca)
        if temir:
            conditions.append(Property.temir_veziyyeti.ilike(f"%{temir}%"))
        if sened_novu:
            conditions.append(Property.sened_novu.ilike(f"%{sened_novu}%"))
        if property_type:
            conditions.append(Property.property_type == property_type)
        if status:
            conditions.append(Property.status == status)

        query = select(Property)

        if owner_name or owner_phone:
            query = query.join(Owner, Property.owner_id == Owner.id)
            if owner_name:
                conditions.append(Owner.full_name.ilike(f"%{owner_name}%"))
            if owner_phone:
                conditions.append(Owner.primary_phone.ilike(f"%{owner_phone}%"))

        if user_name:
            query = query.join(User, Property.user_id == User.id)
            conditions.append(User.full_name.ilike(f"%{user_name}%"))

        if conditions:
            query = query.where(and_(*conditions))

        query = query.order_by(Property.created_at.desc()).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def search_by_phone(db: AsyncSession, phone: str) -> List[Property]:
        """Telefonla sahibin bütün əmlakları"""
        from services.owner import OwnerService
        owner = await OwnerService.get_owner_by_phone(db, phone)
        if not owner:
            return []
        result = await db.execute(
            select(Property).where(Property.owner_id == owner.id).order_by(Property.created_at.desc())
        )
        return result.scalars().all()
