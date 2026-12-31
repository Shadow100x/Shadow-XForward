# Shadow XForward | 𝙇𝙤𝙧𝙙 𝙎𝙝𝙖𝙙𝙤𝙬
# GitHub: https://github.com/Shadow100x

from pyrogram.types import LinkPreviewOptions
from pyrogram.enums import ButtonStyle
import os
import sys
import asyncio 
import random
import string
import html
from datetime import datetime, timedelta, timezone
from database import Db, db
from config import Config, temp
from script import Script
from .dashboard import show_help
from .premium import add_referral
from pyrogram import Client, filters, enums
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, InputMediaDocument, InputMediaPhoto, ReplyParameters
import psutil
import time as time
from os import environ, execle, system

START_TIME = time.time()

main_buttons = [[
    InlineKeyboardButton('❣️ ᴅᴇᴠᴇʟᴏᴘᴇʀ ❣️', url='https://t.me/LordShadow10x')
],[
    InlineKeyboardButton('🔍 sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ', url='https://t.me/CineVerseSupport'),
    InlineKeyboardButton('🤖 ᴜᴘᴅᴀᴛᴇ ᴄʜᴀɴɴᴇʟ', url='https://t.me/CineVerseUpdates10x')
],[
    InlineKeyboardButton('💝 sᴜʙsᴄʀɪʙᴇ ᴍʏ ʏᴏᴜᴛᴜʙᴇ ᴄʜᴀɴɴᴇʟ', url='https://youtube.com/@cinephilesverse')
],[
    InlineKeyboardButton('👨‍💻 ʜᴇʟᴘ', callback_data='help', style=ButtonStyle.PRIMARY),
    InlineKeyboardButton('💁 ᴀʙᴏᴜᴛ', callback_data='about#start', style=ButtonStyle.PRIMARY)
],[
    InlineKeyboardButton('⚙ sᴇᴛᴛɪɴɢs', callback_data='dash#start', style=ButtonStyle.PRIMARY)
]]

@Client.on_message(filters.private & filters.command(['start']))
async def start(client, message):
    user = message.from_user
    if not await db.is_user_exist(user.id):
        await db.add_user(user.id, user.first_name)
        parts = message.text.split()
        if len(parts) > 1 and parts[1].startswith('ref_') and parts[1][4:].isdigit():
            await add_referral(client, user.id, int(parts[1][4:]))
        await log_new_user(client, user)
    await send_start(client, message.chat.id, user.first_name, message.id)

def start_text(name):
    hour = datetime.now(timezone(timedelta(hours=5, minutes=30))).hour   # India time
    if hour < 12:
        greeting = "ɢᴏᴏᴅ ᴍᴏʀɴɪɴɢ 🌞"
    elif hour < 17:
        greeting = "ɢᴏᴏᴅ ᴀғᴛᴇʀɴᴏᴏɴ 🌓"
    elif hour < 21:
        greeting = "ɢᴏᴏᴅ ᴇᴠᴇɴɪɴɢ 🌘"
    else:
        greeting = "ɢᴏᴏᴅ ɴɪɢʜᴛ 🌑"
    return Script.START_TXT.format(html.escape(name), greeting)

def welcome_picture():
    """The same logic as DreamXBotz."""
    if len(Config.WELCOME_PICS) == 1:
        return Config.WELCOME_PICS[0]
    try:
        mix = ''.join(random.choices(string.ascii_letters + string.digits, k=6))
        return f"{random.choice(Config.PICS_URL)}?r={mix}"
    except Exception:
        return random.choice(Config.WELCOME_PICS)

async def send_start(client, chat_id, name, reply_to=None):
    """Welcome message with a random picture when WELCOME_PICS is set."""
    markup = InlineKeyboardMarkup(main_buttons)
    text = start_text(name)
    reply = ReplyParameters(message_id=reply_to) if reply_to else None
    picture = welcome_picture()
    try:
        await client.send_photo(chat_id, picture, caption=text, reply_markup=markup,
                                reply_parameters=reply, parse_mode=enums.ParseMode.HTML)
    except Exception as e:
        print(f"Welcome picture failed: {picture} -> {type(e).__name__}: {e}", flush=True)
        await client.send_message(chat_id, text, reply_markup=markup, reply_parameters=reply)

async def swap(query, text, buttons):
    """Change the screen whether or not it has a picture."""
    markup = InlineKeyboardMarkup(buttons)
    if query.message.photo:
        await query.message.edit_caption(text, reply_markup=markup)
    else:
        await query.message.edit_text(text, reply_markup=markup, link_preview_options=LinkPreviewOptions(is_disabled=True))

def origin(query):
    """Where this screen was opened: '#start', '#menu', '#cmd' or ''."""
    _, mark, source = query.data.partition('#')
    return mark + source

def stats_buttons(tail):
    system = InlineKeyboardButton('System Stats ✨️', callback_data='systm_sts' + tail)
    close = [InlineKeyboardButton('✖️ Close', callback_data='close_btn', style=ButtonStyle.DANGER)]
    if tail == '#cmd':      # opened with /stats
        return [[system], close]
    if tail == '#menu':     # opened from the help menu
        return [[InlineKeyboardButton('• Bᴀᴄᴋ', callback_data='menu#home'), system], close]
    return [[InlineKeyboardButton('• Bᴀᴄᴋ', callback_data='about' + tail), system]]

