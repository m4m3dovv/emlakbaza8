import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.middleware.sessions import SessionMiddleware

from database.connection import async_session, get_engine
from models.user import User, UserRole
from models.property import Property, PropertyType, PropertyStatus
from models.owner import Owner
from models.property_photo import PropertyPhoto
from models.favorite import Favorite

from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend


class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        if form.get("username") == "admin" and \
           form.get("password") == os.getenv("ADMIN_PASSWORD", "admin123"):
            request.session.update({"token": "admin"})
            return True
        return False

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        return bool(request.session.get("token"))


app = FastAPI(title="Makler CRM Admin Panel", docs_url=None, redoc_url=None)

# Session middleware required for sqladmin auth
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY", "changeme_secret"))

# Static files (only mount if directory exists)
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

templates_dir = os.path.join(os.path.dirname(__file__), "templates")
templates = Jinja2Templates(directory=templates_dir)


async def get_db():
    async with async_session() as session:
        yield session


# SQLAdmin setup
authentication_backend = AdminAuth(secret_key=os.getenv("SECRET_KEY", "changeme_secret"))
admin = Admin(app, get_engine(), authentication_backend=authentication_backend)


class UserAdmin(ModelView, model=User):
    name = "İstifadəçilər"
    name_plural = "İstifadəçilər"
    column_list = [User.id, User.full_name, User.phone, User.company, User.role, User.is_active, User.created_at]
    column_searchable_list = [User.full_name, User.phone]
    column_sortable_list = [User.id, User.created_at]
    form_columns = ["full_name", "phone", "company", "role", "is_active"]
    page_size = 25


class OwnerAdmin(ModelView, model=Owner):
    name = "Sahiblər"
    name_plural = "Sahiblər"
    column_list = [Owner.id, Owner.full_name, Owner.primary_phone, Owner.whatsapp, Owner.created_at]
    column_searchable_list = [Owner.full_name, Owner.primary_phone]
    form_columns = ["full_name", "primary_phone", "secondary_phone", "whatsapp", "notes"]
    page_size = 30


class PropertyAdmin(ModelView, model=Property):
    name = "Əmlaklar"
    name_plural = "Əmlaklar"
    column_list = [Property.id, Property.property_type, Property.rayon, Property.unvan,
                   Property.qiymet, Property.status, Property.created_at]
    column_searchable_list = [Property.rayon, Property.unvan, Property.qeyd]
    column_sortable_list = [Property.id, Property.qiymet, Property.created_at]
    form_columns = ["property_type", "rayon", "qesebe", "unvan", "otaq_sayi",
                    "umumi_sahe", "sot_sahe", "qiymet", "status", "qeyd"]
    page_size = 25


class PropertyPhotoAdmin(ModelView, model=PropertyPhoto):
    name = "Şəkillər"
    name_plural = "Şəkillər"
    column_list = [PropertyPhoto.id, PropertyPhoto.property_id, PropertyPhoto.file_path]
    can_create = False


admin.add_view(UserAdmin)
admin.add_view(OwnerAdmin)
admin.add_view(PropertyAdmin)
admin.add_view(PropertyPhotoAdmin)


@app.get("/", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "title": "Makler CRM Admin Panel"
    })


@app.get("/health")
async def health():
    return {"status": "ok", "service": "admin"}
