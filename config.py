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
    UPI_ID = environ.get("UPI_ID", "")   # empty = no UPI button
    PREMIUM_PIC = environ.get("PREMIUM_PIC", "")   # image link for /premium
    PICS_URL = environ.get("PICS_URL", "https://api.aniwallpaper.workers.dev/random?type=girl").split()   # new picture each time
    WELCOME_PICS = environ.get("WELCOME_PICS", "https://graph.org/file/56b5deb73f3b132e2bb73.jpg https://graph.org/file/5303692652d91d52180c2.jpg https://graph.org/file/425b6f46efc7c6d64105f.jpg https://graph.org/file/876867e761c6c7a29855b.jpg").split()   # backup pictures
    BOT_OWNER = int(environ.get("BOT_OWNER", ""))
    BATCH_DELAY = 10   # default, changed in /settings
    BATCH_SIZE = 100   # default, changed in /settings

class temp(object): 
    lock = {}
    CANCEL = {}
    PAUSE = {}
    LIVE = {}
    ROOT = set()   # help menus opened from the start screen
    VIA = {}       # settings opened from another menu -> where Back leads
    SOLO = set()   # menus opened by their own command
    forwardings = 0
    BANNED_USERS = []
    IS_FRWD_CHAT = []

