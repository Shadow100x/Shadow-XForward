# Shadow XForward | 𝙇𝙤𝙧𝙙 𝙎𝙝𝙖𝙙𝙤𝙬
# GitHub: https://github.com/Shadow100x

from pyrogram.types import LinkPreviewOptions
from pyrogram.enums import ButtonStyle
import asyncio 
from database import Db, db
from script import Script
from config import Config, temp
from .dashboard import show_settings, solo
from .premium import limit as plan_limit
from .auto import refresh, forget_chat
from pyrogram.errors import MessageNotModified
from pyrogram import Client, filters
from .test import get_configs, update_configs, CLIENT, parse_buttons
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from .db import connect_user_db

CLIENT = CLIENT()

@Client.on_message(filters.command('settings'))
async def settings(client, message):
   await show_settings(client, message.from_user.id, reply_to=message.id)

@Client.on_message(filters.private & filters.command(['filters']))
async def filters_command(client, message):
   user_id = message.from_user.id
   sent = await message.reply_text("<b><u>💠 CUSTOM FILTERS 💠</u></b>\n\n**Choose the types of messages you want to forward.**")
   temp.SOLO.add((user_id, sent.id))
   await sent.edit_reply_markup(solo(user_id, sent.id, await filters_buttons(user_id)))

@Client.on_message(filters.private & filters.command(['sizewords']))
async def sizewords_command(client, message):
   user_id = message.from_user.id
   sent = await message.reply_text("<b>Hᴇʀᴇ Is Tʜᴇ Exᴛʀᴀ Sᴇᴛᴛɪɴɢs Pᴀɴᴇʟ⚙</b>")
   temp.SOLO.add((user_id, sent.id))
   await sent.edit_reply_markup(solo(user_id, sent.id, extra_buttons()))

