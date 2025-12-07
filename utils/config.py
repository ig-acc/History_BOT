from json import load
from dotenv import load_dotenv
from typing import Dict
import os

_instance = None

class Config():
    def __init__(self):
        self.bot_token:str = None
        self.data:Dict[str, str] = None

    @staticmethod
    def Load():
        global _instance
        if _instance is None:
            load_dotenv()
            _instance = Config()
            _instance.bot_token = os.getenv("BOT_TOKEN")
            with open("./data.json", "r+", encoding="utf-8") as file:
                _instance.data = load(file)
        return _instance
    