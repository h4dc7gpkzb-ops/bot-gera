import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# Токен твоего бота
TOKEN = "8837764194:AAEXdezWkbVI5PqKfoAn0ep4jkjnhs7rkdw"
bot = Bot(token=TOKEN)
dp = Dispatcher()

# Состояния для машины состояний (FSM), чтобы бот понимал, на каком мы этапе
class VideoGenStates(StatesGroup):
    waiting_for_edit_prompt = State()

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    kb = [
        [types.KeyboardButton(text="🎬 Новый сценарий (А что если...)")],
    ]
    keyboard = types.ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)
    await message.answer(
        "Здарова! Я твой личный конвейер вирусных роликов.\nЖми кнопку ниже, чтобы запустить процесс.",
        reply_markup=keyboard
    )

@dp.message(F.text == "🎬 Новый сценарий (А что если...)")
async def generate_scenario(message: types.Message):
    await message.answer("🧠 Придумываю безумную тему в стиле 'А что если...' и разбиваю на сцены...")
    
    # ---------------------------------------------------------
    # ТУТ БУДЕТ ВЫЗОВ ИИ (например, бесплатный запрос к модели)
    # Пока для примера захардкодим структуру первой сцены
    # ---------------------------------------------------------
    
    scene_text = "Сцена 1: А что если не спать 3 недели? Наш скелет стоит под холодным душем в неоновой ванной."
    image_prompt = "Skeleton taking a shower, 3d animation, neon lighting, hero reference style"

    # Создаем инлайн-кнопки под сценой
    kb = [
        [
            types.InlineKeyboardButton(text="👍 Принять", callback_data="scene_accept"),
            types.InlineKeyboardButton(text="✍️ Изменить", callback_data="scene_edit"),
        ],
        [
            types.InlineKeyboardButton(text="👎 Отклонить / Перегенерировать", callback_data="scene_reject")
        ]
    ]
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=kb)

    await message.answer(
        f"📝 **Сценарий сгенерирован:**\n\n{scene_text}\n\n🎨 **Промт для Whisk:**\n`{image_prompt}`",
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

# Обработка нажатий на кнопки управления сценой
@dp.callback_query(F.data == "scene_accept")
async def callback_accept_scene(callback: types.CallbackQuery):
    await callback.message.edit_text(callback.message.text + "\n\n✅ **Сцена принята!** Отправляю в Whisk с твоим `hero.png`...")
    # ЗДЕСЬ ДАЛЬШЕ ПОДКЛЮЧИМ АВТОМАТИЗАЦИЮ WHISK ДЛЯ ГЕНЕРАЦИИ ФОТОГРАФИИ
    await callback.answer()

@dp.callback_query(F.data == "scene_edit")
async def callback_edit_scene(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.answer("✍️ Напиши, что именно изменить в этой сцене (например: *'сделай светлее'* или *'добавь больше киберпанка'*):")
    await state.set_state(VideoGenStates.waiting_for_edit_prompt)
    await callback.answer()

@dp.message(VideoGenStates.waiting_for_edit_prompt)
async def process_user_edit(message: types.Message, state: FSMContext):
    user_correction = message.text
    await message.answer(f"🔄 Переделываю с учетом правок: *«{user_correction}»*...", parse_mode="Markdown")
    # Здесь бот перегенерирует промпт/сцену с учетом правок
    await state.clear()

if __name__ == "__main__":
    # drop_pending_updates=True сбрасывает старые зависшие запросы в Telegram
    asyncio.run(dp.start_polling(bot, drop_pending_updates=True))
