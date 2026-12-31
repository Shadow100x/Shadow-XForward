# Shadow XForward | 𝙇𝙤𝙧𝙙 𝙎𝙝𝙖𝙙𝙤𝙬
# GitHub: https://github.com/Shadow100x

from pyrogram.types import LinkPreviewOptions
from pyrogram.enums import ButtonStyle
import os
import sys 
import math
import time, re
import asyncio 
import logging
import random
from .utils import STS
from . import transform
from .premium import is_premium, FREE
from pyrogram.errors import ChatForwardsRestricted
from database import Db, db
from .test import CLIENT, get_client, iter_messages
from config import Config, temp
from script import Script
from pyrogram import Client, filters 
from pyrogram.errors import FloodWait, MessageNotModified
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery, Message 
from .db import connect_user_db
from pyrogram.types import Message

CLIENT = CLIENT()
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
TEXT = Script.TEXT
PROGRESS = Script.PROGRESS
PROTECTED = "This chat has forwarding disabled by its owner, so these files can't be copied."

class Stopped(Exception):
    """Raised when the user cancels, even in the middle of a wait."""

@Client.on_callback_query(filters.regex(r'^start_public'))
async def pub_(bot, message):
    user = message.from_user.id
    temp.CANCEL[user] = False
    temp.PAUSE[user] = False
    frwd_id = message.data.split("_")[2]
    if temp.lock.get(user) and str(temp.lock.get(user))=="True":
      return await message.answer("Please wait until the previous task is complete.", show_alert=True)
    sts = STS(frwd_id)
    if not sts.verify():
      await message.answer("You are clicking on an old button.", show_alert=True)
      return await message.message.delete()
    i = sts.get(full=True)
    if i.TO in temp.IS_FRWD_CHAT:
      return await message.answer("A task is in progress in the target chat. Please wait until it completes.", show_alert=True)
    m = await msg_edit(message.message, "<code>Verifying your data, please wait...</code>")
    _bot, caption, forward_tag, datas, protect, button = await sts.get_data(user)
    filter = datas['filters']
    max_size = datas['max_size']
    min_size = datas['min_size']
    keyword = datas['keywords']
    exten = datas['extensions']
    keywords = ""
    extensions = ""
    if keyword:
        for key in keyword:
            keywords += f"{key}|"
        keywords  = keywords.rstrip("|")
    else:
        keywords = None
    if exten:
        for ext in exten:
            extensions += f"{ext}|"
        extensions = extensions.rstrip("|")
    else:
        extensions = None
    if not _bot:
      return await msg_edit(m, "<code>You haven't added any bot. Please add a bot using /settings!</code>", wait=True)
    if _bot['is_bot'] == True:
        data = _bot['token']
    else:
        data = _bot['session']
    try:
      il = True if _bot['is_bot'] == True else False
      client = await get_client(data, is_bot=il)
      await client.start()
    except Exception as e:  
      return await m.edit(e)
    await msg_edit(m, "<code>Processing...</code>")
    try: 
       await check_source(client, _bot, sts)
    except:
       await msg_edit(m, f"**The source chat may be a private channel or group. Use a userbot (it must be a member there) or make your [bot](t.me/{_bot['username']}) an admin there.**", retry_btn(frwd_id), True)
       return await stop(client, user)
    try:
       k = await client.send_message(i.TO, "Testing")
       await k.delete()
    except:
       await msg_edit(m, f"**Please make your [userbot / bot](t.me/{_bot['username']}) an admin in the target channel with full permissions.**", retry_btn(frwd_id), True)
       return await stop(client, user)
    user_have_db = False
    dburi = datas['db_uri']
    if dburi is not None:
        connected, user_db = await connect_user_db(user, dburi, i.TO)
        if not connected:
            await msg_edit(m, "<code>Couldn't connect to your database, so duplicates won't be tracked after a restart.</code>")
        else:
            user_have_db = True
    temp.forwardings += 1
    await db.add_frwd(user)
    await send(client, user, "<b>Fᴏʀᴡᴀᴅɪɴɢ sᴛᴀʀᴛᴇᴅ🔥</b>")
    sts.add(time=True)
    # userbot without custom caption/button can send batches with the label hidden
    rules = await transform.load_rules(user)
    plain = not _bot['is_bot'] and not caption and not button and not transform.rewrites(rules)
    start_timing(user, sts, await db.get_configs(user))
    sts.data[sts.id]['bot_copy'] = bool(_bot['is_bot'])
    await apply_free_limit(client, user, sts)
    await msg_edit(m, "<code>Processing...</code>") 
    temp.IS_FRWD_CHAT.append(i.TO)
    temp.lock[user] = locked = True
    dup_files = set()
    if locked:
        try:
          MSG = []
          pling=0
          await edit(user, m, 'ᴘʀᴏɢʀᴇssɪɴɢ', 5, sts)
          async for message in iter_messages(client, chat_id=sts.get("FROM"), limit=sts.get("limit"), offset=sts.get("skip"), filters=filter, max_size=max_size, wait=source_wait(user, m, sts)):
                if await is_cancelled(client, user, m, sts):
                   if user_have_db:
                      await user_db.drop_all()
                      await user_db.close()
                   return
                await hold(user, m, sts)
                # batch settings may have been changed while running
                batch_size, batch = speed_now(user, sts, forward_tag, plain)
                if MSG and (not batch or len(MSG) >= batch_size):
                   await send_batch(user, client, MSG, m, sts, protect, not forward_tag)
                   MSG = []
                if pling %100 == 0: 
                   await edit(user, m, 'ᴘʀᴏɢʀᴇssɪɴɢ', 5, sts)
                pling += 1
                sts.add('fetched')
                if message == "DUPLICATE":
                   sts.add('duplicate')
                   continue
                elif message == "FILTERED":
                   sts.add('filtered')
                   continue 
                elif message.empty or message.service:
                   sts.add('deleted')
                   continue
                elif not transform.passes(rules, message):
                   sts.add('filtered')
                   continue
                elif message.document and await extension_filter(extensions, message.document.file_name):
                   sts.add('filtered')
                   continue 
                elif message.document and await keyword_filter(keywords, message.document.file_name):
                   sts.add('filtered')
                   continue 
                elif message.document and await size_filter(max_size, min_size, message.document.file_size):
                   sts.add('filtered')
                   continue 
                elif message.document and message.document.file_id in dup_files:
                   sts.add('duplicate')
                   continue
                if message.document and datas['skip_duplicate']:
                    dup_files.add(message.document.file_id)
                    if user_have_db:
                        await user_db.add_file(message.document.file_id)
                if batch:
                   MSG.append(message.id)
                   sts.data[sts.id]['pending'] = True
                   if len(MSG) >= batch_size:
                      await send_batch(user, client, MSG, m, sts, protect, not forward_tag)
                      MSG = []
                else:
                   new_caption = custom_caption(message, caption)
                   details = {"msg_id": message.id, "media": media(message), "caption": new_caption, 'button': button, "protect": protect,
                              "rewrite": transform.rewrite(rules, message, new_caption), "is_text": bool(message.text),
                              "preview": rules.get('preview', True)}
                   await copy(user, client, details, m, sts)
                   sts.add('total_files')
                   if _bot['is_bot']:
                      await wait_for(user, 1)
                   else:
                      await pace(user)
          if MSG and not temp.CANCEL.get(user):
             await send_batch(user, client, MSG, m, sts, protect, not forward_tag)
          if temp.CANCEL.get(user):
             raise Stopped
        except Stopped:
            await is_cancelled(client, user, m, sts)
            if user_have_db:
                await user_db.drop_all()
                await user_db.close()
            return
        except Exception as e:
            await msg_edit(m, f'<b>ERROR:</b>\n<code>{e}</code>', wait=True)
            print(e)
            if user_have_db:
                await user_db.drop_all()
                await user_db.close()
            temp.IS_FRWD_CHAT.remove(sts.TO)
            return await stop(client, user)
        temp.IS_FRWD_CHAT.remove(sts.TO)
        await send(client, user, "<b>🎉 Fᴏʀᴡᴀʀᴅɪɴɢ Cᴏᴍᴘʟᴇᴛᴇᴅ</b>")
        await edit(user, m, 'Cᴏᴍᴘʟᴇᴛᴇᴅ', "completed", sts) 
        if user_have_db:
            await user_db.drop_all()
            await user_db.close()
        await stop(client, user)