@Client.on_message(filters.private & filters.command(['stats']))
async def stats_command(client, message):
    users_count, bots_count = await db.total_users_bots_count()
    forwardings = await db.forwad_count()
    upt = await get_bot_uptime(START_TIME)
    buttons = stats_buttons('#cmd')
    await message.reply_text(
        text=Script.STATUS_TXT.format(upt, users_count, bots_count, forwardings),
        reply_markup=InlineKeyboardMarkup(buttons))

@Client.on_message(filters.private & filters.command(['help']))
async def help_command(client, message):
    await show_help(client, message.from_user.id, reply_to=message.id)

@Client.on_message(filters.private & filters.command(['restart']) & filters.user(Config.BOT_OWNER))
async def restart(client, message):
    msg = await message.reply_text(text="<i>Restarting...</i>")
    await asyncio.sleep(5)
    await msg.edit("<i>Server restarted successfully ✅</i>")
    system("git pull -f && pip3 install --no-cache-dir -r requirements.txt")
    execle(sys.executable, sys.executable, "main.py", environ)

@Client.on_callback_query(filters.regex(r'^help'))
async def helpcb(bot, query):
    await query.answer()
    # "help" is only pressed on the start screen
    await show_help(bot, query.from_user.id, query.message, from_start=True)

@Client.on_callback_query(filters.regex(r'^how_to_use'))
async def how_to_use(bot, query):
    buttons = [[InlineKeyboardButton('• Bᴀᴄᴋ', callback_data='menu#home')]]
    reply_markup = InlineKeyboardMarkup(buttons)
    await query.message.edit_text(
        text=Script.HOW_USE_TXT,
        reply_markup=reply_markup,
        link_preview_options=LinkPreviewOptions(is_disabled=True)
    )

@Client.on_callback_query(filters.regex(r'^back'))
async def back(client, query):
    await query.answer()
    name = query.from_user.first_name
    if query.message.photo:   # a fresh picture each time
        picture = welcome_picture()
        try:
            return await query.message.edit_media(InputMediaPhoto(picture, caption=start_text(name)),
                                                  reply_markup=InlineKeyboardMarkup(main_buttons))
        except Exception as e:
            print(f"Welcome picture failed: {picture} -> {type(e).__name__}: {e}", flush=True)
            return await swap(query, start_text(name), main_buttons)
    await query.message.delete()
    await send_start(client, query.from_user.id, name)

@Client.on_callback_query(filters.regex(r'^about'))
async def about(bot, query):
    tail = origin(query)
    await swap(query, Script.ABOUT_TXT, [[
        InlineKeyboardButton('• Bᴀᴄᴋ', callback_data='back' if tail else 'menu#home'),
        InlineKeyboardButton('Stats ✨️', callback_data='status' + tail)]])

@Client.on_callback_query(filters.regex(r'^status'))
async def status(bot, query):
    tail = origin(query)
    users_count, bots_count = await db.total_users_bots_count()
    forwardings = await db.forwad_count()
    upt = await get_bot_uptime(START_TIME)
    await swap(query, Script.STATUS_TXT.format(upt, users_count, bots_count, forwardings), stats_buttons(tail))

@Client.on_callback_query(filters.regex(r'^systm_sts'))
async def sys_status(bot, query):
    buttons = [[InlineKeyboardButton('• Bᴀᴄᴋ', callback_data='status' + origin(query))]]
    ram = psutil.virtual_memory().percent
    cpu = psutil.cpu_percent()
    disk_usage = psutil.disk_usage('/')
    total_space = disk_usage.total / (1024**3)  # Convert to GB
    used_space = disk_usage.used / (1024**3)    # Convert to GB
    free_space = disk_usage.free / (1024**3)
    text = f"""
╔════❰ sᴇʀᴠᴇʀ sᴛᴀᴛs  ❱═❍⊱❁۪۪
║╭━━━━━━━━━━━━━━━➣
║┣⪼ <b>ᴛᴏᴛᴀʟ ᴅɪsᴋ sᴘᴀᴄᴇ</b>: <code>{total_space:.2f} GB</code>
║┣⪼ <b>ᴜsᴇᴅ</b>: <code>{used_space:.2f} GB</code>
║┣⪼ <b>ꜰʀᴇᴇ</b>: <code>{free_space:.2f} GB</code>
║┣⪼ <b>ᴄᴘᴜ</b>: <code>{cpu}%</code>
║┣⪼ <b>ʀᴀᴍ</b>: <code>{ram}%</code>
║╰━━━━━━━━━━━━━━━➣
╚══════════════════❍⊱❁۪۪
"""
    await swap(query, text, buttons)

async def get_bot_uptime(start_time):
    # Calculate the uptime in seconds
    uptime_seconds = int(time.time() - start_time)
    uptime_minutes = uptime_seconds // 60
    uptime_hours = uptime_minutes // 60
    uptime_days = uptime_hours // 24
    uptime_weeks = uptime_days // 7
    uptime_string = ""
    if uptime_hours != 0:
        uptime_string += f" {uptime_hours % 24}H"
    if uptime_minutes != 0:
        uptime_string += f" {uptime_minutes % 60}M"
    uptime_string += f" {uptime_seconds % 60} Sec"
    return uptime_string   

