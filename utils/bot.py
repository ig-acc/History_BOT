from loguru import logger
import aiogram
from aiogram.dispatcher.event.handler import CallbackType
from typing import Any, Callable, Dict, Optional, List
from aiogram.client.default import DefaultBotProperties
from .config import Config
from . import objects

class Bot():
    def __init__(self):
        cfg = Config.Load()
        self.bot:aiogram.Bot = aiogram.Bot(cfg.bot_token, default=DefaultBotProperties(parse_mode="HTML"))
        self.dispatcher:aiogram.Dispatcher = aiogram.Dispatcher()
        self.chats:objects.ChatsHolder = objects.ChatsHolder()
        self.all_terms:Dict[str, str] = cfg.data.copy()

    async def start(self):
        logger.info(f"Bot started")
        await self.dispatcher.start_polling(self.bot)

    async def get_chat(self, user_id:str):
        chat = [chat for chat in self.chats if (chat.user.id == user_id)]
        if (len(chat) != 0): return chat[0], self.chats.index(chat[0])
        else: return None

    def message_handler(self, *filters:CallbackType, **kwargs:Any) -> Callable[[CallbackType], CallbackType]:
        def decorator(callback:CallbackType) -> CallbackType:
            async def wrapper(message:aiogram.types.Message):
                logger.info(f"User [{message.from_user.id}] send message: {message.text}")
                self.chats.add(objects.Chat(message, self.bot))
                chat = self.chats.get(lambda chat: chat.user.id == message.from_user.id)[0]
                msg = objects.Message(message)
                chat.last_message = msg
                return await callback(self, chat, msg)
            self.dispatcher.message.register(wrapper, *filters, **kwargs)
            return callback
        return decorator
    
    def callback_handler(self, *filters:CallbackType, **kwargs:Any) -> Callable[[CallbackType], CallbackType]:
        def decorator(callback:CallbackType) -> CallbackType:
            async def wrapper(query_callback:Any):
                logger.info(f"User [{query_callback.from_user.id}] handle callback: {query_callback.data}")
                chat = self.chats.get(lambda chat: chat.user.id == query_callback.from_user.id)[0]
                return await callback(self, chat, query_callback)
            self.dispatcher.callback_query.register(wrapper, *filters, **kwargs)
            return callback
        return decorator
