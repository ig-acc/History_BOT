from typing import List, Dict
from .config import Config
import aiogram

class Statistics():
    def __init__(self):
        self.correct_answers_count:int = 0
        self.uncorrect_answers_count:int = 0
    
    def reset(self):
        self.__init__()

    def get_percent(self, part:int, whole:int):
        return round((part/whole)*100, 2)

class User():
    def __init__(self, id:str, name:str):
        self.id = id
        self.name = name

    @staticmethod
    def Inject(user:aiogram.types.User):
        return User(user.id, user.first_name)

class WaitRequest():
    def __init__(self, answer, index):
        self.answer = answer
        self.index = index

class Message():
    def __init__(self, message:aiogram.types.Message):
        self.text = message.text
        self.message = message

    async def delete(self):
        await self.message.bot.delete_message(
            chat_id=self.message.chat.id,
            message_id=self.message.message_id)

class Chat():
    def __init__(self, message:aiogram.types.Message, bot:aiogram.Bot):
        cfg = Config.Load()
        self.id:str = message.chat.id
        self.bot:aiogram.Bot = bot
        self.user:User = User.Inject(message.from_user)
        self.focused_message:aiogram.types.Message = None
        self.last_message:aiogram.types.Message = None
        self.wait_request:WaitRequest = None
        self.stack:Dict[str, str] = cfg.data.copy()
        self.statistics:Statistics = Statistics()

    async def answer(self, text:str, keyboard:aiogram.types.InlineKeyboardMarkup = None):
        if (self.focused_message): self.focused_message = await self.focused_message.edit_text(text, reply_markup=keyboard)
        else: self.focused_message = await self.bot.send_message(self.id, text, reply_markup=keyboard)

class ChatsHolder():
    def __init__(self):
        self.list:List[Chat] = []

    def add(self, chat:Chat) -> None:
        if (chat.id not in [chat.id for chat in self.list]):
            self.list.append(chat)

    def get(self, *filters) -> Chat:
        result = []
        for chat in self.list:
            is_correct = True
            for filter in filters:
                if (not filter(chat)):
                    is_correct = False
                    break
            if (is_correct): result.append(chat)
        return result
