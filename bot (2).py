import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# Твой токен
API_TOKEN = "8660551361:AAFgMvkG7VAwXQdhTFxxZi_uNRAN7-hIRzg"

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

class BotStates(StatesGroup):
    waiting_for_promo = State()

# База покупок в памяти
PURCHASES = {} 

DATA = {
    "4": [("📊 Математика 4 кл.", "21.04.2026"), ("🇷🇺 Русский язык 4 кл.", "14.04.2026")],
    "5": [("📊 Математика 5 кл.", "16.04.2026"), ("🇷🇺 Русский язык 5 кл.", "23.04.2026")],
    "6": [("📊 Математика 6 кл.", "15.04.2026"), ("🇷🇺 Русский язык 6 кл.", "22.04.2026")],
    "7": [
        ("📈 Алгебра база 7 кл.", "20.04.2026"), ("📈 Алгебра проф. 7 кл.", "20.04.2026"),
        ("📐 Геометрия база 7 кл.", "23.04.2026"), ("📏 Геометрия проф. 7 кл.", "23.04.2026")
    ],
    "8": [
        ("📈 Алгебра база 8 кл.", "21.04.2026"), ("📈 Алгебра проф. 8 кл.", "21.04.2026"),
        ("📐 Геометрия база 8 кл.", "23.04.2026"), ("📏 Геометрия проф. 8 кл.", "23.04.2026")
    ],
    "10": [
        ("📈 Алгебра база 10 кл.", "21.04.2026"), ("📈 Алгебра проф. 10 кл.", "21.04.2026"),
        ("📐 Геометрия база 10 кл.", "24.04.2026"), ("📏 Геометрия проф. 10 кл.", "24.04.2026")
    ]
}

# --- КЛАВИАТУРЫ ---

def main_reply_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Товары"), KeyboardButton(text="🎓 Личный кабинет")],
            [KeyboardButton(text="🖋 Отзывы"), KeyboardButton(text="⁉️ Контакты/FAQ")]
        ],
        resize_keyboard=True
    )

def sections_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📚 МЦКО", callback_data="classes"), 
         InlineKeyboardButton(text="📝 ВПР", callback_data="classes")]
    ])

def class_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="4 класс", callback_data="cl_4"), InlineKeyboardButton(text="5 класс", callback_data="cl_5")],
        [InlineKeyboardButton(text="6 класс", callback_data="cl_6"), InlineKeyboardButton(text="7 класс", callback_data="cl_7")],
        [InlineKeyboardButton(text="8 класс", callback_data="cl_8"), InlineKeyboardButton(text="10 класс", callback_data="cl_10")],
        [InlineKeyboardButton(text="👈 Назад", callback_data="back_to_start")]
    ])

def subjects_menu(cl):
    subjects = DATA.get(cl, [])
    buttons = []
    row = []
    for sub_name, date in subjects:
        row.append(InlineKeyboardButton(text=sub_name, callback_data=f"info_{cl}_{sub_name}_{date}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row: buttons.append(row)
    if cl != "4":
        buttons.append([InlineKeyboardButton(text=f"💎 VIP {cl} класс", callback_data=f"info_{cl}_VIP_{cl}_Весь_период")])
    buttons.append([InlineKeyboardButton(text="👈 Назад", callback_data="classes")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# --- ХЕНДЛЕРЫ ---

@dp.message(Command("start"))
async def start(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "👋 Привет! Я бот для получения ответов на МЦКО и ВПР.\n"
        "Для выбора ответов используй меню ниже:", 
        reply_markup=main_reply_menu()
    )

@dp.message(F.text == "🎓 Личный кабинет")
async def show_profile(message: types.Message, state: FSMContext):
    await state.clear()
    user_id = message.from_user.id
    history = PURCHASES.get(user_id, [])
    text = (
        f"👤 **Личный кабинет:**\n\n"
        f"**Статус:** Активен\n"
        f"**Всего покупок:** {len(history)}\n"
        f"**Доступные бонусы:** Нет"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Применить промокод", callback_data="promo")],
        [InlineKeyboardButton(text="📖 История покупок", callback_data="history")]
    ])
    await message.answer(text, reply_markup=kb, parse_mode="Markdown")

@dp.message(BotStates.waiting_for_promo)
async def process_promo(message: types.Message, state: FSMContext):
    if message.text in ["📚 Товары", "🎓 Личный кабинет", "🖋 Отзывы", "⁉️ Контакты/FAQ"]:
        await state.clear()
        if message.text == "📚 Товары": await show_items(message)
        elif message.text == "🎓 Личный кабинет": await show_profile(message, state)
        elif message.text == "🖋 Отзывы": await show_reviews(message, state)
        elif message.text == "⁉️ Контакты/FAQ": await show_support(message, state)
        return

    if message.text in ["VSE_HAK_26", "FREEBONYS25"]:
        await message.answer(f"✅ Бонус активен!\nПромокод {message.text} применен.")
    else:
        await message.answer("Такого промокода не существует.")
    await state.clear()

@dp.message(F.text == "📚 Товары")
async def show_items(message: types.Message):
    await message.answer("📁 Выберите раздел:", reply_markup=sections_menu())

@dp.message(F.text == "🖋 Отзывы")
async def show_reviews(message: types.Message, state: FSMContext):
    await state.clear()
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="⭐ Посмотреть отзывы", url="https://t.me/vsespisalotz")]])
    await message.answer("Честные отзывы наших покупателей доступны по кнопке ниже:", reply_markup=kb)

@dp.message(F.text == "⁉️ Контакты/FAQ")
async def show_support(message: types.Message, state: FSMContext):
    await state.clear()
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="👨‍💻 Поддержка", url="https://t.me/daskssssk")]])
    await message.answer("Если возникли вопросы — пиши менеджеру:", reply_markup=kb)

@dp.callback_query()
async def callbacks(call: types.CallbackQuery, state: FSMContext):
    user_id = call.from_user.id
    if call.data == "back_to_start":
        await call.message.edit_text("📁 Выберите раздел:", reply_markup=sections_menu())
    elif call.data == "classes":
        await call.message.edit_text("Выберите ваш класс:", reply_markup=class_menu())
    elif call.data == "promo":
        await call.message.answer("Введите промокод")
        await state.set_state(BotStates.waiting_for_promo)
    elif call.data == "history":
        history = PURCHASES.get(user_id, [])
        if not history:
            await call.answer("У вас еще нет покупок", show_alert=True)
        else:
            text = "📜 **Ваша история покупок:**\n\n" + "\n".join([f"— {i}" for i in history])
            await call.message.answer(text, parse_mode="Markdown")
    elif call.data.startswith("cl_"):
        cl = call.data.split("_")[1]
        await call.message.edit_text("Ниже можете выбрать ваш предмет:", reply_markup=subjects_menu(cl))
    elif call.data.startswith("info_"):
        parts = call.data.split("_")
        cl, subject, date = parts[1], parts[2], parts[-1]
        clean = subject.replace("📊 ", "").replace("🇷🇺 ", "").replace("📈 ", "").replace("📐 ", "").replace("📏 ", "").replace("💎 ", "")
        text = f"✅ {clean}\n\n📅 Дата: {date}\n\n💰 Цена: 200 RUB\n\nДля покупки напишите менеджеру."
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="💳 Оплатить покупку", url="https://t.me/daskssssk")],
            [InlineKeyboardButton(text="👈 Назад", callback_data=f"cl_{cl}")]
        ])
        await call.message.edit_text(text, reply_markup=kb)
    await call.answer()

async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
