from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardRemove, InlineKeyboardMarkup, InlineKeyboardButton

from bot.keyboards.main_menu import main_menu_keyboard
from database.connection import async_session
from services.property import PropertyService
from services.auth import AuthService
from utils.validators import format_phone
from models.property import PropertyType, PropertyStatus
import os

router = Router()

MEDIA_PATH = os.getenv("MEDIA_PATH", "/app/media")

class AddPropertyStates(StatesGroup):
    # Common
    type_selected = State()
    rayon = State()
    qesebe = State()
    unvan = State()
    qiymet = State()
    owner_name = State()
    owner_phone = State()
    owner_secondary = State()
    owner_whatsapp = State()
    owner_notes = State()
    photos = State()
    video = State()
    qeyd = State()
    
    # Bina
    kompleks = State()
    otaq = State()
    sahe = State()
    mertbe = State()
    bina_mertbe = State()
    temir = State()
    lift = State()
    kupca = State()
    ipotek = State()
    
    # Heyet
    ev_sahe = State()
    torpaq_sahe = State()
    mertbe_sayi = State()
    sened_novu = State()
    
    # Torpaq
    sot = State()
    hektar = State()
    teyinat = State()
    
    # Obyekt
    obyekt_novu = State()
    obyekt_sahe = State()

# Type selection from inline
@router.callback_query(F.data.startswith("add_"))
async def select_property_type(callback: CallbackQuery, state: FSMContext):
    data = callback.data.split("_")[1]
    types = {
        "bina": PropertyType.BINAMANZIL,
        "heyet": PropertyType.HEYET_EVI,
        "torpaq": PropertyType.TORPAQ,
        "obyekt": PropertyType.OBYEKT,
        "villa": PropertyType.VILLA
    }
    prop_type = types.get(data, PropertyType.BINAMANZIL)
    
    await state.update_data(property_type=prop_type)
    
    await callback.message.answer("📍 Rayonu daxil edin (məs: Yasamal, Xırdalan, Nərimanov):")
    await state.set_state(AddPropertyStates.rayon)
    await callback.answer()

@router.message(AddPropertyStates.rayon)
async def add_rayon(message: Message, state: FSMContext):
    await state.update_data(rayon=message.text.strip())
    await message.answer("🏘 Qəsəbəni daxil edin (məs: Qızıldaş, Yeni Günəşli) və ya '-' yazın:")
    await state.set_state(AddPropertyStates.qesebe)

@router.message(AddPropertyStates.qesebe)
async def add_qesebe(message: Message, state: FSMContext):
    qesebe = None if message.text.strip() == "-" else message.text.strip()
    await state.update_data(qesebe=qesebe)
    await message.answer("📍 Ünvanı daxil edin:")
    await state.set_state(AddPropertyStates.unvan)

@router.message(AddPropertyStates.unvan)
async def add_unvan(message: Message, state: FSMContext):
    await state.update_data(unvan=message.text.strip())
    data = await state.get_data()
    prop_type = data.get("property_type")
    
    if prop_type == PropertyType.BINAMANZIL:
        await message.answer("🏢 Kompleks adını daxil edin (və ya '-'):")
        await state.set_state(AddPropertyStates.kompleks)
    elif prop_type == PropertyType.HEYET_EVI or prop_type == PropertyType.VILLA:
        await message.answer("🛏 Otaq sayını daxil edin:")
        await state.set_state(AddPropertyStates.otaq)
    elif prop_type == PropertyType.TORPAQ:
        await message.answer("📐 Sahəni sot ilə daxil edin (məs: 12.5):")
        await state.set_state(AddPropertyStates.sot)
    else:  # OBYEKT
        await message.answer("🏬 Obyekt növünü daxil edin (mağaza, ofis, anbar və s.):")
        await state.set_state(AddPropertyStates.obyekt_novu)

# Bina specific
@router.message(AddPropertyStates.kompleks)
async def add_kompleks(message: Message, state: FSMContext):
    kompleks = None if message.text.strip() == "-" else message.text.strip()
    await state.update_data(kompleks_adi=kompleks)
    await message.answer("🛏 Otaq sayını daxil edin (məs: 2, 3, 4):")
    await state.set_state(AddPropertyStates.otaq)

