"""
Система взаимодействия учителей
"""

from aiogram import Router, F
from aiogram.filters import Command

from callbacks.menu import ClassesPagination
from handlers import db
from settings import logger
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from utils import get_user_data
from utils.db_tools import authenticate
from utils.menu_generator import BigKeyboard, InlineKeyboard
from states.teachers import ExamState, ExamToClassState, ClassesView, ExamMarksState, SubjectMarksState
from aiogram.utils.markdown import hlink
from middlewares.auth import TeacherMiddleware


logger.info("Система взаимодействия учителей запущена.")
teachers_router = Router()
teachers_router.message.middleware(TeacherMiddleware())


@teachers_router.message(Command('teacher'))
@teachers_router.message(F.text == '👩🏻‍🏫 Команды (учитель)')
@teachers_router.message(F.text == 'Команды (учитель)')
async def teachers_command(message: Message):
    text = "<b>👩🏻‍🏫 Список команд (учитель) </b>:\n\n"
    text += '/create_exam - ✏️Создать экзамен\n' \
            '/assign_exam_to_class - 👉🏻 Назначить экзамен для класса\n' \
            '/class_view - 📋 Список учеников класса\n' \
            '/mark_student_exam - 🎖️ Выставить оценки (экзамены)\n' \
            '/mark_student_subject - 🏫 Выставить оценки (уроки)\n'
    await message.answer(text)


@teachers_router.message(Command('create_exam'))
async def create_exam(message: Message, state: FSMContext):
    await state.set_state(ExamState.name)
    await message.answer('Введите название экзамена:')


@teachers_router.message(ExamState.name)
async def create_exam_1(message: Message, state: FSMContext):
    await state.set_state(ExamState.subject)
    await state.update_data(name=message.text)
    subjects = await db.get_subjects_list()
    k = InlineKeyboard.generate_menu_by_lines(subjects)
    await message.answer('Выберите предмет для экзамена:', reply_markup=k.get_keyboard())


@teachers_router.callback_query(ExamState.subject)
async def create_exam_2(call: CallbackQuery, state: FSMContext):
    await state.update_data(subject=call.data)
    data = await state.get_data()
    await db.create_exam(data['name'], data['subject'])
    await state.clear()
    await call.message.answer(f"Экзамен <i>{data['name']}</i> успешно создан")
    await call.answer()


@teachers_router.message(Command('assign_exam_to_class'))
async def assign_exam_to_class(message: Message, state: FSMContext):
    await state.set_state(ExamToClassState.exam)
    exams = await db.get_exams_list()
    k = InlineKeyboard.generate_menu_by_lines(exams, 2, 1)
    await message.answer("Выберите экзамен:", reply_markup=k.get_keyboard())


@teachers_router.callback_query(ExamToClassState.exam)
async def assign_exam_to_class_1(call: CallbackQuery, state: FSMContext):
    await state.set_state(ExamToClassState.klass)
    await state.update_data(exam=call.data)
    classes, num_pages = await db.get_classes_list(1)
    k = InlineKeyboard.generate_paged_menu_by_lines(classes, ClassesPagination, 1, num_pages)
    await call.message.answer("Выберите класс:", reply_markup=k.get_keyboard())
    await call.answer('Экзамен выбран')


@teachers_router.callback_query(ExamToClassState.klass)
async def assign_exam_to_class_2(call: CallbackQuery, state: FSMContext):
    await state.set_state(ExamToClassState.date)
    await state.update_data(klass=call.data)
    await call.message.answer("Введите дату экзамена (ГГГГ-ММ-ДД):")
    await call.answer('Класс выбран')


@teachers_router.message(ExamToClassState.date)
async def assign_exam_to_class_3(message: Message, state: FSMContext):
    await state.update_data(date=message.text)
    data = await state.get_data()
    await db.assign_exam_to_class(data['exam'], data['klass'], data['date'])
    await state.clear()
    await message.answer(f"Экзамен успешно назначен")


@teachers_router.message(Command('class_view'))
async def classes_view(message: Message, state: FSMContext):
    await state.set_state(ClassesView.klass)
    classes, num_pages = await db.get_classes_list(1)
    k = InlineKeyboard.generate_paged_menu_by_lines(classes, ClassesPagination, 1, num_pages)
    await message.answer("Выберите класс для просмотра:", reply_markup=k.get_keyboard())


