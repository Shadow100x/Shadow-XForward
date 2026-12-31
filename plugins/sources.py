# Shadow XForward | 𝙇𝙤𝙧𝙙 𝙎𝙝𝙖𝙙𝙤𝙬
# GitHub: https://github.com/Shadow100x

"""Saved targets and sources: /targets, /sources and forwarding from a saved source."""
from pyrogram.types import ReplyParameters
import re
from database import db
from config import temp
from script import Script
from pyrogram import Client, filters
from pyrogram.enums import ButtonStyle
from pyrogram.types import InlineKeyboardButton as Button, InlineKeyboardMarkup as Markup, LinkPreviewOptions
from .test import get_client
from .utils import STS
from .auto import forget_chat
from .premium import limit

LINK = re.compile(r"(?:https://)?(?:t\.me|telegram\.me|telegram\.dog)/(c/)?([A-Za-z_0-9]+)/(\d+)$")

def parse_link(text):
    match = LINK.match((text or "").strip().replace("?single", ""))
    if not match:
        return None, None
    chat = match.group(2)
    return (int("-100" + chat) if chat.isdigit() else chat), int(match.group(3))

def post_link(source, msg_id):
    if source.get('username', 'private') != 'private':
        return f"https://t.me/{source['username'].lstrip('@')}/{msg_id}"
    return f"https://t.me/c/{str(source['chat_id'])[4:]}/{msg_id}"

async def open_account(user_id):
    """Start the userbot if there is one, otherwise the bot."""
    data = await db.get_userbot(user_id) or await db.get_bot(user_id)
    if not data:
        return None, None
    client = await get_client(data['token'] if data['is_bot'] else data['session'], is_bot=data['is_bot'])
    await client.start()
    if not data['is_bot']:
        async for _ in client.get_dialogs():   # lets the userbot find private chats
            pass
    return client, data

# ---------------- add ----------------
@Client.on_message(filters.private & filters.command(['settarget']))
async def add_target(bot, message):
    user_id = message.from_user.id
    reply = await bot.ask(chat_id=user_id, text="<b>❪ SET TARGET CHAT ❫\n\nForward a message from your target chat.\n/cancel - Cancel this process</b>", reply_parameters=ReplyParameters(message_id=message.id))
    if reply.text == "/cancel":
        return await reply.reply_text("<b>Process cancelled.</b>")
    chat = reply.forward_from_chat
    if not chat:
        return await reply.reply_text("<b>This is not a message forwarded from a channel or group.</b>")
    most = await limit(user_id, 'targets')
    if len(await db.get_user_channels(user_id)) >= most:
        return await reply.reply_text(f"<b>Your plan allows {most} targets. See /premium.</b>")
    username = "@" + chat.username if chat.username else "private"
    added = await db.add_channel(user_id, chat.id, chat.title, username)
    await reply.reply_text("<b>Target channel saved.</b>" if added else "<b>This channel has already been added.</b>")

@Client.on_message(filters.private & filters.command(['setsource']))
async def add_source(bot, message):
    user_id = message.from_user.id
    reply = await bot.ask(chat_id=user_id, text="<b>❪ SET SOURCE CHAT ❫\n\nForward a message from the source chat, or send a post link from it.\n/cancel - Cancel this process</b>", reply_parameters=ReplyParameters(message_id=message.id))
    if reply.text == "/cancel":
        return await reply.reply_text("<b>Process cancelled.</b>")
    chat = reply.forward_from_chat
    if not chat:
        chat_id, _ = parse_link(reply.text)
        if not chat_id:
            return await reply.reply_text("<b>Invalid link.</b>")
        client, _ = await open_account(user_id)
        if not client:
            return await reply.reply_text("<b>Please add a userbot or bot using /settings first.</b>")
        try:
            chat = await client.get_chat(chat_id)
        except Exception as e:
            return await reply.reply_text(f"<b>Couldn't open that chat:</b> <code>{e}</code>")
        finally:
            await client.stop()
    most = await limit(user_id, 'sources')
    if len(await db.get_sources(user_id)) >= most:
        return await reply.reply_text(f"<b>Your plan allows {most} sources. See /premium.</b>")
    username = "@" + chat.username if chat.username else "private"
    added = await db.add_source(user_id, chat.id, chat.title, username)
    await reply.reply_text("<b>Source channel saved.</b>" if added else "<b>This source has already been added.</b>")