@router.message(AddPropertyStates.otaq)
async def add_otaq(message: Message, state: FSMContext):
    try:
        otaq = int(message.text.strip())
    except:
        await message.answer("❌ Rəqəm daxil edin:")
        return
    await state.update_data(otaq_sayi=otaq)
    
    data = await state.get_data()
    if data["property_type"] == PropertyType.BINAMANZIL:
        await message.answer("📐 Ümumi sahəni m² ilə daxil edin (məs: 85):")
        await state.set_state(AddPropertyStates.sahe)
    else:
        await message.answer("📐 Evin sahəsini m² ilə daxil edin:")
        await state.set_state(AddPropertyStates.ev_sahe)

@router.message(AddPropertyStates.sahe)
async def add_sahe(message: Message, state: FSMContext):
    try:
        sahe = float(message.text.strip())
    except:
        await message.answer("❌ Rəqəm daxil edin:")
        return
    await state.update_data(umumi_sahe=sahe)
    await message.answer("🏢 Mərtəbəni daxil edin:")
    await state.set_state(AddPropertyStates.mertbe)

@router.message(AddPropertyStates.mertbe)
async def add_mertbe(message: Message, state: FSMContext):
    try:
        mertbe = int(message.text.strip())
    except:
        await message.answer("❌ Rəqəm daxil edin:")
        return
    await state.update_data(mertbe=mertbe)
    await message.answer("🏢 Binanın ümumi mərtəbə sayını daxil edin:")
    await state.set_state(AddPropertyStates.bina_mertbe)

@router.message(AddPropertyStates.bina_mertbe)
async def add_bina_mertbe(message: Message, state: FSMContext):
    try:
        b_mertbe = int(message.text.strip())
    except:
        await message.answer("❌ Rəqəm daxil edin:")
        return
    await state.update_data(bina_mertbe=b_mertbe)
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Var", callback_data="lift_yes")],
        [InlineKeyboardButton(text="❌ Yoxdur", callback_data="lift_no")]
    ])
    await message.answer("🛗 Lift var?", reply_markup=kb)
    await state.set_state(AddPropertyStates.lift)

@router.callback_query(F.data.startswith("lift_"), AddPropertyStates.lift)
async def add_lift(callback: CallbackQuery, state: FSMContext):
    await state.update_data(lift=callback.data == "lift_yes")
    await callback.message.answer("🔧 Təmir vəziyyəti (yaxşı, orta, təmir tələb edir):")
    await state.set_state(AddPropertyStates.temir)
    await callback.answer()

# Common temir for apartments & houses
@router.message(AddPropertyStates.temir)
async def add_temir(message: Message, state: FSMContext):
    await state.update_data(temir_veziyyeti=message.text.strip())
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Var", callback_data="kupca_yes")],
        [InlineKeyboardButton(text="❌ Yoxdur", callback_data="kupca_no")]
    ])
    await message.answer("📜 Kupça var?", reply_markup=kb)
    await state.set_state(AddPropertyStates.kupca)

@router.callback_query(F.data.startswith("kupca_"), AddPropertyStates.kupca)
async def add_kupca(callback: CallbackQuery, state: FSMContext):
    await state.update_data(kupca=callback.data == "kupca_yes")
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Var", callback_data="ipotek_yes")],
        [InlineKeyboardButton(text="❌ Yoxdur", callback_data="ipotek_no")]
    ])
    await callback.message.answer("💳 İpoteka mümkündür?", reply_markup=kb)
    await state.set_state(AddPropertyStates.ipotek)
    await callback.answer()

@router.callback_query(F.data.startswith("ipotek_"), AddPropertyStates.ipotek)
async def add_ipotek(callback: CallbackQuery, state: FSMContext):
    await state.update_data(ipotek=callback.data == "ipotek_yes")
    await callback.message.answer("💰 Qiyməti daxil edin (AZN):")
    await state.set_state(AddPropertyStates.qiymet)
    await callback.answer()

# HEYET / VILLA
@router.message(AddPropertyStates.ev_sahe)
async def add_ev_sahe(message: Message, state: FSMContext):
    try:
        sahe = float(message.text.strip())
    except:
        await message.answer("❌ Rəqəm daxil edin:")
        return
    await state.update_data(umumi_sahe=sahe)
    await message.answer("🌍 Torpaq sahəsini m² ilə daxil edin (məs: 400):")
    await state.set_state(AddPropertyStates.torpaq_sahe)

