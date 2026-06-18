import os
import hashlib
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from passlib.context import CryptContext

from models.user import User, UserRole
from utils.validators import validate_phone, format_phone, validate_pin

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class AuthService:
    BLOCK_TIME_MINUTES = int(os.getenv("BLOCK_TIME_MINUTES", 30))
    MAX_ATTEMPTS = int(os.getenv("MAX_PIN_ATTEMPTS", 5))

    @staticmethod
    def hash_pin(pin: str) -> str:
        """PIN-i hash-lə"""
        return pwd_context.hash(pin)

    @staticmethod
    def verify_pin(plain_pin: str, hashed_pin: str) -> bool:
        return pwd_context.verify(plain_pin, hashed_pin)

    @staticmethod
    async def get_user_by_telegram_id(db: AsyncSession, telegram_id: int) -> Optional[User]:
        result = await db.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        return result.scalars().first()

    @staticmethod
    async def get_user_by_phone(db: AsyncSession, phone: str) -> Optional[User]:
        formatted = format_phone(phone)
        result = await db.execute(
            select(User).where(User.phone == formatted)
        )
        return result.scalars().first()

    @staticmethod
    async def register_user(
        db: AsyncSession, 
        telegram_id: int, 
        full_name: str, 
        phone: str, 
        pin: str,
        company: Optional[str] = None
    ) -> User:
        formatted_phone = format_phone(phone)
        pin_hash = AuthService.hash_pin(pin)
        
        user = User(
            telegram_id=telegram_id,
            full_name=full_name,
            phone=formatted_phone,
            company=company,
            pin_hash=pin_hash,
            role=UserRole.MAKLER,
            is_active=True,
            failed_attempts=0
        )
        
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def authenticate(
        db: AsyncSession, 
        telegram_id: int, 
        phone: str, 
        pin: str
    ) -> tuple[Optional[User], str]:
        """Giriş et. (user, message) qaytarır"""
        user = await AuthService.get_user_by_telegram_id(db, telegram_id)
        if not user:
            user = await AuthService.get_user_by_phone(db, phone)
            if not user:
                return None, "Hesab tapılmadı. Əvvəlcə qeydiyyatdan keçin."
        
        # Check block
        if user.is_blocked and user.block_until and user.block_until > datetime.utcnow():
            remaining = (user.block_until - datetime.utcnow()).seconds // 60
            return None, f"Hesab bloklanıb. {remaining} dəqiqə sonra yenidən cəhd edin."
        
        if not AuthService.verify_pin(pin, user.pin_hash):
            # Increment attempts
            user.failed_attempts += 1
            if user.failed_attempts >= AuthService.MAX_ATTEMPTS:
                user.is_blocked = True
                user.block_until = datetime.utcnow() + timedelta(minutes=AuthService.BLOCK_TIME_MINUTES)
                user.failed_attempts = 0
                await db.commit()
                return None, f"5 dəfə səhv PIN. Hesab {AuthService.BLOCK_TIME_MINUTES} dəqiqə bloklandı."
            await db.commit()
            return None, f"PIN səhvdir. Qalan cəhdlər: {AuthService.MAX_ATTEMPTS - user.failed_attempts}"
        
        # Success
        user.failed_attempts = 0
        user.is_blocked = False
        user.block_until = None
        user.last_login = datetime.utcnow()
        await db.commit()
        await db.refresh(user)
        return user, "Uğurla daxil oldunuz!"

    @staticmethod
    async def update_role(db: AsyncSession, user_id: int, new_role: UserRole):
        user = await db.get(User, user_id)
        if user:
            user.role = new_role
            await db.commit()