async def apply_free_limit(client, user, sts):
   d = sts.data[sts.id]
   cap = d['skip'] + FREE['job']
   if d['limit'] > cap and not await is_premium(user):
      d['limit'] = d['total'] = cap
      await send(client, user, f"<b>Free plan: this task covers {FREE['job']:,} messages. See /premium for no limit.</b>")

async def wait_for(user, seconds):
   end = time.time() + seconds
   while True:
      if temp.CANCEL.get(user):
         raise Stopped
      left = end - time.time()
      if left <= 0:
         return
      await asyncio.sleep(min(left, 1))

async def hold(user, m, sts):
   """Stay here while the task is paused."""
   if not temp.PAUSE.get(user):
      return
   started = time.time()
   await edit(user, m, 'ᴘᴀᴜsᴇᴅ', 'paused', sts)
   while temp.PAUSE.get(user):
      await wait_for(user, 1)
   d = sts.data[sts.id]
   d['waited'] = d.get('waited', 0) + time.time() - started
   await edit(user, m, 'ᴘʀᴏɢʀᴇssɪɴɢ', 5, sts)

def source_wait(user, m, sts):
   async def wait(seconds):
      await edit(user, m, 'ᴘʀᴏɢʀᴇssɪɴɢ', seconds, sts)
      await flood_sleep(user, sts, seconds)
      await edit(user, m, 'ᴘʀᴏɢʀᴇssɪɴɢ', 5, sts)
   return wait

