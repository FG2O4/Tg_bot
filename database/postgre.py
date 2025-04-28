import asyncio
import math

import psycopg
from psycopg import AsyncConnection
from psycopg.conninfo import make_conninfo

from settings.config import get_key
from structures.db_structures import AuthData, SessionData, UserData
from utils.tools import hash_password, get_page_offset, get_role_permissions, get_role_data

roles = ['student', 'teacher', 'admin']


class DatabaseAdapter:

    def __init__(self):
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        self._conn_info = make_conninfo("", host=get_key('DB_HOST'), user=get_key('DB_USERNAME'),
                                        password=get_key('DB_PASSWORD'), port=get_key('DB_PORT'),
                                        dbname=get_key('DATABASE_NAME'))

    async def execute(self, query: str, *args) -> list:
        con = await psycopg.AsyncConnection.connect(self._conn_info)
        async with con:
            async with con.cursor() as cur:
                await cur.execute(query, args)
                return await cur.fetchall()

    async def execute_commit(self, query: str, *args) -> None:
        con = await psycopg.AsyncConnection.connect(self._conn_info)
        async with con:
            async with con.cursor() as cur:
                await cur.execute(query, args)
                await con.commit()

    async def execute_commit_return(self, query: str, *args) -> list:
        con = await psycopg.AsyncConnection.connect(self._conn_info)
        async with con:
            async with con.cursor() as cur:
                await cur.execute(query, args)
                await con.commit()
                return await cur.fetchall()


