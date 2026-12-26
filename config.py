# Shadow XForward | 𝙇𝙤𝙧𝙙 𝙎𝙝𝙖𝙙𝙤𝙬
# GitHub: https://github.com/Shadow100x

from os import environ 

class Config:
    API_ID = int(environ.get("API_ID", ""))
    API_HASH = environ.get("API_HASH", "")
    BOT_TOKEN = environ.get("BOT_TOKEN", "") 
    BOT_SESSION = environ.get("BOT_SESSION", "shadowbot") 
    DATABASE_URI = environ.get("DATABASE_URI", "")
    DATABASE_NAME = environ.get("DATABASE_NAME", "shadow-xforward")
    LOG_CHANNEL = int(environ.get("LOG_CHANNEL") or 0)   # 0 = no logs
    BOT_OWNER = int(environ.get("BOT_OWNER", ""))
    BATCH_DELAY = 10   # default, changed in /settings
    BATCH_SIZE = 100   # default, changed in /settings

class temp(object): 
    lock = {}
    CANCEL = {}
    PAUSE = {}
    LIVE = {}
    forwardings = 0
    BANNED_USERS = []
    IS_FRWD_CHAT = []

