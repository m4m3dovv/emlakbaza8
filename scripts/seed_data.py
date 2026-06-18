#!/usr/bin/env python3
"""
Test məlumatları əlavə etmək üçün script.
İstifadə: python scripts/seed_data.py
"""
import asyncio
import os
import uuid
from datetime import datetime
from passlib.context import CryptContext
from sqlalchemy import select

from database.connection import async_session, init_db
from models.user import User, UserRole
from models.owner import Owner
from models.property import Property, PropertyType, PropertyStatus
from utils.calculations import calculate_per_m2, calculate_per_sot

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def seed():
    await init_db()

    async with async_session() as db:
        # ── Super Admin ────────────────────────────────────────────────
        result = await db.execute(select(User).where(User.phone == "+994501234567"))
        if not result.scalar_one_or_none():
            admin = User(
                telegram_id=999999999,
                full_name="Super Admin",
                phone="+994501234567",
                company="Makler Pro",
                pin_hash=pwd_context.hash("123456"),
                role=UserRole.SUPER_ADMIN,
                is_active=True
            )
            db.add(admin)
            await db.flush()
            print("✅ Super Admin yaradıldı (PIN: 123456)")
        else:
            print("ℹ️  Super Admin artıq mövcuddur")

        # ── Makler ────────────────────────────────────────────────────
        result = await db.execute(select(User).where(User.phone == "+994502223344"))
        if not result.scalar_one_or_none():
            makler = User(
                telegram_id=123456789,
                full_name="Elnur Məmmədov",
                phone="+994502223344",
                company="Əmlak Evi",
                pin_hash=pwd_context.hash("1122"),
                role=UserRole.MAKLER,
                is_active=True
            )
            db.add(makler)
            await db.flush()
            print("✅ Test Makler yaradıldı (PIN: 1122)")
        else:
            result = await db.execute(select(User).where(User.phone == "+994502223344"))
            makler = result.scalar_one()

        # ── Sahiblər ──────────────────────────────────────────────────
        owners_data = [
            {"full_name": "Rəşad Əliyev",   "primary_phone": "+994501112233", "whatsapp": "+994501112233"},
            {"full_name": "Aynur Həsənova",  "primary_phone": "+994551234567", "secondary_phone": "+994701234567"},
            {"full_name": "Vüqar Qasımov",   "primary_phone": "+994771112233"},
        ]
        owners = []
        for od in owners_data:
            result = await db.execute(select(Owner).where(Owner.primary_phone == od["primary_phone"]))
            existing = result.scalar_one_or_none()
            if not existing:
                o = Owner(**od)
                db.add(o)
                await db.flush()
                owners.append(o)
            else:
                owners.append(existing)
        print(f"✅ {len(owners)} sahib hazırdır")

        # ── Əmlaklar ──────────────────────────────────────────────────
        props_data = [
            {
                "property_type": PropertyType.BINAMANZIL,
                "rayon": "Yasamal", "qesebe": "Qızıldaş",
                "unvan": "Həsən Əliyev küç. 45",
                "otaq_sayi": 3, "umumi_sahe": 98.0, "qiymet": 185000,
                "kompleks_adi": "Yasamal Residence",
                "mertbe": 7, "bina_mertbe": 16,
                "temir_veziyyeti": "Yaxşı",
                "lift": True, "kupca": True, "ipotek": True,
                "owner_idx": 0,
            },
            {
                "property_type": PropertyType.HEYET_EVI,
                "rayon": "Xırdalan",
                "unvan": "Əhməd Rəcəbov küç. 12",
                "otaq_sayi": 4, "umumi_sahe": 145.0, "torpaq_sahe": 450.0,
                "qiymet": 295000, "mertbe_sayi": 2,
                "sened_novu": "Kupça", "temir_veziyyeti": "Təmirli",
                "owner_idx": 1,
            },
            {
                "property_type": PropertyType.TORPAQ,
                "rayon": "Abşeron", "unvan": "Qızıldaş kəndi",
                "sot_sahe": 18.5, "qiymet": 82000,
                "teyinat": "Yaşayış", "sened_novu": "Mülkiyyət",
                "owner_idx": 2,
            },
            {
                "property_type": PropertyType.OBYEKT,
                "rayon": "Nərimanov", "unvan": "Təbriz küç. 88",
                "umumi_sahe": 65.0, "qiymet": 145000,
                "obyekt_novu": "Mağaza", "teyinat": "Ticarət",
                "owner_idx": 0,
            },
        ]

        for pd in props_data:
            owner_idx = pd.pop("owner_idx")
            owner = owners[owner_idx]
            umumi_sahe = pd.get("umumi_sahe")
            sot_sahe = pd.get("sot_sahe")
            qiymet = pd["qiymet"]

            p = Property(
                uuid=str(uuid.uuid4()),
                user_id=makler.id,
                owner_id=owner.id,
                status=PropertyStatus.SATILIR,
                added_by_name=makler.full_name,
                qiymet_per_m2=calculate_per_m2(qiymet, umumi_sahe),
                qiymet_per_sot=calculate_per_sot(qiymet, sot_sahe),
                **pd
            )
            db.add(p)

        await db.commit()
        print("✅ Test məlumatları uğurla əlavə edildi!")
        print("   Super Admin → PIN: 123456 | Makler → PIN: 1122")


if __name__ == "__main__":
    asyncio.run(seed())
