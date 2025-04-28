"""
Система взаимодействия учеников
"""
import prettytable as pt
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.utils.markdown import hlink

from handlers import db
from settings import logger
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from utils import get_user_data
from utils.db_tools import authenticate
from utils.menu_generator import BigKeyboard, InlineKeyboard
from states.auth import RegState, AuthState
from middlewares.auth import StudentMiddleware


logger.info("Система взаимодействия учеников запущена.")
students_router = Router()
students_router.message.middleware(StudentMiddleware())


@students_router.message(F.text == 'Команды (ученик)')
@students_router.message(F.text == '👨🏻‍🎓 Команды (ученик)')
@students_router.message(Command('student'))
async def student_commands(message: Message):
    text = "<b>👨🏻‍🎓 Команды (ученик)</b>"
    k = InlineKeyboard(["🎓 Оценки (предметы)", "🧾 Оценки (контрольные)"],
                       [{"callback_data": "marks_subjects"}, {"callback_data": "marks_exams"}])
    k.add_button("📅 Расписание (ученик)", callback_data='student_schedule', new_line=True)
    k.add_button("📚 Предстоящие экзамены", callback_data='future_exams')
    k.add_button("🎒 Мой класс", callback_data='my_class', new_line=True)
    await message.answer(text, reply_markup=k.get_keyboard())


@students_router.callback_query(F.data == 'student_schedule')
async def student_schedule(call: CallbackQuery):
    session = await db.check_active_session(call.from_user.id)
    if not session.auth:
        await call.message.answer("Чтобы посмотреть расписание авторизуйтесь.")
        return
    class_data = await db.get_class_by_student(call.from_user.id)
    schedule = await db.get_full_schedule_by_class(class_data[0])
    data = []
    for s in schedule:
        data.append([s[1], s[2], s[4], s[11]])
    text = "<b>Расписание для " + str(class_data[1]) + " класса:</b>\n\n"
    table = pt.PrettyTable(['Дата', 'Время', 'Предмет', 'Учитель'])
    table.add_rows(data)
    text += f"<pre>{table}</pre>"
    await call.message.answer(text)
    await call.answer("Расписание")


@students_router.callback_query(F.data == 'marks_subjects')
async def student_marks_subjects(call: CallbackQuery):
    session = await db.check_active_session(call.from_user.id)
    if not session.auth:
        await call.message.answer("Чтобы посмотреть оценки авторизуйтесь.")
        return
    marks = await db.get_subject_marks_by_student(call.from_user.id)
    data = []
    for m in marks:
        data.append([m[11], m[8], m[5], m[6], m[4]])
    text = f"<b>Оценки (предметы) <i>{marks[0][3]}</i></b>:"
    table = pt.PrettyTable(['Учитель', 'Предмет', 'Дата', 'Время', 'Оценка'])
    table.add_rows(data)
    text += f"<pre>{table}</pre>"
    await call.message.answer(text)
    await call.answer("Оценки (предметы)")


@students_router.callback_query(F.data == 'marks_exams')
async def student_marks_exams(call: CallbackQuery):
    session = await db.check_active_session(call.from_user.id)
    if not session.auth:
        await call.message.answer("Чтобы посмотреть оценки по экзаменам авторизуйтесь.")
        return
    marks = await db.get_exam_marks_by_student(call.from_user.id)
    data = []
    for m in marks:
        data.append([m[1], m[10], m[4], m[8]])
    text = f"<b>Оценки (экзамены) <i>{marks[0][7]}</i></b>:"
    table = pt.PrettyTable(['Экзамен', 'Предмет', 'Дата экзамена', 'Оценка'])
    table.add_rows(data)
    text += f"<pre>{table}</pre>"
    await call.message.answer(text)
    await call.answer("Оценки (экзамены)")


@students_router.callback_query(F.data == 'future_exams')
async def student_future_exams(call: CallbackQuery):
    session = await db.check_active_session(call.from_user.id)
    if not session.auth:
        await call.message.answer("Чтобы посмотреть предстоящие экзамены авторизуйтесь.")
        return
    exams = await db.get_future_exams_by_student(call.from_user.id)
    data = []
    for e in exams:
        data.append([e[1], e[9], e[4]])
    text = f"<b>Предстоящие экзамены <i> для {exams[0][7]}</i></b>:"
    table = pt.PrettyTable(['Экзамен', 'Предмет', 'Дата экзамена'])
    table.add_rows(data)
    text += f"<pre>{table}</pre>"
    await call.message.answer(text)
    await call.answer("Предстоящие экзамены")


@students_router.callback_query(F.data == 'my_class')
async def student_class(call: CallbackQuery):
    session = await db.check_active_session(call.from_user.id)
    if not session.auth:
        await call.message.answer("Чтобы просмотреть свой класс авторизуйтесь.")
        return
    st_class = await db.get_class_by_student(call.from_user.id)
    class_data = await db.get_class_view(st_class[0])
    text = f"Состав класса <b>{st_class[1]}</b>:\n\n"
    table = pt.PrettyTable(['Студент', 'Класс'])
    for student in class_data:
        table.add_row([student[0], st_class[1]])
    text += f'<pre>{table}</pre>'
    await call.message.answer(text)
    await call.answer('Состав вашего класса')
