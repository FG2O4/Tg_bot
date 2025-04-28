from aiogram.fsm.state import StatesGroup, State


class ExamState(StatesGroup):

    name = State()
    subject = State()


class ExamToClassState(StatesGroup):
    exam = State()
    klass = State()
    date = State()


class ClassesView(StatesGroup):
    klass = State()


class ExamMarksState(StatesGroup):
    exam = State()
    student = State()
    mark = State()


class SubjectMarksState(StatesGroup):
    schedule = State()
    student = State()
    mark = State()
