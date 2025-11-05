import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from deep_translator import GoogleTranslator
from langdetect import detect
from transliterate import translit

TOKEN = "8452835035:AAGgMiolPwLOpsSqb23kE77_cXct5Q7UQWg"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Храним выбранный язык пользователя
user_target_lang = {}

# Кнопки выбора языка
keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Русский 🇷🇺"), KeyboardButton(text="Английский 🇬🇧")]
    ],
    resize_keyboard=True
)

# Лог сообщений
def log(message):
    print(f"[LOG] {message.from_user.id} ({message.from_user.username}): {message.text}")

# Список сленгов для транслитерации
slang_list = ["дарова", "ку", "йо", "здорово", "хай"]

# Команда /start
@dp.message(Command("start"))
async def start_handler(message: types.Message):
    user_target_lang[message.from_user.id] = "auto"
    await message.answer(
        "Привет! Я бот-переводчик.\n"
        "Напиши текст, а я переведу его.\n"
        "Выбери язык перевода кнопкой ниже, или оставь автоопределение.",
        reply_markup=keyboard
    )
    log(message)

# Обработка сообщений
@dp.message()
async def choose_language_or_translate(message: types.Message):
    if message.from_user.is_bot:
        return

    log(message)
    text = message.text

    # Выбор языка через кнопки
    if text.lower().startswith("русский"):
        user_target_lang[message.from_user.id] = "ru"
        await message.answer("Теперь я буду переводить все сообщения на русский.")
        return
    elif text.lower().startswith("английский"):
        user_target_lang[message.from_user.id] = "en"
        await message.answer("Теперь я буду переводить все сообщения на английский.")
        return

    # Определяем язык
    target = user_target_lang.get(message.from_user.id, "auto")
    try:
        lang = detect(text)

        # Выбор языка перевода
        if target == "auto":
            to_lang = "en" if lang == "ru" else "ru"
        else:
            to_lang = target

        # Если текст уже на целевом языке
        if lang == to_lang:
            await message.answer("Текст уже на нужном языке.")
            return

        # Если слово сленг → транслитерация
        if text.lower() in slang_list:
            translation = translit(text, 'ru', reversed=True)
        else:
            # Обычный перевод
            try:
                translation = GoogleTranslator(source='auto', target=to_lang).translate(text)
            except Exception:
                # Если перевод не сработал → транслитерация
                translation = translit(text, 'ru', reversed=True)

        await message.answer(f"Перевод:\n{translation}")

    except Exception:
        # На всякий случай — транслитерация
        translation = translit(text, 'ru', reversed=True)
        await message.answer(f"Перевод:\n{translation}")

# Запуск бота
async def main():
    print("Бот запущен… Ожидаем сообщения в Telegram")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())