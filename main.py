import logging
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.state import State, StatesGroup
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

# BotFatherdan olingan token
API_TOKEN = '8735041677:AAEJhxBcRQdlGfW9cnrGCqIAVOqMq6TlXVk'

# Logging konfiguratsiyasi
logging.basicConfig(level=logging.INFO)

# Bot va Dispatcher obyektlarini yaratish
bot = Bot(token=API_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# Holatlar (States) sinfi
class CalcState(StatesGroup):
    expression = State()

# Kalkulyator tugmalari
def get_calculator_keyboard():
    builder = InlineKeyboardBuilder()
    buttons = [
        'C', '(', ')', '/',
        '7', '8', '9', '*',
        '4', '5', '6', '-',
        '1', '2', '3', '+',
        '0', '.', '=', 'del'
    ]
    for btn in buttons:
        builder.button(text=btn, callback_data=btn)
    builder.adjust(4)
    return builder.as_markup()

# /start buyrug'ini qabul qilish
@dp.message(Command('start'))
async def send_welcome(message: types.Message, state: FSMContext):
    await message.answer("Salom! Men mukammal kalkulyator botiman. Hisob-kitob qilish uchun tugmalardan foydalaning yoki ifodani to'g'ridan-to'g'ri yozing.", reply_markup=get_calculator_keyboard())
    await state.set_state(CalcState.expression)
    await state.update_data(expression='0')

# Tugma bosilishini qabul qilish
@dp.callback_query(CalcState.expression)
async def process_callback_button(callback_query: types.CallbackQuery, state: FSMContext):
    data = callback_query.data
    state_data = await state.get_data()
    current_expression = state_data.get('expression', '0')

    if data == 'C':
        current_expression = '0'
    elif data == 'del':
        if current_expression in ['Error', '0', 'Xato ifoda!', 'Nolga bo\'lish mumkin emas!'] or len(current_expression) == 1:
            current_expression = '0'
        else:
            current_expression = current_expression[:-1]
    elif data == '=':
        try:
            # eval() funksiyasini xavfsizroq ishlatish
            allowed_chars = "0123456789.+-*/() "
            if not all(c in allowed_chars for c in current_expression):
                raise ValueError("Noto'g'ri ifoda!")

            # Hisoblash
            result = eval(current_expression)
            # Agar natija butun son bo'lsa, .0 ni olib tashlash
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            current_expression = str(result)
        except ZeroDivisionError:
            current_expression = "Nolga bo'lish mumkin emas!"
        except Exception:
            current_expression = "Xato ifoda!"
    else:
        if current_expression in ['0', 'Error', 'Xato ifoda!', 'Nolga bo\'lish mumkin emas!']:
            current_expression = data
        else:
            current_expression += data

    await state.update_data(expression=current_expression)
    try:
        await callback_query.message.edit_text(current_expression, reply_markup=get_calculator_keyboard())
    except Exception:
        # Agar xabar o'zgarmagan bo'lsa (masalan, bir xil natija), xatolik bermaslik uchun
        pass
    await callback_query.answer()

# Matnli xabarlarni qabul qilish
@dp.message(CalcState.expression)
async def process_text_message(message: types.Message, state: FSMContext):
    expression_text = message.text
    try:
        allowed_chars = "0123456789.+-*/() "
        if not all(c in allowed_chars for c in expression_text):
            raise ValueError("Noto'g'ri ifoda!")

        result = eval(expression_text)
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        await message.reply(f"Natija: {result}", reply_markup=get_calculator_keyboard())
    except ZeroDivisionError:
        await message.reply("Nolga bo'lish mumkin emas!", reply_markup=get_calculator_keyboard())
    except Exception:
        await message.reply("Xato ifoda! Iltimos, to'g'ri matematik ifoda kiriting.", reply_markup=get_calculator_keyboard())
    finally:
        await state.update_data(expression='0')


async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
