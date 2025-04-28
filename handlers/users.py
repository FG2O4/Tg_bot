"""
Система авторизации
"""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.utils.markdown import hlink

from handlers import db
from settings import logger
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from utils import get_user_data
from utils.db_tools import authenticate
from utils.menu_generator import BigKeyboard, InlineKeyboard
from states.auth import RegState, AuthState


logger.info("Система авторизации запущена.")
auth_router = Router()


@auth_router.message(Command("profile"))
@auth_router.message(F.text == '🆔 Профиль')
async def profile_func(message: Message) -> None:
    session = await db.check_active_session(message.from_user.id)
    if not session.auth:
        text = 'Зарегистрируйтесь или пройдите авторизацию в боте.'
        k = BigKeyboard("🔑 Авторизация", "📝 Регистрация")
    else:
        text = '<b>Ваш профиль:</b>\n\n'
        user_data = await db.get_user_info(session.user)
        text += "<b>🧔🏻 ФИО</b>: " + user_data.name + "\n"
        text += f"<b>🗝️ Логин:</b> {user_data.login}\n"
        text += "<b>🔒 Уровень доступа/роль</b>: " + user_data.role + "\n"
        text += "<b>⚙️Ограничение на вход в аккаунт</b>: " + (str("✔️") if user_data.linked_tg else "🔴")
        text += " <i>(TG - " + str(hlink(str(user_data.tg_id), f"tg://user?id={user_data.tg_id}")) + ")</i>"
        k = BigKeyboard("📣 Список команд", "↪ Выход")
    await message.answer(text, reply_markup=k.get_keyboard())


@auth_router.message(F.text == '🔑 Авторизация')
async def auth_1(message: Message, state: FSMContext) -> None:
    session = await db.check_active_session(message.from_user.id)
    if session.auth:
        text = 'Вы уже авторизованы.'
        await message.answer(text)
        return
    await state.set_state(AuthState.login)
    await message.answer("Введите логин:")


@auth_router.message(AuthState.login)
async def auth_2(message: Message, state: FSMContext):
    await state.update_data(login=message.text)
    await state.set_state(AuthState.password)
    await message.answer("Введите пароль:")


@auth_router.message(AuthState.password)
async def auth_3(message: Message, state: FSMContext):
    await state.update_data(password=message.text)
    data = await state.get_data()
    auth_data = await authenticate(db, data['login'], data['password'], message.from_user.id)
    await state.clear()
    await message.answer(auth_data.info)


@auth_router.message(F.text == '📝 Регистрация')
async def reg_start(message: Message):
    text = "Выберите режим заполнения:"
    k = BigKeyboard("🤖 Автоматическое заполнение (из профиля)", "✍🏻 Ручной ввод")
    await message.answer(text, reply_markup=k.get_keyboard())


@auth_router.message(F.text == "✍🏻 Ручной ввод")
async def reg_0(message: Message, state: FSMContext):
    await state.set_state(RegState.name)
    await message.answer('Введите ваше ФИО:')


@auth_router.message(RegState.name)
async def reg_1(message: Message, state: FSMContext):
    await state.set_state(RegState.login)
    await state.update_data(name=message.text)
    await message.answer("Введите логин:")


@auth_router.message(F.text == "🤖 Автоматическое заполнение (из профиля)")
async def auto_reg_1(message: Message, state: FSMContext):
    await state.set_state(RegState.name)
    user_data = await get_user_data(message)
    await state.update_data(name=user_data['full_name'])
    await state.set_state(RegState.login)
    await message.answer("Введите логин:")


@auth_router.message(RegState.login)
async def reg_2(message: Message, state: FSMContext):
    await state.set_state(RegState.password)
    await state.update_data(login=message.text)
    await message.answer("Введите пароль:")


@auth_router.message(RegState.password)
async def reg_3(message: Message, state: FSMContext):
    await state.set_state(RegState.linked_tg)
    await state.update_data(password=message.text)
    k = BigKeyboard("✅ Да", "❌ Нет")
    await message.answer("Огранить вход в ваш аккаунт только с этого тг-аккаунта? (Да/Нет)")


@auth_router.message(RegState.linked_tg)
async def reg_4(message: Message, state: FSMContext):
    if message.text.lower() == "да" or message.text == '✅ Да':
        linked = True
    elif message.text.lower() == 'нет' or message.text == '❌ Нет':
        linked = False
    else:
        linked = True
        await message.answer("Ответ не распознан, по умолчанию установлено ограничение только для этого аккаунта.")
    await state.update_data(linked_tg=linked)
    data = await state.get_data()
    await db.registrate_student(data['name'], data['login'], data['password'], message.from_user.id, data['linked_tg'])
    auth_data = await authenticate(db, data['login'], data['password'], message.from_user.id)
    await state.clear()
    await message.answer('Регистрация успешно выполнена.')
    await message.answer(auth_data.info)


@auth_router.message(F.text == '↪ Выход')
async def logout(message: Message):
    session = await db.check_active_session(message.from_user.id)
    if not session.auth:
        await message.answer("У вас нет активной сессии на этом аккаунте.")
        return
    k = BigKeyboard("📣 Список команд", "🆔 Профиль")
    await db.logout(session.user, message.from_user.id)
    await message.answer("Успешный выход из аккаунта.", reply_markup=k.get_keyboard())

