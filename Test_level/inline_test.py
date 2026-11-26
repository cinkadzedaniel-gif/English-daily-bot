
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def A1_1():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="A) am", callback_data="1")],
            [InlineKeyboardButton(text="B) is", callback_data="2")],
            [InlineKeyboardButton(text="C) are", callback_data="2")],
            [InlineKeyboardButton(text="D) be", callback_data="2")],
        ]
    )


def A1_2():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="A) Does", callback_data="2")],
            [InlineKeyboardButton(text="B) Are", callback_data="2")],
            [InlineKeyboardButton(text="C) Do", callback_data="1")],
            [InlineKeyboardButton(text="D) Is", callback_data="2")],
        ]
    )


def A1_3():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="A) is", callback_data="2")],
            [InlineKeyboardButton(text="B) are", callback_data="1")],
            [InlineKeyboardButton(text="C) am", callback_data="2")],
            [InlineKeyboardButton(text="D) be", callback_data="2")],
        ]
    )


def A2_1():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="A) go", callback_data="2")],
            [InlineKeyboardButton(text="B) goes", callback_data="2")],
            [InlineKeyboardButton(text="C) went", callback_data="1")],
            [InlineKeyboardButton(text="D) going", callback_data="2")],
        ]
    )


def A2_2():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="A) tall", callback_data="2")],
            [InlineKeyboardButton(text="B) taller", callback_data="1")],
            [InlineKeyboardButton(text="C) tallest", callback_data="2")],
            [InlineKeyboardButton(text="D) more tall", callback_data="2")],
        ]
    )


def A2_3():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="A) watched", callback_data="2")],
            [InlineKeyboardButton(text="B) were watching", callback_data="1")],
            [InlineKeyboardButton(text="C) are watching", callback_data="2")],
            [InlineKeyboardButton(text="D) watch", callback_data="2")],
        ]
    )


def B1_1():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="A) have", callback_data="1")],
            [InlineKeyboardButton(text="B) had", callback_data="2")],
            [InlineKeyboardButton(text="C) will have", callback_data="2")],
            [InlineKeyboardButton(text="D) having", callback_data="2")],
        ]
    )


def B1_2():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="A) for", callback_data="2")],
            [InlineKeyboardButton(text="B) since", callback_data="1")],
            [InlineKeyboardButton(text="C) during", callback_data="2")],
            [InlineKeyboardButton(text="D) from", callback_data="2")],
        ]
    )


def B1_3():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="A) His parents told him to.", callback_data="2")],
            [InlineKeyboardButton(text="B) He worked at a hospital.", callback_data="2")],
            [InlineKeyboardButton(text="C) He volunteered at a technology centre.", callback_data="1")],
            [InlineKeyboardButton(text="D) He wanted to become a teacher.", callback_data="2")],
        ]
    )


def B2_1():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="A) started", callback_data="2")],
            [InlineKeyboardButton(text="B) has started", callback_data="2")],
            [InlineKeyboardButton(text="C) had started", callback_data="1")],
            [InlineKeyboardButton(text="D) was starting", callback_data="2")],
        ]
    )


def B2_2():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="A) be", callback_data="2")],
            [InlineKeyboardButton(text="B) being", callback_data="1")],
            [InlineKeyboardButton(text="C) was", callback_data="2")],
            [InlineKeyboardButton(text="D) to be", callback_data="2")],
        ]
    )


def B2_3():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="A) would go", callback_data="2")],
            [InlineKeyboardButton(text="B) will go", callback_data="2")],
            [InlineKeyboardButton(text="C) would have gone", callback_data="1")],
            [InlineKeyboardButton(text="D) went", callback_data="2")],
        ]
    )


def C1_1():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="A) I had left", callback_data="2")],
            [InlineKeyboardButton(text="B) had I left", callback_data="1")],
            [InlineKeyboardButton(text="C) I left", callback_data="2")],
            [InlineKeyboardButton(text="D) did I leave", callback_data="2")],
        ]
    )


def C1_2():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="A) but", callback_data="2")],
            [InlineKeyboardButton(text="B) rather", callback_data="1")],
            [InlineKeyboardButton(text="C) instead", callback_data="2")],
            [InlineKeyboardButton(text="D) although", callback_data="2")],
        ]
    )


def C1_3():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="A) It was introduced too late.", callback_data="2")],
            [InlineKeyboardButton(text="B) It was too expensive to implement.", callback_data="2")],
            [InlineKeyboardButton(text="C) It failed to address the root causes of the problem.", callback_data="1")],
            [InlineKeyboardButton(text="D) It was unpopular from the beginning.", callback_data="2")],
        ]
    )
