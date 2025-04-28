"""
Система взаимодействия администратора
"""

from aiogram import Router, F
from aiogram.filters import Command

from handlers import db
from settings import logger
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from settings.config import get_key
from utils import get_user_data
from utils.db_tools import authenticate, generate_schedule_by_plan_and_klass
from utils.menu_generator import BigKeyboard, InlineKeyboard
from states.admin import StudentToClassState, StudentToNewClassState, StudyPlanState, AddToStudyPlanState, PaymentState, \
    GenScheduleState
from aiogram.utils.markdown import hlink
from callbacks.menu import StudentsPagination, ClassesPagination, StudentsNonClassPagination, StudyPlansPagination, \
    TeachersPagination
from settings.bot import bot
from aiogram import types
from middlewares.auth import AdminMiddleware


logger.info("Система взаимодействия администратора запущена.")
admins_router = Router()
admins_router.message.middleware(AdminMiddleware())


@admins_router.message(Command('admin'))
@admins_router.message(F.text == "💎 Команды (администратор)")
@admins_router.message(F.text == "Команды (администратор)")
async def admin_commands(message: Message):
    text = "<b>💎 Список команд (администратор) </b>:\n\n"
    text += '/assign_student_to_class - ✚ Добавить ученика в класс\n' \
            '/move_student_between_classes - 🔁 Перевести ученика из класса в класс\n' \
            '/create_study_plan - 💡 Создать учебный план\n' \
            '/add_to_study_plan - 📖 Добавить предмет в учебный план\n' \
            '/create_payment - 💰 Выставить счет\n' \
            '/generate_schedule - ✨ Сгенерировать расписание на основе учебного плана\n'
    await message.answer(text)


@admins_router.message(Command('assign_student_to_class'))
async def assign_student_to_class(message: Message, state: FSMContext):
    await state.set_state(StudentToNewClassState.student)
    students, num_pages = await db.get_students_not_in_class(1)
    k = InlineKeyboard.generate_paged_menu_by_lines(students, StudentsNonClassPagination, 1, num_pages)
    await message.answer("Выберите ученика:", reply_markup=k.get_keyboard())


@admins_router.callback_query(StudentToNewClassState.student)
async def assign_student_to_class_1(call: CallbackQuery, state: FSMContext):
    await state.set_state(StudentToNewClassState.klass)
    await state.update_data(student=call.data)
    classes, num_pages = await db.get_classes_list(1)
    k = InlineKeyboard.generate_paged_menu_by_lines(classes, ClassesPagination, 1, num_pages)
    await call.message.answer("Выберите класс:", reply_markup=k.get_keyboard())
    await call.answer()


@admins_router.callback_query(StudentToNewClassState.klass)
async def assign_student_to_class_2(call: CallbackQuery, state: FSMContext):
    await state.update_data(klass=call.data)
    data = await state.get_data()
    await db.assign_student_to_class(data['student'], data['klass'])
    await call.message.answer("Ученик успешно назначен в класс.")
    await state.clear()
    await call.answer()


@admins_router.message(Command('move_student_between_classes'))
async def move_student_between_classes(message: Message, state: FSMContext):
    await state.set_state(StudentToClassState.student)
    students, pages_number = await db.get_students_list(1)
    k = InlineKeyboard.generate_paged_menu_by_lines(students, StudentsPagination, 1, pages_number)
    await message.answer("Выберите ученика:", reply_markup=k.get_keyboard())


@admins_router.callback_query(StudentToClassState.student)
async def move_student_between_classes_1(call: CallbackQuery, state: FSMContext):
    await state.set_state(StudentToClassState.klass)
    await state.update_data(student=call.data)
    classes, num_pages = await db.get_classes_list(1)
    k = InlineKeyboard.generate_paged_menu_by_lines(classes, ClassesPagination, 1, num_pages)
    await call.message.answer('Выберите новый класс ученика:', reply_markup=k.get_keyboard())
    await call.answer()


@admins_router.callback_query(StudentToClassState.klass)
async def move_student_between_classes_2(call: CallbackQuery, state: FSMContext):
    await state.update_data(klass=call.data)
    data = await state.get_data()
    await db.move_student_to_class(data['student'], data['klass'])
    await state.clear()
    await call.message.answer('Ученик успешно переведен')
    await call.answer()


@admins_router.message(Command('create_study_plan'))
async def create_study_plan(message: Message, state: FSMContext):
    await state.set_state(StudyPlanState.name)
    await message.answer('Введите название учебного плана:')


@admins_router.message(StudyPlanState.name)
async def create_study_plan_1(message: Message, state: FSMContext):
    await state.set_state(StudyPlanState.daterange)
    await state.update_data(name=message.text)
    await message.answer("Введите начала и конец действия учебного "
                         "плана в формате (ГГГГ-ММ-ДД, ГГГГ-ММ-ДД)")


