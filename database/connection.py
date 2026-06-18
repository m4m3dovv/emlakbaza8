import os
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from sqlalchemy import text
from dotenv import load_dotenv

load_dotenv()


def _get_clean(key: str, default: str) -> str:
    val = os.getenv(key)
    if val is None:
        return default
    s = str(val).strip()
    if s == "" or s.lower() in ("none", "null", "undefined"):
        return default
    return s


def _build_database_url() -> str:
    full_url = os.getenv("DATABASE_URL", "").strip()
    if full_url and "://" in full_url and "None" not in full_url:
        if full_url.startswith("postgres://"):
            full_url = full_url.replace("postgres://", "postgresql+asyncpg://", 1)
        elif full_url.startswith("postgresql://") and "+asyncpg" not in full_url:
            full_url = full_url.replace("postgresql://", "postgresql+asyncpg://", 1)
        return full_url

    db_user     = _get_clean("DB_USER",     "makler")
    db_password = _get_clean("DB_PASSWORD", "makler123")
    db_host     = _get_clean("DB_HOST",     "postgres")
    db_name     = _get_clean("DB_NAME",     "makler_crm")
    port_raw    = _get_clean("DB_PORT",     "5432")

    try:
        db_port = str(int(port_raw))
    except (ValueError, TypeError):
        print(f"⚠️  DB_PORT etibarsızdır ('{port_raw}'). 5432 istifadə olunur.")
        db_port = "5432"

    return f"postgresql+asyncpg://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"


# ── Lazy singletons ────────────────────────────────────────────────────────────
_engine = None
_session_factory = None


def get_engine():
    global _engine
    if _engine is None:
        url = _build_database_url()
        host_part = url.split("@")[-1] if "@" in url else url
        print(f"🔌 DB bağlantısı: {host_part}")
        _engine = create_async_engine(
            url,
            echo=os.getenv("DEBUG", "false").lower() == "true",
            pool_pre_ping=True,
            pool_size=10,
            max_overflow=15,
        )
    return _engine


def get_session_factory() -> async_sessionmaker:
    global _session_factory
    if _session_factory is None:
        _session_factory = async_sessionmaker(
            get_engine(), class_=AsyncSession, expire_on_commit=False
        )
    return _session_factory


def async_session() -> AsyncSession:
    """
    Use as:  async with async_session() as session: ...
    Returns an AsyncSession context manager.
    """
    return get_session_factory()()


Base = declarative_base()


async def get_db():
    async with async_session() as session:
        yield session


async def init_db():
    from models import Base as ModelsBase
    async with get_engine().begin() as conn:
        await conn.run_sync(ModelsBase.metadata.create_all)
    print("✅ Baza cədvəlləri yaradıldı")


async def check_connection():
    async with async_session() as session:
        await session.execute(text("SELECT 1"))
    print("✅ PostgreSQL bağlantısı uğurlu")
    return True