@Client.on_callback_query(filters.regex(r'^settings'))
async def settings_query(bot, query):
  user_id = query.from_user.id
  i, type = query.data.split("#")
  buttons = [[InlineKeyboardButton('Bᴀᴄᴋ', callback_data="settings#main")]]
  if type=="main":
     await show_settings(bot, user_id, query.message)
  elif type=="extra":
       await query.message.edit_text(
         "<b>Hᴇʀᴇ Is Tʜᴇ Exᴛʀᴀ Sᴇᴛᴛɪɴɢs Pᴀɴᴇʟ⚙</b>",
         reply_markup=solo(user_id, query.message.id, extra_buttons()))
  elif type=="bots":
     buttons = [] 
     _bot = await db.get_bot(user_id)
     usr_bot = await db.get_userbot(user_id)
     if _bot is not None:
        buttons.append([InlineKeyboardButton(_bot['name'],
                         callback_data=f"settings#editbot")])
     else:
        buttons.append([InlineKeyboardButton('✚ Add bot ✚', 
                         callback_data="settings#addbot", style=ButtonStyle.SUCCESS)])
     if usr_bot is not None:
        buttons.append([InlineKeyboardButton(usr_bot['name'],
                         callback_data=f"settings#edituserbot")])
     else:
        buttons.append([InlineKeyboardButton('✚ Add Userbot ✚', 
                         callback_data="settings#adduserbot", style=ButtonStyle.SUCCESS)])
     buttons.append([InlineKeyboardButton('Bᴀᴄᴋ', 
                      callback_data="settings#main")])
     await query.message.edit_text(
       "<b><u>My Bots</u></b>\n\n<b>You can manage your bots here.\nTap a name to view or remove it.</b>",
       reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="addbot":
     await query.message.delete()
     bot = await CLIENT.add_bot(bot, query)
     if bot != True: return
     await query.message.reply_text(
        "<b>Bot token added to the database successfully.</b>",
        reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="adduserbot":
     await query.message.delete()
     user = await CLIENT.add_session(bot, query)
     if user != True: return
     await query.message.reply_text(
        "<b>Session added to the database successfully.</b>",
        reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="channels":
     buttons = []
     channels = await db.get_user_channels(user_id)
     for channel in channels:
        buttons.append([InlineKeyboardButton(f"{channel['title']}",
                         callback_data=f"settings#editchannels_{channel['chat_id']}")])
     buttons.append([InlineKeyboardButton('✚ Add Channel ✚', 
                      callback_data="settings#addchannel", style=ButtonStyle.SUCCESS)])
     buttons.append([InlineKeyboardButton('Bᴀᴄᴋ', 
                      callback_data="settings#main")])
     await query.message.edit_text( 
       "<b><u>My Channels</u></b>\n\n<b>You can manage your target chats here.\nTap a name to view or remove it.</b>",
       reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="addchannel":  
     await query.message.delete()
     chat_ids = await bot.ask(chat_id=query.from_user.id, text="<b>❪ SET TARGET CHAT ❫\n\nForward a message from your target chat.\n/cancel - Cancel this process</b>")
     if chat_ids.text=="/cancel":
        return await chat_ids.reply_text(
                  "<b>Process cancelled.</b>",
                  reply_markup=InlineKeyboardMarkup(buttons))
     elif not chat_ids.forward_date:
        return await chat_ids.reply("**This is not a forwarded message.**")
     else:
        chat_id = chat_ids.forward_from_chat.id
        title = chat_ids.forward_from_chat.title
        username = chat_ids.forward_from_chat.username
        username = "@" + username if username else "private"
     most = await plan_limit(user_id, 'targets')
     if len(await db.get_user_channels(user_id)) >= most:
        return await chat_ids.reply_text(f"<b>Your plan allows {most} targets. See /premium.</b>")
     chat = await db.add_channel(user_id, chat_id, title, username)
     await query.message.reply_text(
        "<b>Successfully updated.</b>" if chat else "<b>This channel has already been added.</b>",
        reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="editbot": 
     bot = await db.get_bot(user_id)
     TEXT = Script.BOT_DETAILS if bot['is_bot'] else Script.USER_DETAILS
     buttons = [[InlineKeyboardButton('🗑️ Remove 🗑️', callback_data=f"settings#removebot", style=ButtonStyle.DANGER)
               ],
               [InlineKeyboardButton('Bᴀᴄᴋ', callback_data="settings#bots")]]
     await query.message.edit_text(
        TEXT.format(bot['name'], bot['id'], bot['username']),
        reply_markup=InlineKeyboardMarkup(buttons))
     
  elif type=="edituserbot": 
     bot = await db.get_userbot(user_id)
     TEXT = Script.USER_DETAILS
     buttons = [[InlineKeyboardButton('🗑️ Remove 🗑️', callback_data=f"settings#removeuserbot", style=ButtonStyle.DANGER)
               ],
               [InlineKeyboardButton('Bᴀᴄᴋ', callback_data="settings#bots")]]
     await query.message.edit_text(
        TEXT.format(bot['name'], bot['id'], bot['username']),
        reply_markup=InlineKeyboardMarkup(buttons))
     
  elif type=="removebot":
     await db.remove_bot(user_id)
     await refresh(user_id)
     await query.message.edit_text(
        "<b>Successfully updated.</b>",
        reply_markup=InlineKeyboardMarkup(buttons))
     
  elif type=="removeuserbot":
     await db.remove_userbot(user_id)
     await refresh(user_id)
     await query.message.edit_text(
        "<b>Successfully updated.</b>",
        reply_markup=InlineKeyboardMarkup(buttons))
     
  elif type.startswith("editchannels"): 
     chat_id = type.split('_')[1]
     chat = await db.get_channel_details(user_id, chat_id)
     buttons = [[InlineKeyboardButton('🗑️ Remove 🗑️', callback_data=f"settings#removechannel_{chat_id}", style=ButtonStyle.DANGER)
               ],
               [InlineKeyboardButton('Bᴀᴄᴋ', callback_data="settings#channels")]]
     await query.message.edit_text(
        f"<b><u>📄 CHANNEL DETAILS</u></b>\n\n<b>- TITLE:</b> <code>{chat['title']}</code>\n<b>- CHANNEL ID: </b> <code>{chat['chat_id']}</code>\n<b>- USERNAME:</b> {chat['username']}",
        reply_markup=InlineKeyboardMarkup(buttons))

  elif type.startswith("removechannel"):
     chat_id = type.split('_')[1]
     await db.remove_channel(user_id, chat_id)
     await forget_chat(user_id, chat_id)
     await query.message.edit_text(
        "<b>Successfully updated.</b>",
        reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="caption":
     buttons = []
     data = await get_configs(user_id)
     caption = data['caption']
     if caption is None:
        buttons.append([InlineKeyboardButton('✚ Add Caption ✚', 
                      callback_data="settings#addcaption", style=ButtonStyle.SUCCESS)])
     else:
        buttons.append([InlineKeyboardButton('See Caption', 
                      callback_data="settings#seecaption")])
        buttons[-1].append(InlineKeyboardButton('🗑️ Delete Caption', 
                      callback_data="settings#deletecaption", style=ButtonStyle.DANGER))
     buttons.append([InlineKeyboardButton('Bᴀᴄᴋ', 
                      callback_data="settings#main")])
     await query.message.edit_text(
        "<b><u>CUSTOM CAPTION</u></b>\n\n<b>You can set a custom caption for videos and documents. By default, the original caption is used.</b>\n\n<b><u>AVAILABLE FILLINGS:</u></b>\n- <code>{filename}</code> : Filename\n- <code>{size}</code> : File size\n- <code>{caption}</code> : Default caption",
        reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="seecaption":   
     data = await get_configs(user_id)
     buttons = [[InlineKeyboardButton('🖋️ Edit Caption', 
                  callback_data="settings#addcaption")
               ],[
               InlineKeyboardButton('Bᴀᴄᴋ', 
                 callback_data="settings#caption")]]
     await query.message.edit_text(
        f"<b><u>YOUR CUSTOM CAPTION</u></b>\n\n<code>{data['caption']}</code>",
        reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="deletecaption":
     await update_configs(user_id, 'caption', None)
     await query.message.edit_text(
        "<b>Successfully updated.</b>",
        reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="addcaption":
     await query.message.delete()
     caption = await bot.ask(query.message.chat.id, "Send your custom caption.\n/cancel - <code>Cancel this process</code>")
     if caption.text=="/cancel":
        return await caption.reply_text(
                  "<b>Process cancelled!</b>",
                  reply_markup=InlineKeyboardMarkup(buttons))
     try:
         caption.text.format(filename='', size='', caption='')
     except KeyError as e:
         return await caption.reply_text(
            f"<b>Wrong filling {e} used in your caption. Please change it.</b>",
            reply_markup=InlineKeyboardMarkup(buttons))
     await update_configs(user_id, 'caption', caption.text)
     await caption.reply_text(
        "<b>Successfully updated.</b>",
        reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="button":
     buttons = []
     button = (await get_configs(user_id))['button']
     if button is None:
        buttons.append([InlineKeyboardButton('✚ Add Button ✚', 
                      callback_data="settings#addbutton", style=ButtonStyle.SUCCESS)])
     else:
        buttons.append([InlineKeyboardButton('👀 See Button', 
                      callback_data="settings#seebutton")])
        buttons[-1].append(InlineKeyboardButton('🗑️ Remove Button ', 
                      callback_data="settings#deletebutton", style=ButtonStyle.DANGER))
     buttons.append([InlineKeyboardButton('Bᴀᴄᴋ', 
                      callback_data="settings#main")])
     await query.message.edit_text(
        "<b><u>CUSTOM BUTTON</u></b>\n\n<b>You can add an inline button to messages.</b>\n\n<b><u>FORMAT:</u></b>\n`[Forward bot][buttonurl:https://t.me/mychannelurl]`\n",
        reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="addbutton":
     await query.message.delete()
     ask = await bot.ask(user_id, text="**Send your custom button.\n\nFORMAT:**\n`[forward bot][buttonurl:https://t.me/url]`\n")
     button = parse_buttons(ask.text.html)
     if not button:
        return await ask.reply("**Invalid button.**")
     await update_configs(user_id, 'button', ask.text.html)
     await ask.reply("**Button added successfully.**",
             reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="seebutton":
      button = (await get_configs(user_id))['button']
      button = parse_buttons(button, markup=False)
      button.append([InlineKeyboardButton("Bᴀᴄᴋ", callback_data="settings#button")])
      await query.message.edit_text(
         "**YOUR CUSTOM BUTTON**",
         reply_markup=InlineKeyboardMarkup(button))

  elif type=="deletebutton":
     await update_configs(user_id, 'button', None)
     await query.message.edit_text(
        "**Button deleted successfully.**",
        reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="database":
     buttons = []
     db_uri = (await get_configs(user_id))['db_uri']
     if db_uri is None:
        buttons.append([InlineKeyboardButton('✚ Add MongoDB URL ', 
                      callback_data="settings#addurl", style=ButtonStyle.SUCCESS)])
     else:
        buttons.append([InlineKeyboardButton('👀 See URL', 
                      callback_data="settings#seeurl")])
        buttons[-1].append(InlineKeyboardButton('🗑️ Remove URL ', 
                      callback_data="settings#deleteurl", style=ButtonStyle.DANGER))
     buttons.append([InlineKeyboardButton('Bᴀᴄᴋ', 
                      callback_data="settings#main")])
     await query.message.edit_text(
        "<b><u>DATABASE</u>\n\nA database is required to store your duplicate message records permanently. Otherwise, the records may be lost after the bot restarts.</b>",
        reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="addurl":
     await query.message.delete()
     uri = await bot.ask(user_id, "<b>Please send your MongoDB URL.</b>\n\n<i>Get your MongoDB URL from [MongoDB](https://mongodb.com).</i>", link_preview_options=LinkPreviewOptions(is_disabled=True))
     if uri.text=="/cancel":
        return await uri.reply_text(
                  "<b>Process cancelled!</b>",
                  reply_markup=InlineKeyboardMarkup(buttons))
     if not uri.text.startswith("mongodb+srv://") and not uri.text.endswith("majority"):
        return await uri.reply("<b>Invalid MongoDB URL.</b>",
                   reply_markup=InlineKeyboardMarkup(buttons))
     connect, udb = await connect_user_db(user_id, uri.text, "test")
     if connect:
        await udb.drop_all()
        await udb.close()
     else:
        return await uri.reply("<b>Invalid MongoDB URL. Can't connect with this URL.</b>",
                  reply_markup=InlineKeyboardMarkup(buttons))
     await update_configs(user_id, 'db_uri', uri.text)
     await uri.reply("**Database URL added successfully.**",
             reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="seeurl":
     db_uri = (await get_configs(user_id))['db_uri']
     await query.answer(f"DATABASE URL: {db_uri}", show_alert=True)

  elif type=="deleteurl":
     await update_configs(user_id, 'db_uri', None)
     await query.message.edit_text(
        "**Your database URL has been deleted successfully.**",
        reply_markup=InlineKeyboardMarkup(buttons))

  elif type=="filters":
     await query.message.edit_text(
        "<b><u>💠 CUSTOM FILTERS 💠</u></b>\n\n**Choose the types of messages you want to forward.**",
        reply_markup=solo(user_id, query.message.id, await filters_buttons(user_id)))

  elif type=="nextfilters":
     await query.edit_message_reply_markup( 
        reply_markup=solo(user_id, query.message.id, await next_filters_buttons(user_id)))

  elif type.startswith("updatefilter"):
     i, key, value = type.split('-')
     if value=="True":
        await update_configs(user_id, key, False)
     else:
        await update_configs(user_id, key, True)
     if key in ['poll', 'protect', 'voice', 'animation', 'sticker', 'duplicate']:
        return await query.edit_message_reply_markup(
           reply_markup=solo(user_id, query.message.id, await next_filters_buttons(user_id))) 
     await query.edit_message_reply_markup(
        reply_markup=solo(user_id, query.message.id, await filters_buttons(user_id)))

  elif type.startswith("file_size"):
    settings = await get_configs(user_id)
    size = settings.get('min_size', 0)
    await query.message.edit_text(
       f'<b><u>MINIMUM SIZE LIMIT</u></b><b>\n\nYou can set the minimum size of files to forward.\n\nFiles larger than `{size} MB` will be forwarded.</b>',
       reply_markup=size_button(size))
     
  elif type.startswith("maxfile_size"):
    settings = await get_configs(user_id)
    size = settings.get('max_size', 0)
    await query.message.edit_text(
       f'<b><u>MAXIMUM SIZE LIMIT</u></b><b>\n\nYou can set the maximum size of files to forward.\n\nFiles smaller than `{size} MB` will be forwarded.</b>',
       reply_markup=maxsize_button(size))

  elif type.startswith("update_size"):
    size = max(int(query.data.split('-', 1)[1]), 0)   # never below 0
    if size > 4000:
      return await query.answer("Size limit exceeded.", show_alert=True)
    await update_configs(user_id, 'min_size', size)
    try:
       await query.message.edit_text(
          f'<b><u>MINIMUM SIZE LIMIT</u></b><b>\n\nYou can set the minimum size of files to forward.\n\nFiles larger than `{size} MB` will be forwarded.</b>',
          reply_markup=size_button(size))
    except MessageNotModified:
       await query.answer()
     
  elif type.startswith("maxupdate_size"):
    size = max(int(query.data.split('-', 1)[1]), 0)   # never below 0
    if size > 4000:
      return await query.answer("Size limit exceeded.", show_alert=True)
    await update_configs(user_id, 'max_size', size)
    try:
       await query.message.edit_text(
          f'<b><u>MAXIMUM SIZE LIMIT</u></b><b>\n\nYou can set the maximum size of files to forward.\n\nFiles smaller than `{size} MB` will be forwarded.</b>',
          reply_markup=maxsize_button(size))
    except MessageNotModified:
       await query.answer()

  elif type.startswith('update_limit'):
    i, limit, size = type.split('-')
    limit, sts = size_limit(limit)
    await update_configs(user_id, 'size_limit', limit) 
    await query.message.edit_text(
       f'<b><u>SIZE LIMIT</u></b><b>\n\nYou can set the size limit of files to forward.\n\nStatus: files with {sts} `{size} MB` will be forwarded.</b>',
       reply_markup=size_button(int(size)))

  elif type == "add_extension":
    await query.message.delete() 
    ext = await bot.ask(user_id, text="**Please send your extensions, separated by spaces.**")
    if ext.text == '/cancel':
       return await ext.reply_text(
                  "<b>Process cancelled.</b>",
                  reply_markup=InlineKeyboardMarkup(buttons))
    extensions = ext.text.split(" ")
    extension = (await get_configs(user_id))['extension']
    if extension:
        for extn in extensions:
            extension.append(extn)
    else:
        extension = extensions
    await update_configs(user_id, 'extension', extension)
    buttons = []
    buttons.append([InlineKeyboardButton('Bᴀᴄᴋ', 
                      callback_data="settings#get_extension")])
    await ext.reply_text(
        f"**Successfully updated.**",
        reply_markup=InlineKeyboardMarkup(buttons))

  elif type == "get_extension":
    extensions = (await get_configs(user_id))['extension']
    btn = []
    text = ""
    if extensions:
       text += "**🕹 Extensions**"
       for ext in extensions:
          text += f"\n<code>-{ext}</code>"
    else:
       text += "**No extensions added yet.**"
    btn.append([InlineKeyboardButton('✚ Add', callback_data='settings#add_extension', style=ButtonStyle.SUCCESS)])
    btn.append([InlineKeyboardButton('Remove all', callback_data='settings#rmve_all_extension', style=ButtonStyle.DANGER)])
    btn.append([InlineKeyboardButton('Bᴀᴄᴋ', callback_data='settings#extra')])
    await query.message.edit_text(
        text=f"<b><u>EXTENSIONS</u></b>\n\n**Files with these extensions will not be forwarded.**\n\n{text}",
        reply_markup=InlineKeyboardMarkup(btn))

  elif type == "rmve_all_extension":
    await update_configs(user_id, 'extension', None)
    buttons = []
    buttons.append([InlineKeyboardButton('Bᴀᴄᴋ', 
                      callback_data="settings#get_extension")])
    await query.message.edit_text(text="**Successfully deleted.**",
                                   reply_markup=InlineKeyboardMarkup(buttons))
  elif type == "add_keyword":
    await query.message.delete()
    ask = await bot.ask(user_id, text="**Please send the keywords, separated by spaces (e.g. English 1080p HDRip).**")
    if ask.text == '/cancel':
       return await ask.reply_text(
                  "<b>Process cancelled.</b>",
                  reply_markup=InlineKeyboardMarkup(buttons))
    keywords = ask.text.split(" ")
    keyword = (await get_configs(user_id))['keywords']
    if keyword:
        for word in keywords:
            keyword.append(word)
    else:
        keyword = keywords
    await update_configs(user_id, 'keywords', keyword)
    buttons = []
    buttons.append([InlineKeyboardButton('Bᴀᴄᴋ', 
                      callback_data="settings#get_keyword")])
    await ask.reply_text(
        f"**Successfully updated.**",
        reply_markup=InlineKeyboardMarkup(buttons))

  elif type == "get_keyword":
    keywords = (await get_configs(user_id))['keywords']
    btn = []
    text = ""
    if keywords:
       text += "**🔖 Keywords:**"
       for key in keywords:
          text += f"\n<code>-{key}</code>"
    else:
       text += "**You haven't added any keywords yet.**"
    btn.append([InlineKeyboardButton('✚ Add', callback_data='settings#add_keyword', style=ButtonStyle.SUCCESS)])
    btn.append([InlineKeyboardButton('Remove all', callback_data='settings#rmve_all_keyword', style=ButtonStyle.DANGER)])
    btn.append([InlineKeyboardButton('Bᴀᴄᴋ', callback_data='settings#extra')])
    await query.message.edit_text(
        text=f"<b><u>Keywords</u></b>\n\n**Only files with these keywords in their names will be forwarded.**\n\n{text}",
        reply_markup=InlineKeyboardMarkup(btn))

  elif type == "rmve_all_keyword":
    await update_configs(user_id, 'keywords', None)
    buttons = []
    buttons.append([InlineKeyboardButton('Bᴀᴄᴋ', 
                      callback_data="settings#get_keyword")])
    await query.message.edit_text(text="**All keywords deleted successfully.**",
                                   reply_markup=InlineKeyboardMarkup(buttons))
  elif type=="batch" or type.startswith("setbatch"):
    if type.startswith("setbatch"):
       await update_configs(user_id, 'batch_size', int(type.split('-')[1]))
       if user_id in temp.LIVE:   # apply to the running task
          temp.LIVE[user_id]['size'] = int(type.split('-')[1])
    current = (await get_configs(user_id)).get('batch_size') or Config.BATCH_SIZE
    sizes = [InlineKeyboardButton(f"{'✅ ' if n == current else ''}{n}", callback_data=f'settings#setbatch-{n}', style=ButtonStyle.SUCCESS if n == current else ButtonStyle.DEFAULT) for n in (1, 10, 25, 50, 75, 100)]
    markup = InlineKeyboardMarkup([sizes[:3], sizes[3:], [InlineKeyboardButton('⫷ Bᴀᴄᴋ', callback_data='settings#main')]])
    try:
       await query.message.edit_text(
         f"<b><u>📦 BATCH SIZE</u></b>\n\n<b>Number of messages forwarded together in one batch.\nCurrent:</b> <code>{current}</code>",
         reply_markup=markup)
    except MessageNotModified:
       await query.answer()

  elif type=="delay" or type.startswith("setdelay"):
    if type.startswith("setdelay"):
       await update_configs(user_id, 'batch_delay', int(type.split('-')[1]))
       if user_id in temp.LIVE:   # apply to the running task
          temp.LIVE[user_id]['delay'] = int(type.split('-')[1])
    current = (await get_configs(user_id)).get('batch_delay') or Config.BATCH_DELAY
    delays = [InlineKeyboardButton(f"{'✅ ' if n == current else ''}{n}s", callback_data=f'settings#setdelay-{n}', style=ButtonStyle.SUCCESS if n == current else ButtonStyle.DEFAULT) for n in (1, 3, 5, 10, 15, 20, 30, 45, 60)]
    markup = InlineKeyboardMarkup([delays[:3], delays[3:6], delays[6:], [InlineKeyboardButton('⫷ Bᴀᴄᴋ', callback_data='settings#main')]])
    try:
       await query.message.edit_text(
         f"<b><u>⏱ BATCH DELAY</u></b>\n\n<b>Waiting time between two batches. A shorter delay increases the risk of long waits or account restrictions.\nCurrent:</b> <code>{current}s</code>",
         reply_markup=markup)
    except MessageNotModified:
       await query.answer()

  elif type.startswith("alert"):
    alert = type.split('_')[1]
    await query.answer(alert, show_alert=True)

def extra_buttons():
   buttons = [[
       InlineKeyboardButton('💾 Mɪɴ Sɪᴢᴇ Lɪᴍɪᴛ',
                    callback_data=f'settings#file_size')
       ],[
       InlineKeyboardButton('💾 Mᴀx Sɪᴢᴇ Lɪᴍɪᴛ',
                    callback_data=f'settings#maxfile_size ')
       ],[
       InlineKeyboardButton('🚥 Keywords',
                    callback_data=f'settings#get_keyword'),
       InlineKeyboardButton('🕹 Extensions',
                    callback_data=f'settings#get_extension')
       ],[
       InlineKeyboardButton('⫷ Bᴀᴄᴋ',
                    callback_data=f'settings#main')
       ]]
   return InlineKeyboardMarkup(buttons)

def main_buttons():
  buttons = [[
       InlineKeyboardButton('🤖 Bᴏᴛs',
                    callback_data=f'settings#bots'),
       InlineKeyboardButton('🏷 Cʜᴀɴɴᴇʟs',
                    callback_data=f'settings#channels')
       ],[
       InlineKeyboardButton('🖋️ Cᴀᴘᴛɪᴏɴ',
                    callback_data=f'settings#caption'),
       InlineKeyboardButton('⏹ Bᴜᴛᴛᴏɴ',
                    callback_data=f'settings#button')
       ],[
       InlineKeyboardButton('🕵‍♀ Fɪʟᴛᴇʀs 🕵‍♀',
                    callback_data=f'settings#filters'),
       InlineKeyboardButton('🗃 MᴏɴɢᴏDB',
                    callback_data=f'settings#database')
       ],[
       InlineKeyboardButton('📦 Bᴀᴛᴄʜ Sɪᴢᴇ',
                    callback_data=f'settings#batch'),
       InlineKeyboardButton('⏱ Bᴀᴛᴄʜ Dᴇʟᴀʏ',
                    callback_data=f'settings#delay')
       ],[
       InlineKeyboardButton('Exᴛʀᴀ Sᴇᴛᴛɪɴɢs 🧪',
                    callback_data=f'settings#extra')
       ],[
       InlineKeyboardButton('⫷ Bᴀᴄᴋ',
                    callback_data='menu#home')
       ]]
  return InlineKeyboardMarkup(buttons)

def size_limit(limit):
   if str(limit) == "None":
      return None, ""
   elif str(limit) == "True":
      return True, "more than"
   else:
      return False, "less than"

def extract_btn(datas):
    i = 0
    btn = []
    if datas:
       for data in datas:
         if i >= 3:
            i = 0
         if i == 0:
            btn.append([InlineKeyboardButton(data, callback_data=f'settings#alert_{data}')])
            i += 1
            continue
         elif i > 0:
            btn[-1].append(InlineKeyboardButton(data, callback_data=f'settings#alert_{data}'))
            i += 1
    return btn 

def maxsize_button(size):
  buttons = [[
       InlineKeyboardButton('💾 Max Size Limit',
                    callback_data=f'noth')
       ],[
       InlineKeyboardButton('+1',
                    callback_data=f'settings#maxupdate_size-{size + 1}'),
       InlineKeyboardButton('-1',
                    callback_data=f'settings#maxupdate_size_-{size - 1}')
       ],[
       InlineKeyboardButton('+5',
                    callback_data=f'settings#maxupdate_size-{size + 5}'),
       InlineKeyboardButton('-5',
                    callback_data=f'settings#maxupdate_size_-{size - 5}')
       ],[
       InlineKeyboardButton('+10',
                    callback_data=f'settings#maxupdate_size-{size + 10}'),
       InlineKeyboardButton('-10',
                    callback_data=f'settings#maxupdate_size_-{size - 10}')
       ],[
       InlineKeyboardButton('+50',
                    callback_data=f'settings#maxupdate_size-{size + 50}'),
       InlineKeyboardButton('-50',
                    callback_data=f'settings#maxupdate_size_-{size - 50}')
       ],[
       InlineKeyboardButton('+100',
                    callback_data=f'settings#maxupdate_size-{size + 100}'),
       InlineKeyboardButton('-100',
                    callback_data=f'settings#maxupdate_size_-{size - 100}')
       ],[
       InlineKeyboardButton('Bᴀᴄᴋ',
                    callback_data="settings#extra")
     ]]
  return InlineKeyboardMarkup(buttons)

def size_button(size):
  buttons = [[
       InlineKeyboardButton('💾 Min Size Limit',
                    callback_data=f'noth')
       ],[
       InlineKeyboardButton('+1',
                    callback_data=f'settings#update_size-{size + 1}'),
       InlineKeyboardButton('-1',
                    callback_data=f'settings#update_size_-{size - 1}')
       ],[
       InlineKeyboardButton('+5',
                    callback_data=f'settings#update_size-{size + 5}'),
       InlineKeyboardButton('-5',
                    callback_data=f'settings#update_size_-{size - 5}')
       ],[
       InlineKeyboardButton('+10',
                    callback_data=f'settings#update_size-{size + 10}'),
       InlineKeyboardButton('-10',
                    callback_data=f'settings#update_size_-{size - 10}')
       ],[
       InlineKeyboardButton('+50',
                    callback_data=f'settings#update_size-{size + 50}'),
       InlineKeyboardButton('-50',
                    callback_data=f'settings#update_size_-{size - 50}')
       ],[
       InlineKeyboardButton('+100',
                    callback_data=f'settings#update_size-{size + 100}'),
       InlineKeyboardButton('-100',
                    callback_data=f'settings#update_size_-{size - 100}')
       ],[
       InlineKeyboardButton('Bᴀᴄᴋ',
                    callback_data="settings#extra")
     ]]
  return InlineKeyboardMarkup(buttons)

async def filters_buttons(user_id):
  filter = await get_configs(user_id)
  filters = filter['filters']
  buttons = [[
       InlineKeyboardButton('🏷️ Forward tag',
                    callback_data=f'settings_#updatefilter-forward_tag-{filter["forward_tag"]}'),
       InlineKeyboardButton('✅' if filter['forward_tag'] else '✖️',
                    callback_data=f'settings#updatefilter-forward_tag-{filter["forward_tag"]}', style=ButtonStyle.SUCCESS if filter['forward_tag'] else ButtonStyle.DANGER)
       ],[
       InlineKeyboardButton('🖍️ Texts',
                    callback_data=f'settings_#updatefilter-text-{filters["text"]}'),
       InlineKeyboardButton('✅' if filters['text'] else '✖️',
                    callback_data=f'settings#updatefilter-text-{filters["text"]}', style=ButtonStyle.SUCCESS if filters['text'] else ButtonStyle.DANGER)
       ],[
       InlineKeyboardButton('📁 Documents',
                    callback_data=f'settings_#updatefilter-document-{filters["document"]}'),
       InlineKeyboardButton('✅' if filters['document'] else '✖️',
                    callback_data=f'settings#updatefilter-document-{filters["document"]}', style=ButtonStyle.SUCCESS if filters['document'] else ButtonStyle.DANGER)
       ],[
       InlineKeyboardButton('🎞️ Videos',
                    callback_data=f'settings_#updatefilter-video-{filters["video"]}'),
       InlineKeyboardButton('✅' if filters['video'] else '✖️',
                    callback_data=f'settings#updatefilter-video-{filters["video"]}', style=ButtonStyle.SUCCESS if filters['video'] else ButtonStyle.DANGER)
       ],[
       InlineKeyboardButton('📷 Photos',
                    callback_data=f'settings_#updatefilter-photo-{filters["photo"]}'),
       InlineKeyboardButton('✅' if filters['photo'] else '✖️',
                    callback_data=f'settings#updatefilter-photo-{filters["photo"]}', style=ButtonStyle.SUCCESS if filters['photo'] else ButtonStyle.DANGER)
       ],[
       InlineKeyboardButton('🎧 Audios',
                    callback_data=f'settings_#updatefilter-audio-{filters["audio"]}'),
       InlineKeyboardButton('✅' if filters['audio'] else '✖️',
                    callback_data=f'settings#updatefilter-audio-{filters["audio"]}', style=ButtonStyle.SUCCESS if filters['audio'] else ButtonStyle.DANGER)
       ],[
       InlineKeyboardButton('⫷ Bᴀᴄᴋ',
                    callback_data="settings#main"),
       InlineKeyboardButton('Nᴇxᴛ ⫸',
                    callback_data="settings#nextfilters", style=ButtonStyle.PRIMARY)
       ]]
  return InlineKeyboardMarkup(buttons) 

async def next_filters_buttons(user_id):
  filter = await get_configs(user_id)
  filters = filter['filters']
  buttons = [[
       ],[
       InlineKeyboardButton('🎤 Voices',
                    callback_data=f'settings_#updatefilter-voice-{filters["voice"]}'),
       InlineKeyboardButton('✅' if filters['voice'] else '✖️',
                    callback_data=f'settings#updatefilter-voice-{filters["voice"]}', style=ButtonStyle.SUCCESS if filters['voice'] else ButtonStyle.DANGER)
       ],[
       InlineKeyboardButton('🎭 Animations',
                    callback_data=f'settings_#updatefilter-animation-{filters["animation"]}'),
       InlineKeyboardButton('✅' if filters['animation'] else '✖️',
                    callback_data=f'settings#updatefilter-animation-{filters["animation"]}', style=ButtonStyle.SUCCESS if filters['animation'] else ButtonStyle.DANGER)
       ],[
       InlineKeyboardButton('🃏 Stickers',
                    callback_data=f'settings_#updatefilter-sticker-{filters["sticker"]}'),
       InlineKeyboardButton('✅' if filters['sticker'] else '✖️',
                    callback_data=f'settings#updatefilter-sticker-{filters["sticker"]}', style=ButtonStyle.SUCCESS if filters['sticker'] else ButtonStyle.DANGER)
       ],[
       InlineKeyboardButton('▶️ Skip duplicates',
                    callback_data=f'settings_#updatefilter-duplicate-{filter["duplicate"]}'),
       InlineKeyboardButton('✅' if filter['duplicate'] else '✖️',
                    callback_data=f'settings#updatefilter-duplicate-{filter["duplicate"]}', style=ButtonStyle.SUCCESS if filter['duplicate'] else ButtonStyle.DANGER)
       ],[
       InlineKeyboardButton('📊 Poll',
                    callback_data=f'settings_#updatefilter-poll-{filters["poll"]}'),
       InlineKeyboardButton('✅' if filters['poll'] else '✖️',
                    callback_data=f'settings#updatefilter-poll-{filters["poll"]}', style=ButtonStyle.SUCCESS if filters['poll'] else ButtonStyle.DANGER)
       ],[
       InlineKeyboardButton('🔒 Secure message',
                    callback_data=f'settings_#updatefilter-protect-{filter["protect"]}'),
       InlineKeyboardButton('✅' if filter['protect'] else '✖️',
                    callback_data=f'settings#updatefilter-protect-{filter["protect"]}', style=ButtonStyle.SUCCESS if filter['protect'] else ButtonStyle.DANGER)
       ],[
       InlineKeyboardButton('⫷ Bᴀᴄᴋ', 
                    callback_data="settings#filters"),
       InlineKeyboardButton('Eɴᴅ ⫸',
                    callback_data="settings#main")
       ]]
  return InlineKeyboardMarkup(buttons) 

