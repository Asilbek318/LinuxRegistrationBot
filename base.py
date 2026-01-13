import logging
import json
import os
import asyncio
from datetime import datetime
from dotenv import load_dotenv

# .env faylni yuklash
load_dotenv()

from aiohttp import web
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# .env dan tokenlarni olish
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_ID = int(os.getenv("ADMIN_ID", "8103259596"))
REGISTRATION_CHAT_ID = int(os.getenv("REGISTRATION_CHAT_ID", "8103259596"))

# Tekshirish
if not BOT_TOKEN:
    print("=" * 50)
    print("❌ XATO: .env faylga BOT_TOKEN yozing!")
    print("=" * 50)
    exit(1)

PORT = int(os.getenv("PORT", 8080))

print(f"✅ Token: ...{BOT_TOKEN[-10:]}")
print(f"✅ Admin ID: {ADMIN_ID}")

# Bot
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# States
class Form(StatesGroup):
    phone = State()
    name = State()
    age = State()
    region = State()
    branch = State()
    course = State()

BRANCHES = {
    "xonqiz": "🏢 Linux Training Center (Xonqiz)",
    "texnopark": "🏢 Linux Training Center (Texnopark)"
}

COURSES = {
    "computer": "🖥️ Kompyuter savodxonligi",
    "python": "🐍 Python Backend",
    "javascript": "🌐 Javascript Frontend",
    "design": "🎨 Grafik dizayn",
    "robotics": "🤖 Robototexnika",
    "ai": "🧠 Sun'iy Intellekt",
    "flutter": "📱 Flutter Android",
    "cyber": "🔐 Kiber Xavfsizlik"
}

USERS_FILE = "users_data.json"

def load_data():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"users": []}

def save_data(data):
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# Keyboards
def phone_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Telefon yuborish", request_contact=True)],
                  [KeyboardButton(text="❌ Bekor qilish")]],
        resize_keyboard=True, one_time_keyboard=True)

def cancel_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Bekor qilish")]],
        resize_keyboard=True)

def region_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Farg'ona tumani")],
                  [KeyboardButton(text="Farg'ona shahri")],
                  [KeyboardButton(text="Oltiariq tumani")],
                  [KeyboardButton(text="Rishton tumani")],
                  [KeyboardButton(text="Toshloq tumani")],
                  [KeyboardButton(text="Boshqa hudud")],
                  [KeyboardButton(text="❌ Bekor qilish")]],
        resize_keyboard=True)