async def copy(user, bot, msg, m, sts):
   await hold(user, m, sts)
   try:                               
     if msg.get("rewrite") is not None and msg.get("is_text"):
        await bot.send_message(
              chat_id=sts.get('TO'),
              text=msg["rewrite"],
              link_preview_options=LinkPreviewOptions(is_disabled=not msg["preview"]),
              reply_markup=msg.get('button'),
              protect_content=msg.get("protect"))
     elif msg.get("rewrite") is not None:
        await bot.copy_message(
              chat_id=sts.get('TO'),
              from_chat_id=sts.get('FROM'),
              message_id=msg.get("msg_id"),
              caption=msg["rewrite"],
              reply_markup=msg.get('button'),
              protect_content=msg.get("protect"))
     elif msg.get("media") and msg.get("caption"):
        await bot.send_cached_media(
              chat_id=sts.get('TO'),
              file_id=msg.get("media"),
              caption=msg.get("caption"),
              reply_markup=msg.get('button'),
              protect_content=msg.get("protect"))
     else:
        await bot.copy_message(
              chat_id=sts.get('TO'),
              from_chat_id=sts.get('FROM'),    
              caption=msg.get("caption"),
              message_id=msg.get("msg_id"),
              reply_markup=msg.get('button'),
              protect_content=msg.get("protect"))
   except FloodWait as e:
     await edit(user, m, 'ᴘʀᴏɢʀᴇssɪɴɢ', e.value, sts)
     await flood_sleep(user, sts, e.value)
     await edit(user, m, 'ᴘʀᴏɢʀᴇssɪɴɢ', 5, sts)
     await copy(user, bot, msg, m, sts)
   except ChatForwardsRestricted:
     raise Exception(PROTECTED)
   except Exception as e:
     print(e)
     sts.add('deleted')

async def forward(user, bot, msg, m, sts, protect, hide_tag=False):
   while True:
      await hold(user, m, sts)
      try:
         await bot.forward_messages(
               chat_id=sts.get('TO'),
               from_chat_id=sts.get('FROM'),
               protect_content=protect,
               hide_sender_name=hide_tag,
               message_ids=msg)
         return
      except ChatForwardsRestricted:
         raise Exception(PROTECTED)
      except FloodWait as e:
         await edit(user, m, 'ᴘʀᴏɢʀᴇssɪɴɢ', e.value, sts)
         await flood_sleep(user, sts, e.value)
         await edit(user, m, 'ᴘʀᴏɢʀᴇssɪɴɢ', 5, sts)

def start_timing(user, sts, configs):
   temp.LIVE[user] = {'size': configs.get('batch_size') or Config.BATCH_SIZE,
                      'delay': configs.get('batch_delay') or Config.BATCH_DELAY}
   sts.data[sts.id].update(speed=None, delay=temp.LIVE[user]['delay'], per_msg=0,
      last=time.time(), last_fetched=sts.get('fetched'), waited=0, wake=0)

def speed_now(user, sts, forward_tag, plain):
   """Current batch size and sending mode. Size 1 copies one file at a time."""
   size, delay = temp.LIVE[user]['size'], temp.LIVE[user]['delay']
   batch = forward_tag or (plain and size > 1)
   d = sts.data[sts.id]
   if d['speed'] != (size, delay):
      if batch:
         per_msg = (delay + 1) / size          # seconds per source message
      else:
         per_msg = (1 if sts.get('bot_copy') else delay) + 0.5
      d.update(speed=(size, delay), delay=delay, per_msg=per_msg)
   return size, batch

