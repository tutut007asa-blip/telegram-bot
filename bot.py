import asyncio
import os
from datetime import datetime

import pandas as pd
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.storage.memory import MemoryStorage
from openpyxl import load_workbook

TOKEN = os.getenv("8456565674:AAHgE5AzQYy928YxdL0vQ2qgWco96dQ4Go8")
bot = Bot(token=TOKEN)
dp = Dispatcher()
@dp.message(Commands=["start"])
async def start(message:types.Message):
    await message.answer("Bot 24/7")
# 🔐 Adminlar ID si
ADMIN_IDS = [846882548]

EXCEL_FILE = "javoblar.xlsx"


# ===== FSM =====
class Form(StatesGroup):
    fullname = State()
    phone = State()
    address = State()
    grade = State()
    school = State()
    cert_series = State()   # 🔥 SERIYA
    cert_number = State()   # 🔥 RAQAM


# ===== Admin tekshiruvi =====
def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


# ===== Admin tugmalari =====
def admin_keyboard():
    return types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="📊 Excel hisobotni olish")],
            [types.KeyboardButton(text="🔢 Jami yozuvlar soni")],
            [types.KeyboardButton(text="🧹 Ma'lumotlarni tozalash")]
        ],
        resize_keyboard=True
    )


# ===== START =====
async def start_handler(message: types.Message, state: FSMContext):
    if is_admin(message.from_user.id):
        await message.answer("👮‍♂️ Admin panel", reply_markup=admin_keyboard())
    else:
        await message.answer("1️⃣ Ism va familiyangizni yozing 👇 (masalan: Dostonbek Niholjonov)")
        await state.set_state(Form.fullname)


# ===== SO'ROVNOMA =====
async def fullname_handler(message: types.Message, state: FSMContext):
    await state.update_data({"Ism va familiya ": message.text})
    await message.answer("2️⃣ Telefon raqamingizni yozing 📞(masalan: +9989*****)")
    await state.set_state(Form.phone)


async def phone_handler(message: types.Message, state: FSMContext):
    await state.update_data({"Telefon raqam": message.text})
    await message.answer("3️⃣ Yashash joyingizni yozing 🏠 (masalan: Farg'ona shahar)")
    await state.set_state(Form.address)


async def address_handler(message: types.Message, state: FSMContext):
    await state.update_data({"Yashash joyi": message.text})
    await message.answer("4️⃣ Sinfingizni yozing (masalan: 9-A) 🎓")
    await state.set_state(Form.grade)


async def grade_handler(message: types.Message, state: FSMContext):
    await state.update_data({"Sinf": message.text})
    await message.answer("5️⃣ Maktabingizni yozing 🏫 (masalan: 13-maktab)")
    await state.set_state(Form.school)


async def school_handler(message: types.Message, state: FSMContext):
    await state.update_data({"Maktab": message.text})
    await message.answer("6️⃣ Tug‘ilganlik guvohnomasi SERIYASINI yozing (masalan: AA)")
    await state.set_state(Form.cert_series)


async def cert_series_handler(message: types.Message, state: FSMContext):
    await state.update_data({"Guvohnoma seriyasi": message.text})
    await message.answer("7️⃣ Tug‘ilganlik guvohnomasi RAQAMINI yozing")
    await state.set_state(Form.cert_number)


async def cert_number_handler(message: types.Message, state: FSMContext):
    data = await state.get_data()
    data["Guvohnoma raqami"] = message.text
    data["Sana va vaqt"] = datetime.now().strftime("%Y-%m-%d %H:%M")

    df_new = pd.DataFrame([data])

    if os.path.exists(EXCEL_FILE):
        df_old = pd.read_excel(EXCEL_FILE)
        df = pd.concat([df_old, df_new], ignore_index=True)
    else:
        df = df_new

    df.to_excel(EXCEL_FILE, index=False)
    auto_adjust_excel(EXCEL_FILE)

    await message.answer("✅ Rahmat! Ma'lumotlaringiz to‘liq saqlandi.")
    await state.clear()


# ===== EXCEL AUTO WIDTH =====
def auto_adjust_excel(filename):
    wb = load_workbook(filename)
    ws = wb.active

    for column_cells in ws.columns:
        max_length = 0
        col_letter = column_cells[0].column_letter
        for cell in column_cells:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max_length + 4

    wb.save(filename)


# ===== ADMIN TUGMALARI =====
async def get_excel_handler(message: types.Message):
    if not is_admin(message.from_user.id):
        return
    if not os.path.exists(EXCEL_FILE):
        await message.answer("❌ Hozircha ma'lumotlar mavjud emas.")
        return
    await message.answer_document(types.FSInputFile(EXCEL_FILE),
                                 caption="📊 Barcha javoblar (hisobot)")


async def count_handler(message: types.Message):
    if not is_admin(message.from_user.id):
        return
    if not os.path.exists(EXCEL_FILE):
        await message.answer("Hozircha yozuvlar yo‘q.")
        return
    df = pd.read_excel(EXCEL_FILE)
    await message.answer(f"📌 Jami yozuvlar soni: {len(df)} ta")


async def clear_handler(message: types.Message):
    if not is_admin(message.from_user.id):
        return
    if os.path.exists(EXCEL_FILE):
        os.remove(EXCEL_FILE)
        await message.answer("🧹 Barcha ma'lumotlar o‘chirildi.")
    else:
        await message.answer("Fayl allaqachon bo‘sh.")


# ===== MAIN =====
async def main():
    bot = Bot(token=TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    dp.message.register(start_handler, CommandStart())
    dp.message.register(fullname_handler, Form.fullname)
    dp.message.register(phone_handler, Form.phone)
    dp.message.register(address_handler, Form.address)
    dp.message.register(grade_handler, Form.grade)
    dp.message.register(school_handler, Form.school)
    dp.message.register(cert_series_handler, Form.cert_series)
    dp.message.register(cert_number_handler, Form.cert_number)

    dp.message.register(get_excel_handler, F.text == "📊 Excel hisobotni olish")
    dp.message.register(count_handler, F.text == "🔢 Jami yozuvlar soni")
    dp.message.register(clear_handler, F.text == "🧹 Ma'lumotlarni tozalash")

    print("✅ Bot ishga tushdi va tayyor!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())