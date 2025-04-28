import datetime
import json
import random

from aiogram.dispatcher.event.bases import CancelHandler

from database import SchoolJournalDB
from structures.db_structures import AuthData


async def authenticate(db_instance: SchoolJournalDB, login, password, tg_id) -> AuthData:
    auth_data = await db_instance.auth(login, password, tg_id)
    if auth_data.auth:
        await db_instance.init_session(auth_data.user, tg_id)
    return auth_data


async def generate_schedule_by_plan_and_klass(db_instance: SchoolJournalDB, plan, klass):
    plan_data = await db_instance.get_plan_subjects(plan)
    plan_info = await db_instance.get_plan_view(plan)
    start_time = datetime.datetime.combine(plan_info.lower, datetime.time(hour=8))
    end_time = datetime.datetime.combine(plan_info.upper, datetime.time(hour=14))
    for subject in plan_data:
        await _generate_schedule(db_instance, start_time, end_time, subject, plan, klass)
        start_time = start_time + datetime.timedelta(hours=1)


async def get_random_teacher(db_instance):
    teachers = await db_instance.get_teachers()
    while True:
        teacher = random.choice(teachers)
        if await check_role(teacher[1], 'teacher'):
            return teacher


async def _generate_schedule(db_instance: SchoolJournalDB, start, end, subject, plan, klass):
    start_date = start.date()
    end_date = end.date()
    start_time = start.time()
    end_time = end.time()
    s_count = 0
    while start_date < end_date:
        if start_time >= end_time:
            return
        if s_count >= subject[1]:
            return
        teacher = await get_random_teacher(db_instance)
        teacher = teacher[0]
        await db_instance.generate_schedule(start_date, start_time, subject[0], plan, klass, teacher)
        s_count += 1
        start_date = start_date + datetime.timedelta(days=1)


async def check_role(perm, role):
    _perm = json.loads(perm)
    if _perm[role] == 'True':
        return True
    return False


async def admin_check(bot, user, db_instance: SchoolJournalDB):
    have_perm = await db_instance.check_user_role(user.id, 'admin')
    if not have_perm:
        await bot.send_message(user.id, "<b>У вас нет доступа к данной функции</b>. \n\n"
                                        "<i>Обратитесь к администратору.</i>")
        raise CancelHandler()


async def teacher_check(bot, user, db_instance: SchoolJournalDB):
    have_perm = await db_instance.check_user_role(user.id, 'teacher')
    if not have_perm:
        await bot.send_message(user.id, "<b>У вас нет доступа к данной функции</b>. \n\n"
                                        "<i>Обратитесь к администратору.</i>")
        raise CancelHandler()


async def student_check(bot, user, db_instance: SchoolJournalDB):
    have_perm = await db_instance.check_user_role(user.id, 'student')
    if not have_perm:
        await bot.send_message(user.id, "<b>У вас нет доступа к данной функции</b>. \n\n"
                                        "<i>Обратитесь к администратору.</i>")
        raise CancelHandler()
