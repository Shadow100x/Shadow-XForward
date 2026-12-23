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
    BOT_OWNER = int(environ.get("BOT_OWNER", ""))
    BATCH_DELAY = int(environ.get("BATCH_DELAY", "10"))
    BATCH_SIZE = min(max(int(environ.get("BATCH_SIZE", "100")), 1), 100)

class temp(object): 
    lock = {}
    CANCEL = {}
    forwardings = 0
    BANNED_USERS = []
    IS_FRWD_CHAT = []

