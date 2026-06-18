# 🏠 Makler CRM - Peşəkar Əmlak Baza Sistemi (2026)

**Azərbaycan dilində tam işləyən Telegram Bot + PostgreSQL + Admin Panel**

Sistem yalnız maklerlər və əmlak şirkətləri üçün nəzərdə tutulub.

## ✅ Tamamlanmış Funksiyalar

- PIN ilə qeydiyyat və giriş (5 səhv → 30 dəqiqə blok)
- 5 növ əmlak əlavə etmə (Bina, Həyət, Torpaq, Obyekt, Villa)
- Avtomatik 1m² / 1sot qiyməti hesablama
- Ağıllı axtarış ("Yasamal 3 otaq 120000")
- Telefon nömrəsi ilə sürətli axtarış
- Sahiblər bazası + əmlak əlaqəsi
- Duplikat yoxlaması
- Status idarəsi (Satılır / Satılıb / İcarə)
- Seçilmişlər
- Statistikalar
- FastAPI Admin Panel (SQLAdmin)
- Docker + Docker Compose

## 📦 Texnologiyalar

- Python 3.12
- Aiogram 3.x (Telegram)
- PostgreSQL + SQLAlchemy + Alembic
- Redis (FSM)
- FastAPI + SQLAdmin
- Docker

## 🚀 Quraşdırma

1. `.env` yaradın:
```bash
cp .env.example .env
```

2. `BOT_TOKEN` daxil edin.

3. Docker ilə işə salın:
```bash
docker compose up --build -d
```

4. Admin panel: `http://localhost:8000` (admin / admin123)

## 📥 ZIP Fayl

Layihə tam hazırdır. ZIP faylı: `makler_crm_project.zip`

## 📁 Əsas Fayllar

- `Dockerfile` + `docker-compose.yml`
- `bot/main.py`
- `admin/main.py`
- `models/`, `services/`, `utils/`

Sistem real istifadəyə hazırdır.
