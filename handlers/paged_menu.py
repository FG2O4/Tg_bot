"""
Система страничного меню
"""

from aiogram import Router, F

from handlers import db
from settings import logger
from aiogram.types import Message, CallbackQuery
from utils.menu_generator import BigKeyboard, InlineKeyboard
from states.admin import StudentToClassState
from aiogram.utils.markdown import hlink
from callbacks.menu import StudentsPagination, ClassesPagination, StudentsNonClassPagination, StudyPlansPagination, \
    TeachersPagination

logger.info("Система страничного меню запущена.")
page_menu_router = Router()


@page_menu_router.callback_query(StudentsPagination.filter())
async def students_pages(call: CallbackQuery, callback_data: StudentsPagination):
    page = callback_data.page
    students, pages_number = await db.get_students_list(page)
    k = InlineKeyboard.generate_paged_menu_by_lines(students, StudentsPagination, page, pages_number)
    await call.message.edit_reply_markup(reply_markup=k.get_keyboard())
    await call.answer(str(page) + " страница")


@page_menu_router.callback_query(ClassesPagination.filter())
async def classes_pagination(call: CallbackQuery, callback_data: ClassesPagination):
    page = callback_data.page
    students, pages_number = await db.get_classes_list(page)
    k = InlineKeyboard.generate_paged_menu_by_lines(students, ClassesPagination, page, pages_number)
    await call.message.edit_reply_markup(reply_markup=k.get_keyboard())
    await call.answer(str(page) + " страница")


@page_menu_router.callback_query(StudentsNonClassPagination.filter())
async def students_non_class_pagination(call: CallbackQuery, callback_data: StudentsNonClassPagination):
    page = callback_data.page
    students, pages_number = await db.get_students_not_in_class(page)
    k = InlineKeyboard.generate_paged_menu_by_lines(students, StudentsNonClassPagination, page, pages_number)
    await call.message.edit_reply_markup(reply_markup=k.get_keyboard())
    await call.answer(str(page) + " страница")


@page_menu_router.callback_query(StudyPlansPagination.filter())
async def study_plans_pagination(call: CallbackQuery, callback_data: StudyPlansPagination):
    page = callback_data.page
    plans, pages_number = await db.get_plans_list(page)
    k = InlineKeyboard.generate_paged_menu_by_lines(plans, StudyPlansPagination, page, pages_number)
    await call.message.edit_reply_markup(reply_markup=k.get_keyboard())
    await call.answer(str(page) + " страница")


@page_menu_router.callback_query(TeachersPagination.filter())
async def teachers_pagination(call: CallbackQuery, callback_data: TeachersPagination):
    page = callback_data.page
    teachers, pages_number = await db.get_teachers_by_page(page)
    k = InlineKeyboard.generate_paged_menu_by_lines(teachers, TeachersPagination, page, pages_number)
    await call.message.edit_reply_markup(reply_markup=k.get_keyboard())
    await call.answer(str(page) + " страница")