@router.message(AddPropertyStates.torpaq_sahe)
async def add_torpaq_sahe(message: Message, state: FSMContext):
    try:
        sahe = float(message.text.strip())
    except:
        await message.answer("❌ Rəqəm daxil edin:")
        return
    await state.update_data(torpaq_sahe=sahe)
    await message.answer("🏠 Mərtəbə sayını daxil edin:")
    await state.set_state(AddPropertyStates.mertbe_sayi)

@router.message(AddPropertyStates.mertbe_sayi)
async def add_mertbe_sayi(message: Message, state: FSMContext):
    try:
        m = int(message.text.strip())
    except:
        await message.answer("❌ Rəqəm daxil edin:")
        return
    await state.update_data(mertbe_sayi=m)
    await message.answer("📜 Sənəd növünü daxil edin (Kupça, Çıxarış, və s.):")
    await state.set_state(AddPropertyStates.sened_novu)

# TORPAQ
@router.message(AddPropertyStates.sot)
async def add_sot(message: Message, state: FSMContext):
    try:
        sot = float(message.text.strip())
    except:
        await message.answer("❌ Rəqəm daxil edin:")
        return
    await state.update_data(sot_sahe=sot)
    await message.answer("📐 Hektar ilə də göstərin (məs: 0.12) və ya '-' :")
    await state.set_state(AddPropertyStates.hektar)

@router.message(AddPropertyStates.hektar)
async def add_hektar(message: Message, state: FSMContext):
    if message.text.strip() == "-":
        hektar = None
    else:
        try:
            hektar = float(message.text.strip())
        except:
            await message.answer("❌ Rəqəm və ya '-' daxil edin:")
            return
    await state.update_data(hektar_sahe=hektar)
    await message.answer("📜 Təyinatı daxil edin (Yaşayış, Kənd təsərrüfatı, və s.):")
    await state.set_state(AddPropertyStates.teyinat)

@router.message(AddPropertyStates.teyinat)
async def add_teyinat(message: Message, state: FSMContext):
    await state.update_data(teyinat=message.text.strip())
    await message.answer("📜 Sənəd növünü daxil edin (Mülkiyyət, İcarə, və s.):")
    await state.set_state(AddPropertyStates.sened_novu)

# OBYEKT
@router.message(AddPropertyStates.obyekt_novu)
async def add_obyekt_novu(message: Message, state: FSMContext):
    await state.update_data(obyekt_novu=message.text.strip())
    await message.answer("📐 Sahəni m² ilə daxil edin:")
    await state.set_state(AddPropertyStates.obyekt_sahe)

@router.message(AddPropertyStates.obyekt_sahe)
async def add_obyekt_sahe(message: Message, state: FSMContext):
    try:
        sahe = float(message.text.strip())
    except:
        await message.answer("❌ Rəqəm daxil edin:")
        return
    await state.update_data(umumi_sahe=sahe)
    await message.answer("📜 Təyinatı daxil edin:")
    await state.set_state(AddPropertyStates.teyinat)

# Common after location
@router.message(AddPropertyStates.sened_novu)
async def add_sened(message: Message, state: FSMContext):
    await state.update_data(sened_novu=message.text.strip())
    await message.answer("💰 Qiyməti daxil edin (AZN):")
    await state.set_state(AddPropertyStates.qiymet)

@router.message(AddPropertyStates.qiymet)
async def add_qiymet(message: Message, state: FSMContext):
    try:
        qiymet = float(message.text.strip())
    except:
        await message.answer("❌ Rəqəm daxil edin:")
        return
    await state.update_data(qiymet=qiymet)
    
    await message.answer("👤 Sahibin ad və soyadını daxil edin:")
    await state.set_state(AddPropertyStates.owner_name)

@router.message(AddPropertyStates.owner_name)
async def add_owner_name(message: Message, state: FSMContext):
    await state.update_data(owner_full_name=message.text.strip())
    await message.answer("📱 Sahibin əsas telefon nömrəsini daxil edin:")
    await state.set_state(AddPropertyStates.owner_phone)

@router.message(AddPropertyStates.owner_phone)
async def add_owner_phone(message: Message, state: FSMContext):
    phone = message.text.strip()
    if not phone or len(phone) < 7:
        await message.answer("❌ Telefon nömrəsi düzgün deyil:")
        return
    
    formatted = format_phone(phone)
    await state.update_data(owner_primary_phone=formatted)
    await message.answer("📱 Əlavə telefon (və ya '-'):")
    await state.set_state(AddPropertyStates.owner_secondary)