async def pace(user):
   """Wait for the batch delay; a new delay takes effect during the wait."""
   waited = 0
   while waited < temp.LIVE[user]['delay']:
      step = min(1, temp.LIVE[user]['delay'] - waited)
      await wait_for(user, step)
      waited += step

async def flood_sleep(user, sts, seconds):
   d = sts.data[sts.id]
   d['wake'] = time.time() + seconds
   d['waited'] = d.get('waited', 0) + seconds
   await wait_for(user, seconds)

async def send_batch(user, bot, msg, m, sts, protect, hide_tag):
   await forward(user, bot, msg, m, sts, protect, hide_tag)
   sts.add('total_files', len(msg))
   sts.data[sts.id]['pending'] = False
   await edit(user, m, 'ᴘʀᴏɢʀᴇssɪɴɢ', 5, sts)   # saves resume point
   d = sts.data[sts.id]
   await pace(user)
   d['delay'] = temp.LIVE[user]['delay']
   # learn the real speed, leaving out Telegram's flood waits
   now, done = time.time(), d['fetched'] - d['last_fetched']
   if done > 0:
      sample = max(now - d['last'] - d['waited'], d['delay']) / done
      d['per_msg'] = 0.7 * d['per_msg'] + 0.3 * sample
   d.update(last=now, last_fetched=d['fetched'], waited=0)

async def check_source(client, _bot, sts):
   try:
      await client.get_messages(sts.get("FROM"), sts.get("limit"))
   except Exception:
      if _bot['is_bot']:
         raise
      async for _ in client.get_dialogs():
         pass
      await client.get_messages(sts.get("FROM"), sts.get("limit"))

async def msg_edit(msg, text, button=None, wait=None):
    try:
        return await msg.edit(text, reply_markup=button)
    except MessageNotModified:
        pass 
    except FloodWait as e:
        if wait:
           await asyncio.sleep(e.value)
           return await msg_edit(msg, text, button, wait)

async def edit(user, msg, title, status, sts):
   i = sts.get(full=True)
   status = 'Forwarding' if status == 5 else f"sleeping {status} s" if str(status).isnumeric() else status
   percentage = "{:.0f}".format(float(i.fetched)*100/float(i.total))
   finished = status in ["cancelled", "completed"]
   if finished:
      sts.data[sts.id].setdefault('ended', time.time())
   text = TEXT.format(i.fetched, i.total_files, i.duplicate, i.deleted, i.skip, i.filtered, status.title() if finished else status, percentage, title)
   if not getattr(i, 'pending', False):
      await update_forward(user_id=user, last_id=None, start_time=i.start, limit=i.limit, chat_id=i.FROM, toid=i.TO, forward_id=None, msg_id=msg.id, fetched=i.fetched, deleted=i.deleted, total=i.total_files, duplicate=i.duplicate, skip=i.skip, filterd=i.filtered)
   now = time.time()
   diff = int(now - i.start)
   speed = sts.divide(i.fetched, diff)
   elapsed_time = round(diff) * 1000
   time_to_completion = round(sts.divide(i.total - i.fetched, int(speed))) * 1000
   estimated_total_time = elapsed_time + time_to_completion  
   progress = "●{0}{1}".format(
       ''.join(["●" for i in range(math.floor(int(percentage) / 4))]),
       ''.join(["○" for i in range(24 - math.floor(int(percentage) / 4))]))
   button =  [[InlineKeyboardButton(progress, callback_data=f'fwrdstatus#{status}#{estimated_total_time}#{percentage}#{i.id}', style=ButtonStyle.SUCCESS)]]
   estimated_total_time = TimeFormatter(milliseconds=estimated_total_time)
   estimated_total_time = estimated_total_time if estimated_total_time != '' else '0 s'
   if status in ["cancelled", "completed"]:
      button.append([InlineKeyboardButton('• Cᴏᴍᴘʟᴇᴛᴇᴅ •', url='https://t.me/CineVerseSearch', style=ButtonStyle.SUCCESS)])
   else:
      button.append(control_row(user))
   await msg_edit(msg, text, InlineKeyboardMarkup(button))