# ---------------- list and remove ----------------
@Client.on_message(filters.private & filters.command(['targets']))
async def list_targets(bot, message):
    chats = await db.get_user_channels(message.from_user.id)
    if not chats:
        return await message.reply_text("<b>No target channels saved. Use /settarget.</b>")
    lines = "\n".join(f"• {c['title']} (<code>{c['chat_id']}</code>)" for c in chats)
    await message.reply_text(f"<b><u>🎯 Saved targets</u></b>\n\n{lines}", reply_markup=Markup([[Button("✖️ Close", callback_data="close_btn", style=ButtonStyle.DANGER)]]))

@Client.on_message(filters.private & filters.command(['sources']))
async def list_sources(bot, message):
    chats = await db.get_sources(message.from_user.id)
    if not chats:
        return await message.reply_text("<b>No source channels saved. Use /setsource.</b>")
    buttons = [[Button(c['title'], callback_data=f"src#pick#{c['chat_id']}")] for c in chats]
    await message.reply_text("<b><u>📥 Saved sources</u></b>\n\n<b>Tap a source to forward from it.</b>", reply_markup=Markup(buttons + [[Button("✖️ Close", callback_data="close_btn", style=ButtonStyle.DANGER)]]))

@Client.on_message(filters.private & filters.command(['deltarget']))
async def remove_target(bot, message):
    chats = await db.get_user_channels(message.from_user.id)
    if not chats:
        return await message.reply_text("<b>No target channels saved.</b>")
    buttons = [[Button(f"🗑️ {c['title']}", callback_data=f"src#deltarget#{c['chat_id']}", style=ButtonStyle.DANGER)] for c in chats]
    await message.reply_text("<b>Tap a target channel to remove it.</b>", reply_markup=Markup(buttons + [[Button("✖️ Close", callback_data="close_btn", style=ButtonStyle.DANGER)]]))

@Client.on_message(filters.private & filters.command(['delsource']))
async def remove_source(bot, message):
    chats = await db.get_sources(message.from_user.id)
    if not chats:
        return await message.reply_text("<b>No source channels saved.</b>")
    buttons = [[Button(f"🗑️ {c['title']}", callback_data=f"src#delsource#{c['chat_id']}", style=ButtonStyle.DANGER)] for c in chats]
    await message.reply_text("<b>Tap a source channel to remove it.</b>", reply_markup=Markup(buttons + [[Button("✖️ Close", callback_data="close_btn", style=ButtonStyle.DANGER)]]))

# ---------------- forward from a saved source ----------------
async def show_latest(bot, user_id, source_id, target_id):
    source = await db.get_source(user_id, source_id)
    if not source:
        return await bot.send_message(user_id, "<b>This source is no longer saved.</b>")
    status = await bot.send_message(user_id, "<code>Fetching the latest post...</code>")
    msg_id = None
    try:
        if await db.get_userbot(user_id):
            client, _ = await open_account(user_id)
            try:
                async for post in client.get_chat_history(source_id, limit=1):
                    msg_id = post.id
            finally:
                await client.stop()
        else:   # Telegram doesn't let bots read a chat's history
            reply = await bot.ask(chat_id=user_id, text="<b>Bots can't look up the latest post. Send its link, or add a userbot.</b>")
            chat_id, msg_id = parse_link(reply.text)
            if str(chat_id).lower() not in (str(source_id), source['username'].lstrip('@').lower()):
                msg_id = None
    except Exception as e:
        return await status.edit_text(f"<b>Couldn't read the source:</b> <code>{e}</code>")
    if not msg_id:
        return await status.edit_text("<b>No post found for this source.</b>")
    data = f"{source_id}#{msg_id}#{target_id}"
    buttons = [[Button("✅ Confirm Forward", callback_data=f"src#one#{data}", style=ButtonStyle.SUCCESS)],
               [Button("📦 Forward All Up To This Post", callback_data=f"src#all#{data}", style=ButtonStyle.PRIMARY)],
               [Button("✖️ ᴄᴀɴᴄᴇʟ", callback_data="close_btn", style=ButtonStyle.DANGER)]]
    await status.edit_text(
        f"<b>Latest post in {source['title']}:</b>\n{post_link(source, msg_id)}\n\n<b>Confirm Forward copies this post only.</b>",
        reply_markup=Markup(buttons), link_preview_options=LinkPreviewOptions(is_disabled=True))