@admins_router.message(StudyPlanState.daterange)
async def create_study_plan_2(message: Message, state: FSMContext):
    _daterange = "[" + message.text + "]"
    await state.update_data(daterange=_daterange)
    data = await state.get_data()
    await db.create_study_plan(data['name'], data['daterange'])
    await state.clear()
    await message.answer(f"Учебный план <b>{data['name']}</b> успешно создан.")


@admins_router.message(Command('add_to_study_plan'))
async def add_to_study_plan(message: Message, state: FSMContext):
    await state.set_state(AddToStudyPlanState.plan)
    plans, num_pages = await db.get_plans_list(1)
    k = InlineKeyboard.generate_paged_menu_by_lines(plans, StudyPlansPagination, 1, num_pages)
    await message.answer("Выберите план для добавления предмета:", reply_markup=k.get_keyboard())


@admins_router.callback_query(AddToStudyPlanState.plan)
async def add_to_study_plan_1(call: CallbackQuery, state: FSMContext):
    await state.set_state(AddToStudyPlanState.subject)
    await state.update_data(plan=call.data)
    subjects = await db.get_subjects_list()
    k = InlineKeyboard.generate_menu_by_lines(subjects)
    await call.message.answer("Выберите предмет:", reply_markup=k.get_keyboard())
    await call.answer()


@admins_router.callback_query(AddToStudyPlanState.subject)
async def add_to_study_plan_2(call: CallbackQuery, state: FSMContext):
    await state.set_state(AddToStudyPlanState.hours)
    await state.update_data(subject=call.data)
    await call.message.answer('Введите количество часов предмета:')
    await call.answer()


@admins_router.message(AddToStudyPlanState.hours)
async def add_to_study_plan_3(message: Message, state: FSMContext):
    await state.update_data(hours=message.text)
    data = await state.get_data()
    await db.add_to_study_plan(data['plan'], data['subject'], data['hours'])
    await message.answer('Предмет успешно добавлен в план.')
    await state.clear()


@admins_router.message(Command('create_payment'))
async def create_payment(message: Message, state: FSMContext):
    await state.set_state(PaymentState.klass)
    classes, num_pages = await db.get_classes_list(1)
    k = InlineKeyboard.generate_paged_menu_by_lines(classes, ClassesPagination, 1, num_pages)
    await message.answer("Выберите класс для выставления счёта:", reply_markup=k.get_keyboard())


@admins_router.callback_query(PaymentState.klass)
async def create_payment_1(call: CallbackQuery, state: FSMContext):
    await state.set_state(PaymentState.payment)
    await state.update_data(klass=call.data)
    await call.message.answer('Введите сумму оплаты (для одного человека):')
    await call.answer()


@admins_router.message(PaymentState.payment)
async def create_payment_2(message: Message, state: FSMContext):
    await state.set_state(PaymentState.desc)
    await state.update_data(payment=message.text)
    await message.answer("Введите описание платежа:")


@admins_router.message(PaymentState.desc)
async def create_payment_3(message: Message, state: FSMContext):
    await state.update_data(desc=message.text)
    data = await state.get_data()
    students = await db.get_students_by_class(data['klass'])
    PRICE = types.LabeledPrice(label=data['desc'], amount=int(data['payment']) * 100)
    p_id = await db.create_payment(data['klass'], data['payment'], data['desc'])
    await state.clear()
    for stud in students:
        if stud[2] > 0:
            await bot.send_invoice(stud[2], '💳 Счёт от школы',
                                   data['desc'], str(p_id), 'rub',
                                   provider_token=get_key('PAYMENT_TOKEN'), prices=[PRICE])
    await message.answer("Счет успешно выставлен.")


@admins_router.message(Command('generate_schedule'))
async def generate_schedule(message: Message, state: FSMContext):
    await state.set_state(GenScheduleState.plan)
    plans, num_pages = await db.get_plans_list(1)
    k = InlineKeyboard.generate_paged_menu_by_lines(plans, StudyPlansPagination, 1, num_pages)
    await message.answer('Выберите учебный план:', reply_markup=k.get_keyboard())


@admins_router.callback_query(GenScheduleState.plan)
async def generate_schedule_1(call: CallbackQuery, state: FSMContext):
    await state.set_state(GenScheduleState.klass)
    await state.update_data(plan=call.data)
    classes, num_pages = await db.get_classes_list(1)
    k = InlineKeyboard.generate_paged_menu_by_lines(classes, ClassesPagination, 1, num_pages)
    await call.message.answer('Выберите класс, для которого нужно сгенерировать расписание:',
                              reply_markup=k.get_keyboard())
    await call.answer("План выбран")


@admins_router.callback_query(GenScheduleState.klass)
async def generate_schedule_2(call: CallbackQuery, state: FSMContext):
    await state.update_data(klass=call.data)
    data = await state.get_data()
    await generate_schedule_by_plan_and_klass(db, data['plan'], data['klass'])
    await call.message.answer("Расписание сгенерировано.")
    await call.answer()
    await state.clear()
