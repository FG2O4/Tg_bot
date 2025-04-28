from aiogram.filters.callback_data import CallbackData


students_prefix = "students_pagination"
classes_prefix = 'classes_pagination'
students_non_class_prefix = 'students_non_pagination'
study_plan_prefix = 'study_plan_pagination'
teachers_prefix = 'teachers_pagination'


class StudentsPagination(CallbackData, prefix=students_prefix):

    page: int


class ClassesPagination(CallbackData, prefix=classes_prefix):

    page: int


class StudentsNonClassPagination(CallbackData, prefix=students_non_class_prefix):

    page: int


class StudyPlansPagination(CallbackData, prefix=study_plan_prefix):

    page: int


class TeachersPagination(CallbackData, prefix=teachers_prefix):

    page: int