def control_row(user):
   toggle = (InlineKeyboardButton('▶️ ʀᴇsᴜᴍᴇ', callback_data='resume_frwd', style=ButtonStyle.SUCCESS) if temp.PAUSE.get(user)
             else InlineKeyboardButton('⏸ ᴘᴀᴜsᴇ', callback_data='pause_frwd', style=ButtonStyle.PRIMARY))
   return [toggle, InlineKeyboardButton('✖️ ᴄᴀɴᴄᴇʟ', callback_data='terminate_frwd', style=ButtonStyle.DANGER)]

async def set_pause(user, paused):
   """Returns False when there is no running task."""
   if not temp.lock.get(user):
      return False
   temp.PAUSE[user] = paused
   await db.set_paused(user, paused)
   return True

@Client.on_callback_query(filters.regex(r'^(pause|resume)_frwd$'))
async def pause_button(bot, query):
    user = query.from_user.id
    paused = query.data.startswith('pause')
    if not await set_pause(user, paused):
        return await query.answer("There is no ongoing task.", show_alert=True)
    await query.answer("Forwarding paused!" if paused else "Forwarding resumed!", show_alert=True)
    rows = query.message.reply_markup.inline_keyboard[:-1] + [control_row(user)]
    try:
        await query.message.edit_reply_markup(InlineKeyboardMarkup(rows))
    except (MessageNotModified, FloodWait):
        pass

@Client.on_message(filters.private & filters.command(['pause', 'resume']))
async def pause_command(client, message):
    paused = message.command[0].lower() == 'pause'
    if not await set_pause(message.from_user.id, paused):
        return await message.reply('**There is no ongoing task.**')
    await message.reply('<b>Forwarding paused. Send /resume to continue.</b>' if paused else '<b>Forwarding resumed.</b>')

async def is_cancelled(client, user, msg, sts):
   if temp.CANCEL.get(user)==True:
      if sts.TO in temp.IS_FRWD_CHAT:
         temp.IS_FRWD_CHAT.remove(sts.TO)
      await edit(user, msg, 'Cᴀɴᴄᴇʟʟᴇᴅ', "cancelled", sts)
      await send(client, user, "<b>❌ Fᴏʀᴡᴀʀᴅɪɴɢ Cᴀɴᴄᴇʟʟᴇᴅ</b>")
      await stop(client, user)
      return True 
   return False 

async def stop(client, user):
   try:
     await client.stop()
   except:
     pass 
   await db.rmve_frwd(user)
   temp.forwardings -= 1
   temp.lock[user] = False 
   temp.PAUSE[user] = False

async def send(bot, user, text):
   try:
      await bot.send_message(user, text=text)
   except:
      pass 

def custom_caption(msg, caption):
  if msg.media:
    if (msg.video or msg.document or msg.audio or msg.photo):
      media = getattr(msg, msg.media.value, None)
      if media:
        file_name = getattr(media, 'file_name', '')
        file_size = getattr(media, 'file_size', '')
        fcaption = getattr(msg, 'caption', '')
        if fcaption:
          fcaption = fcaption.html
        if caption:
          return caption.format(filename=file_name, size=get_size(file_size), caption=fcaption)
        return fcaption
  return None

def get_size(size):
  units = ["Bytes", "KB", "MB", "GB", "TB", "PB", "EB"]
  size = float(size)
  i = 0
  while size >= 1024.0 and i < len(units):
     i += 1
     size /= 1024.0
  return "%.2f %s" % (size, units[i]) 

async def keyword_filter(keywords, file_name):
    if keywords is None:
        return False
    if re.search(keywords, file_name):
        return False
    else:
        return True

async def extension_filter(extensions, file_name):
    if extensions is None:
        return False
    if not re.search(extensions, file_name):
        return False
    else:
        return True

async def size_filter(max_size, min_size, file_size):
    file_size = file_size / 1024 / 1024
    if max_size and min_size == 0:
        return False
    if max_size == 0:
        return file_size < min_size
    if min_size == 0:
        return file_size > max_size
    if not min_size <= file_size <= max_size:
        return True
    else:
        return False

def media(msg):
  if msg.media:
     media = getattr(msg, msg.media.value, None)
     if media:
        return getattr(media, 'file_id', None)
  return None 

