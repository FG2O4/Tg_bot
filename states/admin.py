from aiogram.fsm.state import StatesGroup, State


class StudentToClassState(StatesGroup):

    student = State()
    klass = State()


class StudentToNewClassState(StatesGroup):

    student = State()
    klass = State()


class StudyPlanState(StatesGroup):

    daterange = State()
    name = State()


class AddToStudyPlanState(StatesGroup):

    plan = State()
    subject = State()
    hours = State()


class PaymentState(StatesGroup):

    klass = State()
    payment = State()
    desc = State()


class GenScheduleState(StatesGroup):

    plan = State()
    klass = State()
    teacher = State()
