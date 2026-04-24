import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

# --- КОНФИГ ---
API_TOKEN = "8660551361:AAFgMvkG7VAwXQdhTFxxZi_uNRAN7-hIRzg"
ADMIN_URL = "https://t.me/egeiiii"

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# --- БАЗА ДАННЫХ (ФИКС 200 РУБ + ПРЕДМЕТЫ ПО СКРИНАМ) ---
DATA_STORAGE = {
    "4": {
        "math": {"name": "Математика", "price": "200"},
        "ru": {"name": "Русский язык", "price": "200"}
    },
    "5": {
        "math": {"name": "Математика", "price": "200"},
        "ru": {"name": "Русский язык", "price": "200"},
        "vip": {"name": "VIP 5 класс", "price": "500"}
    },
    "6": {
        "math": {"name": "Математика", "price": "200"},
        "ru": {"name": "Русский язык", "price": "200"},
        "vip": {"name": "VIP 6 класс", "price": "500"}
    },
    "7": {
        "ab": {"name": "Алгебра база", "price": "200"},
        "ap": {"name": "Алгебра проф.", "price": "200"},
        "gb": {"name": "Геометрия база", "price": "200"},
        "gp": {"name": "Геометрия проф.", "price": "200"},
        "ru": {"name": "Русский", "price": "200"},
        "phys": {"name": "Физика проф.", "price": "200"},
        "bio": {"name": "Биология проф.", "price": "200"},
        "inf": {"name": "Информатика", "price": "200"},
        "vip": {"name": "VIP 7 класс", "price": "1000"}
    },
    "8": { # ПО СКРИНУ
        "ab": {"name": "Алгебра база", "price": "200"},
        "ap": {"name": "Алгебра проф.", "price": "200"},
        "gp": {"name": "Геометрия проф.", "price": "200"},
        "gb": {"name": "Геометрия база", "price": "200"},
        "ru": {"name": "Русский", "price": "200"},
        "vip": {"name": "VIP 8 класс", "price": "1100"}
    },
    "10": { # ПО СКРИНУ
        "ab": {"name": "Алгебра база", "price": "200"},
        "ap": {"name": "Алгебра проф.", "price": "200"},
        "gb": {"name": "Геометрия база", "price": "200"},
        "gp": {"name": "Геометрия проф.", "price": "200"},
        "ru": {"name": "Русский", "price": "200"},
        "vip": {"name": "VIP 10 класс", "price": "1200"}
    }
}

# --- КНОПКИ ---
def main_kb():
    kb = ReplyKeyboardBuilder()
    kb.row(types.KeyboardButton(text="🛒 Товары"))
    kb.row(types.KeyboardButton(text="📜 История"), types.KeyboardButton(text="💬 Отзывы"))
    return kb.as_markup(resize_keyboard=True)

def sections_kb():
    kb = InlineKeyboardBuilder()
    kb.row(types.InlineKeyboardButton(text="МЦКО", callback_data="sect_mcko"))
    kb.row(types.InlineKeyboardButton(text="ВПР", callback_data="sect_vpr"))
    return kb.as_markup()

def classes_kb(sect):
    kb = InlineKeyboardBuilder()
    for cl in DATA_STORAGE.keys():
        kb.add(types.InlineKeyboardButton(text=f"{cl} КЛАСС", callback_data=f"cl_{sect}_{cl}"))
    kb.adjust(2)
    kb.row(types.InlineKeyboardButton(text="👈 Назад", callback_data="back_to_sections"))
    return kb.as_markup()

def subjects_kb(sect, cl):
    kb = InlineKeyboardBuilder()
    data = DATA_STORAGE.get(cl, {})
    for code, info in data.items():
        if code == "vip": continue
        kb.add(types.InlineKeyboardButton(
            text=f"{info['name']} {cl} кл.", 
            callback_data=f"buy_{sect}_{cl}_{code}"
        ))
    kb.adjust(2)
    if "vip" in data:
        kb.row(types.InlineKeyboardButton(text=f"{data['vip']['name']}", callback_data=f"buy_{sect}_{cl}_vip"))
    kb.row(types.InlineKeyboardButton(text="👈 Назад", callback_data=f"sect_{sect}"))
    return kb.as_markup()

# --- ХЕНДЛЕРЫ ---
@dp.message(Command("start"))
async def start(m: types.Message):
    await m.answer("VSE SPISANO — лучший сервис с ответами 👋", reply_markup=main_kb())

@dp.message(F.text == "🛒 Товары")
async def products(m: types.Message):
    await m.answer("Выберите раздел:", reply_markup=sections_kb())

@dp.callback_query(F.data == "back_to_sections")
async def back_to_sections(call: types.CallbackQuery):
    await call.message.edit_text("Выберите раздел:", reply_markup=sections_kb())

@dp.callback_query(F.data.startswith("sect_"))
async def select_class(call: types.CallbackQuery):
    sect = call.data.split("_")[1]
    await call.message.edit_text("Выберите ваш класс:", reply_markup=classes_kb(sect))

@dp.callback_query(F.data.startswith("cl_"))
async def select_subject(call: types.CallbackQuery):
    _, sect, cl = call.data.split("_")
    await call.message.edit_text(f"Выберите предмет {cl} класса:", reply_markup=subjects_kb(sect, cl))

@dp.callback_query(F.data.startswith("buy_"))
async def buy_card(call: types.CallbackQuery):
    _, sect, cl, sub = call.data.split("_")
    item = DATA_STORAGE[cl][sub]
    
    text = (f"С {sect.upper()} мы сможем помочь!\n"
            f"Стоимость - всего {item['price']}₽ за нужный тебе предмет\n\n"
            f"Предмет: {item['name']}\nКласс: {cl}")

    kb = InlineKeyboardBuilder()
    kb.row(types.InlineKeyboardButton(text="💳 Купить", url=ADMIN_URL))
    kb.row(types.InlineKeyboardButton(text="👈 Назад", callback_data=f"cl_{sect}_{cl}"))
    await call.message.edit_text(text, reply_markup=kb.as_markup())

async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
