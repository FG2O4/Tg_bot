from aiogram.fsm.state import StatesGroup, State


class RegState(StatesGroup):

    name = State()
    login = State()
    password = State()
    linked_tg = State()


class AuthState(StatesGroup):

    login = State()
    password = State()
