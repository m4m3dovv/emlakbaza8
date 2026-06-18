from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func, or_
from datetime import datetime
import uuid

from models.property import Property, PropertyType, PropertyStatus
from models.property_photo import PropertyPhoto
from models.owner import Owner
from models.user import User
from utils.calculations import calculate_per_m2, calculate_per_sot
from utils.duplicate import generate_duplicate_hash

class PropertyService:
    @staticmethod
    async def create_property(db: AsyncSession, data: dict, user_id: int) -> Property:
        # Calculate values
        qiymet = data.get("qiymet")
        umumi_sahe = data.get("umumi_sahe")
        sot_sahe = data.get("sot_sahe")
        
        qiymet_per_m2 = calculate_per_m2(qiymet, umumi_sahe)
        qiymet_per_sot = calculate_per_sot(qiymet, sot_sahe)
        
        # Generate UUID
        prop_uuid = str(uuid.uuid4())
        
        # Duplicate hash
        phone = data.get("owner_primary_phone", "")
        address = data.get("unvan", "")
        area = umumi_sahe or sot_sahe
        dup_hash = generate_duplicate_hash(phone, address, area)
        
        # Create owner if not exists
        owner = await PropertyService.get_or_create_owner(db, data)
        
        # Get user
        user = await db.get(User, user_id)
        
        prop = Property(
            uuid=prop_uuid,
            user_id=user_id,
            owner_id=owner.id,
            property_type=data.get("property_type"),
            rayon=data.get("rayon"),
            qesebe=data.get("qesebe"),
            unvan=data.get("unvan"),
            otaq_sayi=data.get("otaq_sayi"),
            umumi_sahe=umumi_sahe,
            sot_sahe=sot_sahe,
            hektar_sahe=data.get("hektar_sahe"),
            qiymet=qiymet,
            qiymet_per_m2=qiymet_per_m2,
            qiymet_per_sot=qiymet_per_sot,
            kompleks_adi=data.get("kompleks_adi"),
            mertbe=data.get("mertbe"),
            bina_mertbe=data.get("bina_mertbe"),
            temir_veziyyeti=data.get("temir_veziyyeti"),
            lift=data.get("lift", False),
            kupca=data.get("kupca", False),
            ipotek=data.get("ipotek", False),
            torpaq_sahe=data.get("torpaq_sahe"),
            mertbe_sayi=data.get("mertbe_sayi"),
            sened_novu=data.get("sened_novu"),
            obyekt_novu=data.get("obyekt_novu"),
            teyinat=data.get("teyinat"),
            qeyd=data.get("qeyd"),
            video_url=data.get("video_url"),
            status=PropertyStatus.SATILIR,
            added_by_name=user.full_name if user else None,
            duplicate_hash=dup_hash
        )
        
        db.add(prop)
        await db.commit()
        await db.refresh(prop)
        
        return prop

    @staticmethod
    async def get_or_create_owner(db: AsyncSession, data: dict) -> Owner:
        primary_phone = data.get("owner_primary_phone")
        if not primary_phone:
            # Fallback - create minimal owner
            owner = Owner(
                full_name=data.get("owner_full_name", "Naməlum"),
                primary_phone="0000000000"
            )
            db.add(owner)
            await db.commit()
            await db.refresh(owner)
            return owner
        
        # Search by phone
        result = await db.execute(
            select(Owner).where(Owner.primary_phone == primary_phone)
        )
        owner = result.scalars().first()
        
        if not owner:
            owner = Owner(
                full_name=data.get("owner_full_name", "Naməlum"),
                primary_phone=primary_phone,
                secondary_phone=data.get("owner_secondary_phone"),
                whatsapp=data.get("owner_whatsapp"),
                notes=data.get("owner_notes")
            )
            db.add(owner)
            await db.commit()
            await db.refresh(owner)
        
        return owner

    @staticmethod
    async def get_property_by_id(db: AsyncSession, prop_id: int) -> Optional[Property]:
        result = await db.execute(
            select(Property).where(Property.id == prop_id)
        )
        return result.scalars().first()

    @staticmethod
    async def update_property(db: AsyncSession, prop_id: int, data: dict) -> Optional[Property]:
        prop = await PropertyService.get_property_by_id(db, prop_id)
        if not prop:
            return None
        
        for key, value in data.items():
            if hasattr(prop, key):
                setattr(prop, key, value)
        
        # Recalculate
        if "qiymet" in data or "umumi_sahe" in data:
            prop.qiymet_per_m2 = calculate_per_m2(prop.qiymet, prop.umumi_sahe)
        
        if "qiymet" in data or "sot_sahe" in data:
            prop.qiymet_per_sot = calculate_per_sot(prop.qiymet, prop.sot_sahe)
        
        prop.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(prop)
        return prop

    @staticmethod
    async def set_status(db: AsyncSession, prop_id: int, status: PropertyStatus):
        prop = await PropertyService.get_property_by_id(db, prop_id)
        if prop:
            prop.status = status
            if status == PropertyStatus.SATILIB:
                prop.sold_at = datetime.utcnow()
            await db.commit()
            return True
        return False

    @staticmethod
    async def add_photos(db: AsyncSession, prop_id: int, photos: List[dict]):
        """photos = [{"file_path": ..., "file_id": ...}]"""
        for idx, photo in enumerate(photos):
            photo_obj = PropertyPhoto(
                property_id=prop_id,
                file_path=photo.get("file_path"),
                file_id=photo.get("file_id"),
                order=idx
            )
            db.add(photo_obj)
        await db.commit()

    @staticmethod
    async def check_duplicate(db: AsyncSession, phone: str, unvan: str, sahe: Optional[float]) -> bool:
        dup_hash = generate_duplicate_hash(phone, unvan, sahe)
        result = await db.execute(
            select(Property.id).where(Property.duplicate_hash == dup_hash)
        )
        return result.scalars().first() is not None

    @staticmethod
    async def get_properties_by_user(db: AsyncSession, user_id: int, status: Optional[PropertyStatus] = None) -> List[Property]:
        query = select(Property).where(Property.user_id == user_id)
        if status:
            query = query.where(Property.status == status)
        result = await db.execute(query.order_by(Property.created_at.desc()))
        return result.scalars().all()

    @staticmethod
    async def delete_property(db: AsyncSession, prop_id: int):
        prop = await PropertyService.get_property_by_id(db, prop_id)
        if prop:
            await db.delete(prop)
            await db.commit()
            return True
        return False
