from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def language_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="English", callback_data="lang:en"),
        InlineKeyboardButton(text="বাংলা", callback_data="lang:bn")
    ]])

def promise_keyboard(pid: int, lang: str):
    labels = {"en": ("Confirm", "Done", "Snooze 1d"), "bn": ("নিশ্চিত", "সম্পন্ন", "১ দিন পিছিয়ে দিন")}
    a, b, c = labels.get(lang, labels["en"])
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=a, callback_data=f"confirm:{pid}")],
        [InlineKeyboardButton(text=b, callback_data=f"done:{pid}")],
        [InlineKeyboardButton(text=c, callback_data=f"snooze:{pid}")]
    ])
