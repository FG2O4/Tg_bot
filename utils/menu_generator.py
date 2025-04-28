import abc
from typing import Type

from aiogram.filters.callback_data import CallbackData
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from abc import ABC, abstractmethod

from callbacks.menu import StudentsPagination


class Keyboard(ABC):

    @abstractmethod
    def add_button(self, button: str, **kwargs):
        pass

    @abstractmethod
    def get_keyboard(self):
        pass


class BigKeyboard(Keyboard):

    def __init__(self, *args: str):
        self._keyboard = [[KeyboardButton(text=arg) for arg in args]]

    def add_buttons(self, buttons: list[str]):
        self.add_button(buttons[0], new_line=True)
        for i in range(1, len(buttons)):
            self.add_button(buttons[i])

    def add_button(self, button: str, **kwargs):
        if 'new_line' in kwargs.keys() and kwargs['new_line']:
            self._keyboard.append([])
        line = len(self._keyboard) - 1
        self._keyboard[line].append(KeyboardButton(text=button))

    def get_keyboard(self):
        return ReplyKeyboardMarkup(keyboard=self._keyboard, resize_keyboard=True)


class InlineKeyboard(Keyboard):

    def __init__(self, buttons: list, actions: list[dict], row_width=2):

        count = min(len(buttons), len(actions))
        inline_k = []
        for i in range(count):
            inline_k.append(InlineKeyboardButton(text=buttons[i], **actions[i]))
        self._keyboard = InlineKeyboardMarkup(row_width=row_width, inline_keyboard=[inline_k])

    def add_button(self, button: str, **kwargs):
        if 'new_line' in kwargs.keys() and kwargs['new_line']:
            self._keyboard.inline_keyboard.append([InlineKeyboardButton(text=button, **kwargs)])
        else:
            self._keyboard.inline_keyboard[len(self._keyboard.inline_keyboard) - 1].append(InlineKeyboardButton(text=button, **kwargs))

    @staticmethod
    def generate_menu_by_lines(data, button_index=1, data_index=0, columns=2):
        k = InlineKeyboard([], [])
        for i in range(0, len(data), columns):
            k.add_button(str(data[i][button_index]), callback_data=str(data[i][data_index]), new_line=True)
            for j in range(1, min(columns, len(data))):
                try:
                    k.add_button(str(data[i + j][button_index]), callback_data=str(data[i + j][data_index]))
                except IndexError:
                    break
        return k

    @staticmethod
    def generate_paged_menu_by_lines(data, page_callbacks: Type[CallbackData], page: int, pages_number: int,
                                     button_index=1, data_index=0, columns=3):
        k = InlineKeyboard.generate_menu_by_lines(data, button_index, data_index, columns)
        k.add_button("Страницы", callback_data='-', new_line=True)
        need_new_line = True
        if page > 1:
            k.add_button("Назад", callback_data=page_callbacks(page=page-1).pack(), new_line=True)
            need_new_line = False
        k.add_button(str(page) + "/" + str(pages_number), callback_data='-', new_line=need_new_line)
        if page < pages_number:
            k.add_button("Далее", callback_data=page_callbacks(page=page+1).pack())
        return k

    def get_keyboard(self):
        return self._keyboard