class SchoolJournalDB:
    PER_PAGE = 5  # размер страницы

    def __init__(self):
        self._db_adapter = DatabaseAdapter()

    async def check_user_role(self, tg_id: int, required_role: str) -> bool:
        if required_role not in roles:
            return False
        query = 'SELECT permissions FROM users JOIN roles ON users.role = roles.id ' \
                'JOIN sessions ON users.id = sessions.user WHERE users.tg_id = %s ' \
                'AND expired > CURRENT_TIMESTAMP'
        res = await self._db_adapter.execute(query, tg_id)
        if len(res) > 0:
            res = res[0]
            perm = get_role_permissions(res[0])
            if perm[required_role] == 'True':
                return True
        return False

    async def registrate_student(self, name: str, login: str, password: str, tg_id: int, tg_link: bool):
        pass_hash = hash_password(password)
        query = 'INSERT INTO users("name", "pass_hash", "tg_id", "login", "linked_tg") ' \
                'VALUES (%s,%s,%s,%s,%s)'
        await self._db_adapter.execute_commit(query, name, pass_hash, tg_id,
                                              login, tg_link)

    async def auth(self, login: str, password: str, tg_id: int) -> AuthData:
        query = 'SELECT * FROM users WHERE login=%s and pass_hash=%s'
        pass_hash = hash_password(password)
        res = await self._db_adapter.execute(query, login, pass_hash)
        res = res[0]
        if len(res) > 0:  # если юзер есть
            if res[5]:  # если установлено правильно входа только с одного тг
                if res[3] == tg_id:  # если id совпадают
                    return AuthData(True, "Успешный вход.", res[0])
                else:  # установлено правило, но id не совпадают
                    print(f'Попытка несанкционированного входа в аккаунт {login}')
                    return AuthData(False, "Ваш аккаунт привязан к другому профилю.", None)
            return AuthData(True, "Успешный вход.", res[0])  # если нет правила и есть пользователь
        return AuthData(False, "Пользователя с введенными данными не существует.", None)  # если нет такого пользователя

    async def get_schedule_by_class(self, klass: int, daterange: str) -> list:
        query = 'SELECT "subjects.name", "schedule.date", "schedule.time"  FROM schedule WHERE ' \
                'class=%s JOIN subjects ON subjects.id=schedule.subject WHERE plan @> %s'
        res = await self._db_adapter.execute(query, klass, daterange)
        return res

    async def get_class_count(self) -> int:
        query = 'SELECT COUNT(id) FROM classes'
        res = await self._db_adapter.execute(query)
        return res[0][0]

    async def get_classes_list(self, page) -> (list, int):
        cl_count = await self.get_class_count()
        start, end = get_page_offset(page, self.PER_PAGE)
        query = 'SELECT id, name, class_year FROM classes LIMIT %s OFFSET %s'
        res = await self._db_adapter.execute(query, self.PER_PAGE, start)
        return res, math.ceil(cl_count / self.PER_PAGE)

    async def get_class_view(self, class_id) -> list:
        query = 'SELECT users.name, tg_id, linked_tg FROM students_classes JOIN users ON ' \
                'students_classes.student = users.id ' \
                'WHERE students_classes.class_id=%s'
        res = await self._db_adapter.execute(query, class_id)
        return res

    async def get_exams_list_by_class(self, class_id, tg_id) -> list:
        query = 'SELECT subjects.name, exams_classes.date FROM exams_classes ' \
                'JOIN subjects ON exams_classes.subject = subjects.id WHERE exam_classes.class_id = %s'
        res = await self._db_adapter.execute(query, class_id)
        return res

    async def init_session(self, user, tg_id) -> list:
        query = 'INSERT INTO sessions ("user", "tg_id") VALUES (%s, %s)'
        await self._db_adapter.execute_commit(query, user, tg_id)

    async def check_active_session(self, tg_id) -> SessionData:
        query = 'SELECT * FROM sessions WHERE tg_id = %s and expired > CURRENT_TIMESTAMP'
        res = await self._db_adapter.execute(query, tg_id)
        if len(res) <= 0:
            return SessionData(False)
        else:
            res = res[0]
        if len(res) > 0:
            return SessionData(True, res[0], res[3], res[1], res[2])
        return SessionData(False)

    async def logout(self, user, tg_id):
        query = "UPDATE sessions SET expired = (CURRENT_TIMESTAMP - ('01:00:00'::interval * (1)::double precision)) " \
                "WHERE sessions.user=%s and tg_id=%s"
        await self._db_adapter.execute_commit(query, user, tg_id)

    async def get_user_info(self, user) -> UserData:
        query = 'SELECT users.name, linked_tg, tg_id, roles.name, users.login FROM users JOIN roles ON users.role = ' \
                'roles.id ' \
                'WHERE users.id=%s'
        res = await self._db_adapter.execute(query, user)
        res = res[0]
        return UserData(res[0], res[3], res[1], res[2], res[4])

    async def get_full_schedule_by_class(self, klass) -> list:
        query = 'SELECT * FROM full_schedule WHERE sc_class_id=%s and sc_plan @> CURRENT_DATE AND ' \
                'sc_date >= CURRENT_DATE'
        res = await self._db_adapter.execute(query, klass)
        return res

    async def get_class_by_student(self, user) -> list:
        query = 'SELECT classes.id, classes.name, classes.class_year FROM classes ' \
                'JOIN students_classes ON classes.id = students_classes.class_id ' \
                'JOIN users ON students_classes.student = users.id WHERE users.tg_id = %s'
        res = await self._db_adapter.execute(query, user)
        res = res[0]
        return res

    async def get_subject_marks_by_student(self, user) -> list:
        query = 'SELECT * FROM full_subject_marks WHERE student_tg_id = %s'
        res = await self._db_adapter.execute(query, user)
        return res

    async def get_exam_marks_by_student(self, klass) -> list:
        query = 'SELECT * FROM full_exam_marks WHERE student_tg_id = %s'
        res = await self._db_adapter.execute(query, klass)
        return res

    async def get_future_exams_by_student(self, user) -> list:
        query = 'SELECT * FROM future_exams WHERE student_tg_id = %s'
        res = await self._db_adapter.execute(query, user)
        return res

    async def create_exam(self, name, subject) -> list:
        query = 'INSERT INTO exams ("name", "subject") VALUES (%s, %s)'
        await self._db_adapter.execute_commit(query, name, subject)

    async def get_subjects_list(self) -> list:
        query = 'SELECT * FROM subjects'
        res = await self._db_adapter.execute(query)
        return res

    async def get_exams_list(self) -> list:
        query = 'SELECT * FROM exams'
        res = await self._db_adapter.execute(query)
        return res

    async def assign_exam_to_class(self, exam, klass, date):
        query = 'INSERT INTO exams_classes ("exam", "class_id", "date") VALUES (%s, %s, %s)'
        await self._db_adapter.execute_commit(query, exam, klass, date)

    async def get_students_by_class(self, klass) -> list:
        query = 'SELECT users.id, name, tg_id FROM students_classes ' \
                'JOIN users ON students_classes.student = users.id WHERE students_classes.class_id = %s'
        res = await self._db_adapter.execute(query, klass)
        return res

    async def mark_exam_student(self, exam, student, mark):
        query = 'INSERT INTO exam_marks ("exam", "student", "mark") VALUES (%s, %s, %s)'
        await self._db_adapter.execute_commit(query, exam, student, mark)

    async def mark_subject_student(self, schedule, student, mark):
        query = 'INSERT INTO subject_marks ("schedule", "student", "mark") VALUES (%s, %s, %s)'
        await self._db_adapter.execute_commit(query, schedule, student, mark)

    async def get_schedule_by_teacher(self, teacher_tg) -> list:
        query = 'SELECT * FROM full_schedule WHERE sc_teacher_tg=%s'
        res = await self._db_adapter.execute(query, teacher_tg)
        return res

    async def get_students_not_in_class(self, page) -> (list, int):
        st_count, role = await self._get_students_not_in_class_info()
        start, end = get_page_offset(page, self.PER_PAGE)
        query = 'SELECT * FROM users WHERE role = %s ' \
                'AND id NOT IN (SELECT student FROM students_classes) LIMIT %s OFFSET %s'
        res = await self._db_adapter.execute(query, role, self.PER_PAGE, start)
        return res, math.ceil(st_count / self.PER_PAGE)

    async def _get_students_info(self) -> (list, int):
        query = "SELECT id FROM roles WHERE name = 'Ученик'"
        role = await self._db_adapter.execute(query)
        role = role[0]
        query = 'SELECT COUNT(id) FROM users WHERE role = %s'
        res = await self._db_adapter.execute(query, role)
        res = res[0]
        return res, role

    async def _get_students_not_in_class_info(self) -> (list, int):
        query = "SELECT id FROM roles WHERE name = 'Ученик'"
        role = await self._db_adapter.execute(query)
        role = role[0][0]
        query = 'SELECT COUNT(users.id) FROM users LEFT JOIN students_classes ON users.id = students_classes.student ' \
                'WHERE users.role = %s ' \
                'AND users.id NOT IN (SELECT student FROM students_classes)'
        res = await self._db_adapter.execute(query, role)
        res = res[0][0]
        return res, role

    async def get_students_list(self, page) -> (list, int):
        st_count, role = await self._get_students_info()
        start, end = get_page_offset(page, self.PER_PAGE)
        query = 'SELECT id, name, tg_id FROM users WHERE role = %s LIMIT %s OFFSET %s'
        res = await self._db_adapter.execute(query, role, self.PER_PAGE, start)
        return res, math.ceil(st_count / self.PER_PAGE)

    async def assign_student_to_class(self, student, klass):
        query = 'INSERT INTO students_classes ("student", "class_id") VALUES (%s, %s)'
        await self._db_adapter.execute_commit(query, student, klass)

    async def move_student_to_class(self, student, klass):
        query = 'UPDATE students_classes SET class_id = %s WHERE student = %s'
        await self._db_adapter.execute_commit(query, klass, student)

    async def create_study_plan(self, name, daterange):
        query = 'INSERT INTO study_plan ("name", "date") VALUES (%s, %s)'
        await self._db_adapter.execute_commit(query, name, daterange)

    async def add_to_study_plan(self, study_plan, subject, hours):
        query = 'INSERT INTO plan_subjects ("plan", "subject", "quantity") VALUES (%s, %s, %s)'
        await self._db_adapter.execute_commit(query, study_plan, subject, hours)

    async def get_plans_count(self) -> list:
        query = 'SELECT COUNT(id) FROM study_plan'
        res = await self._db_adapter.execute(query)
        res = res[0][0]
        return res

    async def get_plans_list(self, page) -> (list, int):
        p_count = await self.get_plans_count()
        query = 'SELECT id, name, date FROM study_plan LIMIT %s OFFSET %s'
        start, end = get_page_offset(page, self.PER_PAGE)
        res = await self._db_adapter.execute(query, self.PER_PAGE, start)
        return res, math.ceil(p_count / self.PER_PAGE)

    async def create_payment(self, klass, payment, desc) -> int:
        query = 'INSERT INTO payments("class_id", "payment_per_student", "desc") VALUES (%s, %s, %s) RETURNING id'
        res = await self._db_adapter.execute_commit_return(query, klass, payment, desc)
        data = res[0][0]
        return data

    async def paid_for_payment(self, payment, amount):
        query = 'INSERT INTO paided("payment", "amount") VALUES (%s, %s)'
        await self._db_adapter.execute_commit(query, payment, amount)

    async def get_plan_subjects(self, plan) -> list:
        query = 'SELECT subject, quantity FROM plan_subjects WHERE plan = %s'
        res = await self._db_adapter.execute(query, plan)
        return res

    async def get_plan_view(self, plan) -> list:
        query = 'SELECT "date" FROM study_plan WHERE id = %s'
        res = await self._db_adapter.execute(query, plan)
        res = res[0][0]
        return res

    async def generate_schedule(self, date, time, subject, plan, klass, teacher):
        query = 'INSERT INTO schedule ("date", "time", "subject", "plan", "class", "teacher") ' \
                'VALUES (%s, %s, %s, %s, %s, %s)'
        await self._db_adapter.execute_commit(query, date, time, subject, plan, klass, teacher)

    async def get_teachers(self) -> list:
        query = "SELECT users.id, roles.permissions FROM users JOIN roles ON users.role = roles.id"
        res = await self._db_adapter.execute(query)
        return res

    async def get_teachers_info(self):
        role_perm = get_role_data('teacher')
        query = 'SELECT id FROM roles WHERE permissions = %s'
        roles_data = await self._db_adapter.execute(query, role_perm)
        roles_q = ""
        roles_arr = []
        for role in roles_data:
            roles_arr.append(role[0])
            roles_q += "%s,"
        roles_q = roles_q[:-1]
        query = f'SELECT COUNT(id) FROM users WHERE role IN ({roles_q})'
        res = await self._db_adapter.execute(query, roles_arr)
        res = res[0][0]
        return res, roles_arr, roles_q

    async def get_teachers_by_page(self, page: int):
        t_count, roles_arr, roles_q = await self.get_teachers_info()
        start, end = get_page_offset(page, self.PER_PAGE)
        query = f'SELECT users.id, users.name, users.tg_id FROM users ' \
                'JOIN roles ON users.role = roles.id WHERE roles.id IN ({roles_q}) LIMIT %s OFFSET %s'
        res = await self._db_adapter.execute(query, roles_arr, self.PER_PAGE, start)
        return res, math.ceil(t_count / self.PER_PAGE)