def branches_kb():
    kb = [[InlineKeyboardButton(text=name, callback_data=f"branch_{id}")] 
          for id, name in BRANCHES.items()]
    kb.append([InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

def courses_kb():
    items = list(COURSES.items())
    kb = []
    for i in range(0, len(items), 2):
        row = [InlineKeyboardButton(text=items[i][1], callback_data=f"course_{items[i][0]}")]
        if i+1 < len(items):
            row.append(InlineKeyboardButton(text=items[i+1][1], callback_data=f"course_{items[i+1][0]}"))
        kb.append(row)
    kb.append([InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

# Handlers
@dp.message(Command("start"))
async def cmd_start(msg: types.Message, state: FSMContext):
    await msg.answer(
        "👋 Assalomu alaykum!\n"
        "'Linux Training Center'ga xush kelibsiz!\n\n"
        "📱 Telefon raqamingizni yuboring:",
        reply_markup=phone_kb())
    await state.set_state(Form.phone)

@dp.message(Form.phone)
async def get_phone(msg: types.Message, state: FSMContext):
    if msg.text == "❌ Bekor qilish":
        await msg.answer("❌ Bekor qilindi", reply_markup=types.ReplyKeyboardRemove())
        await state.clear()
        return
    if not msg.contact:
        await msg.answer("📱 Tugmani bosing!", reply_markup=phone_kb())
        return
    phone = msg.contact.phone_number
    if not phone.startswith('+'):
        phone = '+' + phone
    await state.update_data(phone=phone)
    await msg.answer("✅ Qabul qilindi!\n\nIsmingiz va familiyangiz:", reply_markup=cancel_kb())
    await state.set_state(Form.name)

@dp.message(Form.name)
async def get_name(msg: types.Message, state: FSMContext):
    if msg.text == "❌ Bekor qilish":
        await msg.answer("❌ Bekor qilindi", reply_markup=types.ReplyKeyboardRemove())
        await state.clear()
        return
    if len(msg.text.strip()) < 3:
        await msg.answer("❌ To'liq ism kiriting!")
        return
    await state.update_data(name=msg.text.strip())
    await msg.answer("Yoshingiz:", reply_markup=cancel_kb())
    await state.set_state(Form.age)

@dp.message(Form.age)
async def get_age(msg: types.Message, state: FSMContext):
    if msg.text == "❌ Bekor qilish":
        await msg.answer("❌ Bekor qilindi", reply_markup=types.ReplyKeyboardRemove())
        await state.clear()
        return
    if not msg.text.strip().isdigit() or not 12 <= int(msg.text.strip()) <= 70:
        await msg.answer("❌ 12-70 orasida yosh kiriting!")
        return
    await state.update_data(age=msg.text.strip())
    await msg.answer("Hududingiz:", reply_markup=region_kb())
    await state.set_state(Form.region)

@dp.message(Form.region)
async def get_region(msg: types.Message, state: FSMContext):
    if msg.text == "❌ Bekor qilish":
        await msg.answer("❌ Bekor qilindi", reply_markup=types.ReplyKeyboardRemove())
        await state.clear()
        return
    await state.update_data(region=msg.text.strip())
    await msg.answer("Filialni tanlang:", reply_markup=branches_kb())
    await state.set_state(Form.branch)

@dp.callback_query(lambda c: c.data == "cancel")
async def cb_cancel(cb: types.CallbackQuery, state: FSMContext):
    await cb.message.edit_text("❌ Bekor qilindi")
    await state.clear()
    await cb.answer()

@dp.callback_query(lambda c: c.data.startswith("branch_"))
async def cb_branch(cb: types.CallbackQuery, state: FSMContext):
    branch = BRANCHES.get(cb.data.replace("branch_", ""), "Noma'lum")
    await state.update_data(branch=branch)
    await cb.message.edit_text(f"✅ {branch}\n\nKursni tanlang:", reply_markup=courses_kb())
    await state.set_state(Form.course)
    await cb.answer()

@dp.callback_query(lambda c: c.data.startswith("course_"))
async def cb_course(cb: types.CallbackQuery, state: FSMContext):
    course = COURSES.get(cb.data.replace("course_", ""), "Noma'lum")
    data = await state.get_data()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Save
    users = load_data()
    users["users"].append({
        "user_id": cb.from_user.id,
        "username": cb.from_user.username,
        "name": data.get("name"),
        "phone": data.get("phone"),
        "age": data.get("age"),
        "region": data.get("region"),
        "branch": data.get("branch"),
        "course": course,
        "date": now
    })
    save_data(users)
    
    # Notify admin
    text = (f"🎉 YANGI RO'YXAT!\n\n"
            f"👤 {data.get('name')}\n"
            f"📱 {data.get('phone')}\n"
            f"🎂 {data.get('age')} yosh\n"
            f"🏙️ {data.get('region')}\n"
            f"🏢 {data.get('branch')}\n"
            f"🎓 {course}\n"
            f"📅 {now}")
    try:
        await bot.send_message(REGISTRATION_CHAT_ID, text)
    except Exception as e:
        logger.error(f"Admin ga yuborishda xato: {e}")
    
    await cb.message.answer("🎊 Ro'yxatdan o'tdingiz!\n📞 Tez orada bog'lanamiz!", 
                            reply_markup=types.ReplyKeyboardRemove())
    await cb.answer()
    await state.clear()

@dp.message(Command("stats"))
async def cmd_stats(msg: types.Message):
    if msg.from_user.id != ADMIN_ID:
        return
    data = load_data()
    await msg.answer(f"📊 Jami: {len(data['users'])} ta")

@dp.message(Command("users"))
async def cmd_users(msg: types.Message):
    if msg.from_user.id != ADMIN_ID:
        return
    data = load_data()
    if not data["users"]:
        await msg.answer("📭 Bo'sh")
        return
    text = "\n".join([f"{i+1}. {u['name']} - {u['phone']}" for i, u in enumerate(data["users"][-10:])])
    await msg.answer(f"👥 Oxirgi 10:\n\n{text}")

@dp.message()
async def other(msg: types.Message):
    await msg.answer("❓ /start yuboring")

# ============ WEB SERVER (Railway uchun) ============
async def handle_health(request):
    return web.Response(text="OK")

async def handle_webhook(request):
    try:
        data = await request.json()
        update = types.Update(**data)
        await dp.feed_update(bot, update)
    except Exception as e:
        logger.error(f"Webhook error: {e}")
    return web.Response(text="OK")

def create_app():
    app = web.Application()
    app.router.add_get("/", handle_health)
    app.router.add_get("/health", handle_health)
    webhook_path = f"/webhook/{BOT_TOKEN}"
    app.router.add_post(webhook_path, handle_webhook)
    return app

async def run_webhook():
    """Railway uchun webhook rejimi"""
    webhook_url = os.getenv("RAILWAY_PUBLIC_DOMAIN")
    if not webhook_url.startswith("https://"):
        webhook_url = f"https://{webhook_url}"
    
    webhook_path = f"/webhook/{BOT_TOKEN}"
    full_url = f"{webhook_url}{webhook_path}"
    
    await bot.set_webhook(full_url, drop_pending_updates=True)
    print(f"✅ Webhook: {full_url}")
    
    app = create_app()
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    print(f"✅ Server port {PORT} da ishlayapti")
    
    # Cheksiz kutish
    await asyncio.Event().wait()

async def run_polling():
    """Lokal uchun polling rejimi"""
    print("🖥️ Polling rejimi ishga tushdi...")
    print("✅ Bot tayyor! Telegram'da /start yuboring")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

# ============ MAIN ============
if __name__ == "__main__":
    if not os.path.exists(USERS_FILE):
        save_data({"users": []})
    
    print("=" * 40)
    print("🤖 BOT ISHGA TUSHMOQDA...")
    print("=" * 40)
    
    if os.getenv("RAILWAY_PUBLIC_DOMAIN"):
        # Railway serverda
        print("🚀 Railway serverda ishlamoqda")
        asyncio.run(run_webhook())
    else:
        # Lokal kompyuterda
        print("🖥️ Lokal kompyuterda ishlamoqda")
        asyncio.run(run_polling())