@router.message(AddPropertyStates.owner_secondary)
async def add_owner_sec(message: Message, state: FSMContext):
    phone = message.text.strip()
    sec_phone = None if phone == "-" else format_phone(phone)
    await state.update_data(owner_secondary_phone=sec_phone)
    await message.answer("📲 WhatsApp nömrəsi (və ya '-'):")
    await state.set_state(AddPropertyStates.owner_whatsapp)

@router.message(AddPropertyStates.owner_whatsapp)
async def add_owner_wa(message: Message, state: FSMContext):
    phone = message.text.strip()
    wa = None if phone == "-" else format_phone(phone)
    await state.update_data(owner_whatsapp=wa)
    await message.answer("📝 Sahib haqqında qeyd (və ya '-'):")
    await state.set_state(AddPropertyStates.owner_notes)

@router.message(AddPropertyStates.owner_notes)
async def add_owner_notes(message: Message, state: FSMContext):
    notes = None if message.text.strip() == "-" else message.text.strip()
    await state.update_data(owner_notes=notes)
    await message.answer(
        "📸 Əmlak şəkillərini göndərin (maks 10 ədəd).\n"
        "Bitirdikdə 'Bitir' yazın."
    )
    await state.update_data(photos=[])
    await state.set_state(AddPropertyStates.photos)

# Photos
@router.message(AddPropertyStates.photos, F.photo)
async def add_photo(message: Message, state: FSMContext):
    data = await state.get_data()
    photos = data.get("photos", [])
    
    if len(photos) >= 10:
        await message.answer("⚠️ Maksimum 10 şəkil əlavə oluna bilər. 'Bitir' yazın.")
        return
    
    photo = message.photo[-1]
    file_id = photo.file_id
    
    # Save file
    file_path = os.path.join(MEDIA_PATH, "photos", f"{message.from_user.id}_{len(photos)}.jpg")
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    await message.bot.download(photo, destination=file_path)
    
    photos.append({
        "file_id": file_id,
        "file_path": file_path
    })
    
    await state.update_data(photos=photos)
    await message.answer(f"✅ Şəkil əlavə edildi ({len(photos)}/10). Başqa şəkil göndərin və ya 'Bitir' yazın.")

@router.message(AddPropertyStates.photos, F.text == "Bitir")
async def finish_photos(message: Message, state: FSMContext):
    await message.answer("🎥 Video URL-i daxil edin (və ya '-'):")
    await state.set_state(AddPropertyStates.video)

@router.message(AddPropertyStates.video)
async def add_video(message: Message, state: FSMContext):
    video = None if message.text.strip() == "-" else message.text.strip()
    await state.update_data(video_url=video)
    await message.answer("📝 Əlavə qeyd (və ya '-'):")
    await state.set_state(AddPropertyStates.qeyd)

@router.message(AddPropertyStates.qeyd)
async def add_qeyd(message: Message, state: FSMContext):
    qeyd = None if message.text.strip() == "-" else message.text.strip()
    await state.update_data(qeyd=qeyd)
    
    data = await state.get_data()
    
    # Duplicate check
    async with async_session() as db:
        is_dup = await PropertyService.check_duplicate(
            db,
            data.get("owner_primary_phone"),
            data.get("unvan"),
            data.get("umumi_sahe") or data.get("sot_sahe")
        )
        
        if is_dup:
            await message.answer("⚠️ Bu əmlak artıq bazada mövcuddur. (Eyni sahib, ünvan, sahə)")
            await state.clear()
            return
        
        try:
            prop = await PropertyService.create_property(db, data, message.from_user.id)
            
            # Add photos
            if data.get("photos"):
                await PropertyService.add_photos(db, prop.id, data["photos"])
            
            # Format response
            text = f"✅ Əmlak uğurla əlavə edildi!\n\n"
            text += f"🔖 ID: #{prop.id}\n"
            text += f"🏠 Növ: {prop.property_type.value}\n"
            text += f"📍 {prop.rayon} • {prop.unvan}\n"
            text += f"💰 Qiymət: {prop.qiymet:,.0f} AZN\n"
            
            if prop.qiymet_per_m2:
                text += f"📊 1m²: {prop.qiymet_per_m2:,.0f} AZN\n"
            if prop.qiymet_per_sot:
                text += f"📊 1sot: {prop.qiymet_per_sot:,.0f} AZN\n"
            
            await message.answer(text, reply_markup=main_menu_keyboard())
            await state.clear()
            
        except Exception as e:
            await message.answer(f"❌ Xəta: {str(e)}")
            await state.clear()