def TimeFormatter(milliseconds: int) -> str:
    seconds, milliseconds = divmod(int(milliseconds), 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    days, hours = divmod(hours, 24)
    tmp = ((str(days) + "d, ") if days else "") + \
        ((str(hours) + "h, ") if hours else "") + \
        ((str(minutes) + "m, ") if minutes else "") + \
        ((str(seconds) + "s, ") if seconds else "") + \
        ((str(milliseconds) + "ms, ") if milliseconds else "")
    return tmp[:-2]

def retry_btn(id):
    return InlineKeyboardMarkup([[InlineKeyboardButton('♻️ RETRY ♻️', callback_data=f"start_public_{id}", style=ButtonStyle.SUCCESS)]])

@Client.on_callback_query(filters.regex(r'^terminate_frwd$'))
async def terminate_frwding(bot, m):
    user_id = m.from_user.id 
    temp.lock[user_id] = False
    temp.CANCEL[user_id] = True 
    await m.answer("Forwarding cancelled!", show_alert=True)

@Client.on_callback_query(filters.regex(r'^fwrdstatus'))
async def status_msg(bot, msg):
    _, status, est_time, percentage, frwd_id = msg.data.split("#")
    sts = STS(frwd_id)
    if not sts.verify():
       return await msg.answer("Task details are no longer available.", show_alert=True)
    fetched, limit, forwarded = sts.get('fetched'), sts.get('limit'), sts.get('total_files')
    remaining = max(limit - fetched, 0)
    if status in ['completed', 'cancelled']:
       time_left = '0 s'
    else:
       d = sts.data[frwd_id]
       # time still to forward, plus what is left of a flood wait
       seconds = remaining * d.get('per_msg', 0) + max(d.get('wake', 0) - time.time(), 0)
       time_left = TimeFormatter(milliseconds=int(seconds) * 1000) or '0 s'
    ended = sts.data[frwd_id].get('ended')
    uptime = await get_bot_uptime(sts.get('start'), ended)
    text = PROGRESS.format(percentage, fetched, forwarded, remaining, status.title() if ended else status, time_left, uptime)
    if ended:
       text = text.replace('ʀᴜɴɴɪɴɢ', 'ʀᴀɴ ғᴏʀ')
    return await msg.answer(text, show_alert=True)

@Client.on_callback_query(filters.regex(r'^close_btn$'))
async def close(bot, update):
    await update.answer()
    await update.message.delete()

@Client.on_message(filters.private & filters.command(['stop']))
async def stop_forward(client, message):
    user_id = message.from_user.id
    sts = await message.reply('<code>Stopping...</code>')
    await asyncio.sleep(0.5)
    if not await db.is_forwad_exit(message.from_user.id):
        return await sts.edit('**There are no ongoing forwards to cancel.**')
    temp.lock[user_id] = False
    temp.CANCEL[user_id] = True
    mst = await db.get_forward_details(user_id)
    msg = await client.get_messages(user_id, mst['msg_id'])
    link = f"tg://openmessage?user_id={6648261085}&message_id={mst['msg_id']}"
    await sts.edit(f"<b>Successfully cancelled.</b>", link_preview_options=LinkPreviewOptions(is_disabled=True))

async def restart_pending_forwads(bot, user):
    user = user['user_id']
    settings = await db.get_forward_details(user)
    temp.PAUSE[user] = settings.get('paused', False)
    try:
       skiping = settings['offset']
       fetch = settings['fetched'] - settings['skip']
       temp.forwardings += 1
       forward_id = await store_vars(user)
       sts = STS(forward_id)
       if settings['chat_id'] is None:
           return await db.rmve_frwd(user)
           temp.forwardings -= 1
       if not sts.verify():
          temp.forwardings -=1
          return 
       sts.add('fetched', value=fetch)
       sts.add('duplicate', value=settings['duplicate'])
       sts.add('filtered', value=settings['filtered'])
       sts.add('deleted', value=settings['deleted'])
       sts.add('total_files', value=settings['total'])
       m = await bot.get_messages(user, settings['msg_id'])#
       _bot, caption, forward_tag, datas, protect, button = await sts.get_data(user)
       i = sts.get(full=True)
       filter = datas['filters']
       max_size = datas['max_size']
       min_size = datas['min_size']
       keyword = datas['keywords']
       exten = datas['extensions']
       keywords = ""
       extensions = ""
       if keyword:
           for key in keyword:
               keywords += f"{key}|"
           keywords  = keywords.rstrip("|")
       else:
           keywords = None
       if exten:
           for ext in exten:
               extensions += f"{ext}|"
           extensions = extensions.rstrip("|")
       else:
           extensions = None
       if not _bot:
          return await msg_edit(m, "<code>You haven't added any bot. Please add a bot using /settings!</code>", wait=True)
       if _bot['is_bot'] == True:
          data = _bot['token']
       else:
          data = _bot['session']
       try:
          il = True if _bot['is_bot'] == True else False
          client = await get_client(data, is_bot=il)
          await client.start()
       except Exception as e:  
          return await m.edit(e)
       try:
          await msg_edit(m, "<code>Processing...</code>")
       except:
          return await db.rmve_frwd(user)
       try: 
          await check_source(client, _bot, sts)
       except:
          await msg_edit(m, f"**The source chat may be a private channel or group. Use a userbot (it must be a member there) or make your [bot](t.me/{_bot['username']}) an admin there.**", retry_btn(firwd_id), True)
          return await stop(client, user)
       try:
          k = await client.send_message(i.TO, "Testing")
          await k.delete()
       except:
          await msg_edit(m, f"**Please make your [userbot / bot](t.me/{_bot['username']}) an admin in the target channel with full permissions.**", retry_btn(forward_id), True)
          return await stop(client, user)
    except:
       return await db.rmve_frwd(user)
    user_have_db = False
    dburi = datas['db_uri']
    if dburi is not None:
        connected, user_db = await connect_user_db(user, dburi, i.TO)
        if not connected:
            await msg_edit(m, "<code>Couldn't connect to your database, so duplicates won't be tracked after a restart.</code>")
        else:
            user_have_db = True
    try:
        start = settings['start_time']
    except KeyError:
        start = None
    sts.add(time=True, start_time=start)
    # userbot without custom caption/button can send batches with the label hidden
    rules = await transform.load_rules(user)
    plain = not _bot['is_bot'] and not caption and not button and not transform.rewrites(rules)
    start_timing(user, sts, await db.get_configs(user))
    sts.data[sts.id]['bot_copy'] = bool(_bot['is_bot'])
    #await msg_edit(m, "<code>Processing...</code>") 
    temp.IS_FRWD_CHAT.append(i.TO)
    temp.lock[user] = locked = True
    dup_files = set()
    if user_have_db and datas['skip_duplicate']:
        old_files = await user_db.get_all_files()
        async for ofile in old_files:
            dup_files.add(ofile["file_id"])
    if locked:
        try:
          MSG = []
          pling=0
          await edit(user, m, 'ᴘʀᴏɢʀᴇssɪɴɢ', 5, sts)
          async for message in iter_messages(client, chat_id=sts.get("FROM"), limit=sts.get("limit"), offset=skiping, filters=filter, max_size=max_size, wait=source_wait(user, m, sts)):
                if await is_cancelled(client, user, m, sts):
                    if user_have_db:
                       await user_db.drop_all()
                       await user_db.close()
                       return
                    return
                await hold(user, m, sts)
                # batch settings may have been changed while running
                batch_size, batch = speed_now(user, sts, forward_tag, plain)
                if MSG and (not batch or len(MSG) >= batch_size):
                   await send_batch(user, client, MSG, m, sts, protect, not forward_tag)
                   MSG = []
                if pling %100 == 0: 
                   await edit(user, m, 'ᴘʀᴏɢʀᴇssɪɴɢ', 5, sts)
                pling += 1
                sts.add('fetched')
                if message == "DUPLICATE":
                   sts.add('duplicate')
                   continue
                elif message == "FILTERED":
                   sts.add('filtered')
                   continue 
                elif message.empty or message.service:
                   sts.add('deleted')
                   continue
                elif not transform.passes(rules, message):
                   sts.add('filtered')
                   continue
                elif message.document and await extension_filter(extensions, message.document.file_name):
                   sts.add('filtered')
                   continue 
                elif message.document and await keyword_filter(keywords, message.document.file_name):
                   sts.add('filtered')
                   continue 
                elif message.document and await size_filter(max_size, min_size, message.document.file_size):
                   sts.add('filtered')
                   continue 
                elif message.document and message.document.file_id in dup_files:
                   sts.add('duplicate')
                   continue
                if message.document and datas['skip_duplicate']:
                    dup_files.add(message.document.file_id)
                    if user_have_db:
                        await user_db.add_file(message.document.file_id)
                if batch:
                   MSG.append(message.id)
                   sts.data[sts.id]['pending'] = True
                   if len(MSG) >= batch_size:
                      await send_batch(user, client, MSG, m, sts, protect, not forward_tag)
                      MSG = []
                else:
                   new_caption = custom_caption(message, caption)
                   details = {"msg_id": message.id, "media": media(message), "caption": new_caption, 'button': button, "protect": protect,
                              "rewrite": transform.rewrite(rules, message, new_caption), "is_text": bool(message.text),
                              "preview": rules.get('preview', True)}
                   await copy(user, client, details, m, sts)
                   sts.add('total_files')
                   if _bot['is_bot']:
                      await wait_for(user, 1)
                   else:
                      await pace(user)
          if MSG and not temp.CANCEL.get(user):
             await send_batch(user, client, MSG, m, sts, protect, not forward_tag)
          if temp.CANCEL.get(user):
             raise Stopped
        except Stopped:
            await is_cancelled(client, user, m, sts)
            if user_have_db:
                await user_db.drop_all()
                await user_db.close()
            return
        except Exception as e:
            await msg_edit(m, f'<b>ERROR:</b>\n<code>{e}</code>', wait=True)
            if user_have_db:
                await user_db.drop_all()
                await user_db.close()
            temp.IS_FRWD_CHAT.remove(sts.TO)
            return await stop(client, user)
        temp.IS_FRWD_CHAT.remove(sts.TO)
        await send(client, user, "<b>🎉 Fᴏʀᴡᴀʀᴅɪɴɢ Cᴏᴍᴘʟᴇᴛᴇᴅ</b>")
        if user_have_db:
            await user_db.drop_all()
            await user_db.close()
        await edit(user, m, 'Cᴏᴍᴘʟᴇᴛᴇᴅ', "completed", sts) 
        await stop(client, user)

async def store_vars(user_id):
    settings = await db.get_forward_details(user_id)
    fetch = settings['fetched']
    forward_id = f'{user_id}-{fetch}'
    print(fetch)
    STS(id=forward_id).store(settings['chat_id'], settings['toid'], settings['skip'], settings['limit'])
    return forward_id

async def restart_forwards(client):
    users = await db.get_all_frwd()
    count = await db.forwad_count()
    tasks = []
    async for user in users:
        tasks.append(restart_pending_forwads(client, user))
    random_seconds = random.randint(0, 300)
    minutes = random_seconds // 60
    seconds = random_seconds % 60
    await asyncio.gather(*tasks)
    print('Done')

async def update_forward(user_id, chat_id, start_time, toid, last_id, limit, forward_id, msg_id, fetched, total, duplicate, deleted, skip, filterd):
    details = {
        'chat_id': chat_id,
        'toid': toid,
        'forward_id': forward_id,
        'last_id': last_id,
        'limit': limit,
        'msg_id': msg_id,
        'start_time': start_time,
        'fetched': fetched,
        'offset': fetched,
        'deleted': deleted,
        'total': total,
        'duplicate': duplicate,
        'skip': skip,
        'filtered':filterd,
        'paused': temp.PAUSE.get(user_id, False)
    }
    await db.update_forward(user_id, details)

async def get_bot_uptime(start_time, end_time=None):
    # Calculate the uptime in seconds
    uptime_seconds = int((end_time or time.time()) - start_time)
    uptime_minutes = uptime_seconds // 60
    uptime_hours = uptime_minutes // 60
    uptime_days = uptime_hours // 24
    uptime_weeks = uptime_days // 7
    uptime_string = ""
    if uptime_weeks != 0:
        uptime_string += f"{uptime_weeks % 7}w, "
    if uptime_days != 0:
        uptime_string += f"{uptime_days % 24}d, "
    if uptime_hours != 0:
        uptime_string += f"{uptime_hours % 24}h, "
    if uptime_minutes != 0:
        uptime_string += f"{uptime_minutes % 60}m, "
    uptime_string += f"{uptime_seconds % 60}s"
    return uptime_string  

async def complete_time(total_files, files_per_minute=30):
    minutes_required = total_files / files_per_minute
    seconds_required = minutes_required * 60
    weeks = seconds_required // (7 * 24 * 60 * 60)
    days = (seconds_required % (7 * 24 * 60 * 60)) // (24 * 60 * 60)
    hours = (seconds_required % (24 * 60 * 60)) // (60 * 60)
    minutes = (seconds_required % (60 * 60)) // 60
    seconds = seconds_required % 60
    time_format = ""
    if weeks > 0:
        time_format += f"{int(weeks)}w, "
    if days > 0:
        time_format += f"{int(days)}d, "
    if hours > 0:
        time_format += f"{int(hours)}h, "
    if minutes > 0:
        time_format += f"{int(minutes)}m, "
    if seconds > 0:
        time_format += f"{int(seconds)}s"
    return time_format

