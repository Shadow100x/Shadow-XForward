# Shadow XForward | 𝙇𝙤𝙧𝙙 𝙎𝙝𝙖𝙙𝙤𝙬
# GitHub: https://github.com/Shadow100x

"""Auto forward: new posts in a source are copied to a target automatically."""
import asyncio
from database import db
from config import Config
from pyrogram import Client, filters
from pyrogram.enums import ButtonStyle
from pyrogram.errors import FloodWait
from pyrogram.handlers import MessageHandler
from pyrogram.types import InlineKeyboardButton as Button, InlineKeyboardMarkup as Markup
from .test import get_client

BOT_ID = Config.BOT_TOKEN.split(':')[0]   # rules belong to this bot only
COPY_GAP = 3                              # seconds between two copies
RUNNING = {}                              # user_id -> (client, worker task)
LOCKS = {}

async def stop(user_id):
    client, worker = RUNNING.pop(user_id, (None, None))
    if client:
        worker.cancel()
        try:
            await client.stop()
        except Exception as e:
            print(f"Auto forward stop error: {e}")

async def copier(user_id, client, queue, rules):
    albums = []
    while True:
        post = await queue.get()
        try:
            if post.service or post.empty:
                continue
            wanted = (await db.get_configs(user_id))['filters']
            kind = post.media.value if post.media else 'text'
            if not wanted.get(kind, True):
                continue
            album = post.media_group_id
            if album:
                if album in albums:
                    continue
                albums = albums[-50:] + [album]
                await asyncio.sleep(2)   # let the whole album arrive
            for rule in rules:
                if rule['source'] != post.chat.id:
                    continue
                while True:
                    try:
                        copy = client.copy_media_group if album else client.copy_message
                        await copy(rule['target'], post.chat.id, post.id)
                        break
                    except FloodWait as e:
                        await asyncio.sleep(e.value)
                await asyncio.sleep(COPY_GAP)
        except Exception as e:
            print(f"Auto forward error for {user_id}: {e}")

async def refresh(user_id):
    """(Re)start listening with the user's current rules."""
    async with LOCKS.setdefault(user_id, asyncio.Lock()):
        await stop(user_id)
        rules = await db.get_rules(BOT_ID, user_id)
        data = await db.get_userbot(user_id) or await db.get_bot(user_id)
        if not rules or not data:
            return
        client = await get_client(data['token'] if data['is_bot'] else data['session'], is_bot=data['is_bot'])
        await client.start()
        if not data['is_bot']:
            async for _ in client.get_dialogs():
                pass
        queue = asyncio.Queue()

        async def on_post(_, message):
            queue.put_nowait(message)

        client.add_handler(MessageHandler(on_post, filters.chat([r['source'] for r in rules])))
        RUNNING[user_id] = (client, asyncio.create_task(copier(user_id, client, queue, rules)))

async def start_all():
    for user_id in await db.get_rule_users(BOT_ID):
        try:
            await refresh(user_id)
        except Exception as e:
            print(f"Couldn't start auto forward for {user_id}: {e}")

async def forget_chat(user_id, chat_id):
    """Drop rules that use a removed source or target."""
    if await db.remove_rules_with(user_id, chat_id):
        await refresh(user_id)

async def menu(user_id):
    titles = {c['chat_id']: c['title'] for c in await db.get_sources(user_id) + await db.get_user_channels(user_id)}
    buttons = [[Button(f"🗑️ {titles.get(r['source'], r['source'])} → {titles.get(r['target'], r['target'])}",
                       callback_data=f"auto#del#{r['source']}#{r['target']}", style=ButtonStyle.DANGER)]
               for r in await db.get_rules(BOT_ID, user_id)]
    buttons.append([Button("✚ Add Rule ✚", callback_data="auto#new", style=ButtonStyle.SUCCESS)])
    state = "🟢 Running" if user_id in RUNNING else "🔴 Not running"
    text = (f"<b><u>⚡ AUTO FORWARD</u></b>\n\n<b>Status:</b> {state}\n\n"
            "<b>New posts in a source are copied to its target. Tap a rule to remove it.</b>")
    return text, Markup(buttons)

@Client.on_message(filters.private & filters.command(['autoforward']))
async def auto_command(bot, message):
    text, markup = await menu(message.from_user.id)
    await message.reply_text(text, reply_markup=markup)

@Client.on_callback_query(filters.regex(r'^auto#'))
async def auto_buttons(bot, query):
    user_id = query.from_user.id
    action, *args = query.data.split("#")[1:]
    args = [int(a) for a in args]
    if action == "new" or (action == "add" and len(args) == 1):
        chats = await (db.get_sources(user_id) if action == "new" else db.get_user_channels(user_id))
        if not chats:
            return await query.answer("Save one first using /setsource and /settarget.", show_alert=True)
        head = "add" if action == "new" else f"add#{args[0]}"
        buttons = [[Button(c['title'], callback_data=f"auto#{head}#{c['chat_id']}")] for c in chats]
        step = "source" if action == "new" else "target"
        return await query.message.edit_text(f"<b>Choose the {step} channel:</b>", reply_markup=Markup(buttons))
    if action == "add":
        source, target = args
        rules = await db.get_rules(BOT_ID, user_id)
        if source == target or any(r['source'] == target and r['target'] == source for r in rules):
            return await query.answer("This rule would forward in a loop.", show_alert=True)
        await db.add_rule(BOT_ID, user_id, source, target)
    elif action == "del":
        await db.remove_rule(BOT_ID, user_id, *args)
    await query.message.edit_text("<code>Updating...</code>")
    try:
        await refresh(user_id)
    except Exception as e:
        return await query.message.edit_text(f"<b>Couldn't start auto forward:</b> <code>{e}</code>")
    text, markup = await menu(user_id)
    await query.message.edit_text(text, reply_markup=markup)
