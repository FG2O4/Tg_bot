"""
Основной модуль
"""
from aiogram import Router, F
from aiogram.filters import Command

from GigaChat.api import GigaChatAPI
from handlers import db
from settings import logger
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext

from states.general import GigaChatApiState
from utils import get_user_data
from utils.menu_generator import BigKeyboard, InlineKeyboard

logger.info("Базовая система запущена")
default_router = Router()


@default_router.message(Command('start'))
async def start_func(message: Message) -> None:
    data = await get_user_data(message=message)
    text = f"Приветствую, <b>{data['full_name']}</b>. Это бот - школьный дневник."
    k = BigKeyboard("📣 Список команд", "🆔 Профиль")
    await message.answer(text, reply_markup=k.get_keyboard())


@default_router.message(F.text == 'Список команд')
@default_router.message(F.text == '📣 Список команд')
@default_router.message(Command('commands'))
async def command_list(message: Message) -> None:
    text = '/profile - 🆔 Профиль\n' \
           '/start - 👋 Приветственное сообщение\n' \
           '/student - 👨🏻‍🎓 Команды (ученик)\n' \
           '/teacher - 👩🏻‍🏫 Команды (учитель)\n' \
           '/admin - 💎 Команды (администратор)\n' \
           '/chat - 💬 Поговорить с ботом\n' \
           '/stop_chat - ⛔ Закончить разговор с ботом\n' \
           '/commands - 📣 Список команд\n'
    k = BigKeyboard("🆔 Профиль")
    commands_buttons = ["👨🏻‍🎓 Команды (ученик)", "👩🏻‍🏫 Команды (учитель)",
                        "💎 Команды (администратор)"]
    k.add_buttons(commands_buttons)
    k.add_button("💬 Поговорить с ботом", new_line=True)
    await message.answer(text, reply_markup=k.get_keyboard())


@default_router.message(Command('stop_chat'))
async def stop_chat(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Бот забыл вас.", reply_markup=ReplyKeyboardRemove())


@default_router.message(Command('chat'))
@default_router.message(F.text == '💬 Поговорить с ботом')
async def chat_with_bot(message: Message, state: FSMContext):
    await state.set_state(GigaChatApiState.chat)
    await state.update_data(chat=GigaChatAPI())
    k = BigKeyboard("Привет", "Кто ты?", "Что ты умеешь?")
    await message.answer("Напишите что-нибудь боту и он вам ответит:", reply_markup=k.get_keyboard())


@default_router.message(GigaChatApiState.chat)
async def chat_with_bot_1(message: Message, state: FSMContext):
    hint = '\n\n\n<i>Чтобы прекратить общение используйте команду /stop_chat</i>.'
    data = await state.get_data()
    chat = data['chat']
    res = chat.send_message(message.text)
    await message.answer(res + hint, reply_markup=ReplyKeyboardRemove())
