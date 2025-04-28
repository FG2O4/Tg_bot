"""
Система платежей
"""

from aiogram import Router, F
from aiogram.enums import ContentType
from aiogram.filters import Command

from handlers import db
from settings import logger
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from settings.config import get_key
from utils import get_user_data
from utils.db_tools import authenticate
from utils.menu_generator import BigKeyboard, InlineKeyboard
from states.admin import StudentToClassState, StudentToNewClassState, StudyPlanState, AddToStudyPlanState, PaymentState
from aiogram.utils.markdown import hlink
from callbacks.menu import StudentsPagination, ClassesPagination, StudentsNonClassPagination, StudyPlansPagination
from settings.bot import bot
from aiogram import types

logger.info("Система платежей запущена.")
payments_router = Router()


@payments_router.pre_checkout_query(lambda query: True)
async def pre_checkout_query(pre_checkout_q: types.PreCheckoutQuery):
    await bot.answer_pre_checkout_query(pre_checkout_q.id, ok=True)


@payments_router.message(F.content_type == ContentType.SUCCESSFUL_PAYMENT)
async def successful_payment(message: types.Message):
    payment_info = message.successful_payment
    await db.paid_for_payment(int(payment_info.invoice_payload), int(int(payment_info.total_amount) / 100))
    await bot.send_message(message.chat.id,
                           f"💳 Платеж на сумму {message.successful_payment.total_amount // 100} "
                           f"{message.successful_payment.currency} прошел успешно!")