async def copy_one(bot, query, source_id, msg_id, target_id):
    user_id = query.from_user.id
    await query.message.edit_text("<code>Copying...</code>")
    try:
        client, _ = await open_account(user_id)
        try:
            post = await client.get_messages(source_id, msg_id)
            if post.media_group_id:
                await client.copy_media_group(target_id, source_id, msg_id)
            else:
                await client.copy_message(target_id, source_id, msg_id)
        finally:
            await client.stop()
    except Exception as e:
        return await query.message.edit_text(f"<b>Couldn't copy the post:</b> <code>{e}</code>")
    await query.message.edit_text("<b>Post copied to the target channel ✅</b>")

async def confirm_all(bot, query, source_id, msg_id, target_id):
    user_id = query.from_user.id
    if temp.lock.get(user_id):
        return await query.answer("Please wait until the previous task is complete.", show_alert=True)
    _bot = await db.get_bot(user_id) or await db.get_userbot(user_id)
    source = await db.get_source(user_id, source_id)
    target = await db.get_channel_details(user_id, target_id)
    if not (_bot and source and target):
        return await query.answer("A saved bot, source or target is missing.", show_alert=True)
    await query.message.delete()
    skipno = await bot.ask(chat_id=user_id, text=Script.SKIP_MSG)
    if not (skipno.text or "").isdigit():
        return await skipno.reply_text(Script.CANCEL)
    forward_id = f"{user_id}-{skipno.id}"
    buttons = [[Button('Yes', callback_data=f"start_public_{forward_id}", style=ButtonStyle.SUCCESS),
                Button('No', callback_data="close_btn", style=ButtonStyle.DANGER)]]
    STS(forward_id).store(source_id, target_id, int(skipno.text), msg_id)
    await skipno.reply_text(
        Script.DOUBLE_CHECK.format(botname=_bot['name'], botuname=_bot['username'], from_chat=source['title'], to_chat=target['title'], skip=skipno.text),
        reply_markup=Markup(buttons), link_preview_options=LinkPreviewOptions(is_disabled=True))

@Client.on_callback_query(filters.regex(r'^src#'))
async def source_buttons(bot, query):
    user_id = query.from_user.id
    action, *args = query.data.split("#")[1:]
    args = [int(a) for a in args]
    if action == "deltarget":
        await db.remove_channel(user_id, args[0])
        await forget_chat(user_id, args[0])
        return await query.message.edit_text("<b>Target channel removed.</b>")
    if action == "delsource":
        await db.remove_source(user_id, args[0])
        await forget_chat(user_id, args[0])
        return await query.message.edit_text("<b>Source channel removed.</b>")
    if action == "pick":
        targets = await db.get_user_channels(user_id)
        if not targets:
            return await query.answer("Add a target channel first using /settarget.", show_alert=True)
        if len(targets) > 1 and len(args) == 1:
            buttons = [[Button(t['title'], callback_data=f"src#pick#{args[0]}#{t['chat_id']}")] for t in targets]
            return await query.message.edit_text("<b>Choose the target channel:</b>", reply_markup=Markup(buttons))
        await query.message.delete()
        return await show_latest(bot, user_id, args[0], args[1] if len(args) > 1 else targets[0]['chat_id'])
    if action == "one":
        return await copy_one(bot, query, *args)
    if action == "all":
        return await confirm_all(bot, query, *args)
