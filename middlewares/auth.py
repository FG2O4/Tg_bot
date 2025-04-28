from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.dispatcher.event.bases import CancelHandler
from aiogram.types import TelegramObject
from middlewares import db
from utils.db_tools import admin_check, teacher_check, student_check


class AdminMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        bot = event.bot
        user = data['event_from_user']
        await admin_check(bot, user, db)
        result = await handler(event, data)
        return result


class TeacherMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        bot = event.bot
        user = data['event_from_user']
        await teacher_check(bot, user, db)
        result = await handler(event, data)
        return result


class StudentMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        bot = event.bot
        user = data['event_from_user']
        await student_check(bot, user, db)
        result = await handler(event, data)
        return result

