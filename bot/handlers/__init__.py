from .start import router as start_router
from .registration import router as reg_router
from .menu import router as menu_router
from .property_add import router as add_router
from .search import router as search_router
from .owners import router as owners_router
from .profile import router as profile_router
from .stats import router as stats_router
from .favorites import router as fav_router

async def register_all_handlers(dp, bot):
    dp.include_router(start_router)
    dp.include_router(reg_router)
    dp.include_router(menu_router)
    dp.include_router(add_router)
    dp.include_router(search_router)
    dp.include_router(owners_router)
    dp.include_router(profile_router)
    dp.include_router(stats_router)
    dp.include_router(fav_router)
    print("✅ Bütün handler-lər qeydə alındı")