@teachers_router.callback_query(ClassesView.klass)
async def class_view(call: CallbackQuery, state: FSMContext):
    await state.update_data(klass=1)
    data = await state.get_data()
    students = await db.get_students_by_class(call.data)
    text = "<b>Ученики:</b>\n\n"
    for student in students:
        text += str(hlink(student[1], f'tg://user?id={student[2]}')) + "\n"
    await state.clear()
    await call.message.answer(text)
    await call.answer()


@teachers_router.message(Command('mark_student_exam'))
async def mark_student_exam(message: Message, state: FSMContext):
    await state.set_state(ExamMarksState.exam)
    exams = await db.get_exams_list()
    k = InlineKeyboard.generate_menu_by_lines(exams)
    await message.answer("Выберите экзамен:", reply_markup=k.get_keyboard())


@teachers_router.callback_query(ExamMarksState.exam)
async def mark_student_exam_1(call: CallbackQuery, state: FSMContext):
    await state.set_state(ExamMarksState.student)
    await state.update_data(exam=call.data)
    students = await db.get_students_by_class(call.data)
    k = InlineKeyboard.generate_menu_by_lines(students)
    await call.message.answer('Выберите ученика:', reply_markup=k.get_keyboard())
    await call.answer('Экзамен выбран.')


@teachers_router.callback_query(ExamMarksState.student)
async def mark_student_exam_2(call: CallbackQuery, state: FSMContext):
    await state.set_state(ExamMarksState.mark)
    await state.update_data(student=call.data)
    await call.message.answer('Введите оценку (1-5):')
    await call.answer("Студент выбран.")


@teachers_router.message(ExamMarksState.mark)
async def mark_student_exam_3(message: Message, state: FSMContext):
    await state.update_data(mark=message.text)
    data = await state.get_data()
    await db.mark_exam_student(data['exam'], data['student'], data['mark'])
    await state.clear()
    await message.answer('Оценка успешно выставлена.')


@teachers_router.message(Command('mark_student_subject'))
async def mark_student_subject(message: Message, state: FSMContext):
    await state.set_state(SubjectMarksState.schedule)
    schedule = await db.get_schedule_by_teacher(message.from_user.id)
    k = InlineKeyboard([], [])
    for i in range(0, len(schedule), 2):
        k.add_button(str(str(schedule[i][4]) + " (" + str(schedule[i][1]) + " " + str(schedule[i][2]) + ")"),
                     callback_data=str(schedule[i][0]), new_line=True)
        k.add_button(str(str(schedule[i + 1][4]) + " (" + str(schedule[i + 1][1]) + " " +
                         str(schedule[i + 1][2]) + ")"),
                     callback_data=str(schedule[i + 1][0]))
    await message.answer('Выберите урок:', reply_markup=k.get_keyboard())


@teachers_router.callback_query(SubjectMarksState.schedule)
async def mark_student_subject_1(call: CallbackQuery, state: FSMContext):
    await state.set_state(SubjectMarksState.student)
    await state.update_data(schedule=call.data)
    schedule = await db.get_schedule_by_teacher(call.from_user.id)
    students = await db.get_students_by_class(schedule[0][7])
    k = InlineKeyboard.generate_menu_by_lines(students)
    await call.message.answer('Выберите ученика:', reply_markup=k.get_keyboard())
    await call.answer('Урок выбран')


@teachers_router.callback_query(SubjectMarksState.student)
async def mark_student_subject_2(call: CallbackQuery, state: FSMContext):
    await state.set_state(SubjectMarksState.mark)
    await state.update_data(student=call.data)
    await call.message.answer("Введите оценку (1-5):")
    await call.answer()


@teachers_router.message(SubjectMarksState.mark)
async def mark_student_subject_3(message: Message, state: FSMContext):
    await state.update_data(mark=message.text)
    data = await state.get_data()
    await db.mark_subject_student(data['schedule'], data['student'], data['mark'])
    await state.clear()
    await message.answer('Оценка успешно выставлена.')
