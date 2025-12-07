import asyncio
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.filters import Command
from aiogram.enums import ParseMode
from utils.bot import Bot
from utils.objects import User, Chat, Message, WaitRequest
from typing import Dict
import random

bot = Bot()

async def main_menu(chat:Chat):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="START", callback_data="start_0")]])
    await chat.answer(f"Привет, {chat.user.name}!", keyboard=keyboard)

async def move_menu(bot:Bot, chat:Chat):
    term, definition = random.choice(list(chat.stack.items()))
    if (isinstance(definition, list)):
        last = definition.copy()
        definition = random.choice(definition)
        last.pop(last.index(definition))
        if (len(last) == 1): chat.stack[term] = last[0]
        else: chat.stack[term] = last
    else: del chat.stack[term]
    text = f"<b><i>{term} - это...</i></b>"
    definitions = []
    while (len(definitions) < 3):
        tmp = random.choice(list(bot.all_terms.values()))
        if (isinstance(tmp, list)): tmp = random.choice(tmp)
        if (tmp not in definitions and tmp != definition):
            definitions.append(tmp)
    definitions.append(definition)
    random.shuffle(definitions)
    buttons = []
    alphabet = "абвг"
    for i, item in enumerate(definitions):
        letter = list(alphabet.upper())[i]
        text += f"\n<b>{letter})</b> {item}"
        buttons.append(InlineKeyboardButton(text=letter, callback_data=f"response_{i}"))
    keyboard = InlineKeyboardMarkup(inline_keyboard=[buttons])
    chat.wait_request = WaitRequest(definition, definitions.index(definition))
    await chat.answer(text, keyboard=keyboard)
    if (len(chat.stack) == 0): chat.stack = bot.all_terms.copy()

async def inter_menu(chat:Chat, is_correct:bool, correct_answer:str = None):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="NEXT", callback_data="next_0")],
        [InlineKeyboardButton(text="FINISH", callback_data="finish_0")]])
    if (is_correct): await chat.answer("<b>Верно!</b>", keyboard=keyboard)
    else: await chat.answer(f"<b>Неверно!\n<i>Правильный ответ:</i></b> {correct_answer}", keyboard=keyboard)

async def result_menu(chat:Chat):
    whole = chat.statistics.correct_answers_count + chat.statistics.uncorrect_answers_count
    text = f"<b><i>Результаты:</i>"
    percent = chat.statistics.get_percent(chat.statistics.correct_answers_count, whole)
    text += f"\nПравильные ответы: {chat.statistics.correct_answers_count} <u>({percent}%)</u>"
    percent = chat.statistics.get_percent(chat.statistics.uncorrect_answers_count, whole)
    text += f"\nНеправильные ответы:</b> {chat.statistics.uncorrect_answers_count} <u>({percent}%)</u>"
    chat.statistics.reset()
    await chat.answer(text)

@bot.message_handler(Command("start"))
async def start_cmd(bot:Bot, chat:Chat, message:Message):
    await move_menu(bot, chat)
    await chat.last_message.delete()

@bot.callback_handler()
async def buttons(bot:Bot, chat:Chat, callback):
    command, index = callback.data.split("_")
    if (command in ["start", "next"]):
        await move_menu(bot, chat)
    elif (command == "finish"):
        await result_menu(chat)
    elif (command == "response"):
        if (chat.wait_request != None):
            if (int(index) == chat.wait_request.index):
                chat.statistics.correct_answers_count += 1
                await inter_menu(chat, True)
            else:
                chat.statistics.uncorrect_answers_count += 1
                await inter_menu(chat, False, correct_answer=chat.wait_request.answer)

async def main():
    await bot.start()

if __name__ == "__main__":
    asyncio.run(main())
