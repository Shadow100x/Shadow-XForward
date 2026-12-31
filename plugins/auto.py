# Shadow XForward | 𝙇𝙤𝙧𝙙 𝙎𝙝𝙖𝙙𝙤𝙬
# GitHub: https://github.com/Shadow100x

"""Auto forward: new posts in a source are copied to a target automatically."""
import asyncio
from database import db
from config import Config
from pyrogram import Client, filters
from pyrogram.enums import ButtonStyle
from pyrogram.errors import FloodWait
from pyrogram.handlers import MessageHandler, EditedMessageHandler, DeletedMessagesHandler
from pyrogram.types import InlineKeyboardButton as Button, InlineKeyboardMarkup as Markup, LinkPreviewOptions
from .test import get_client
from . import transform
from .premium import limit

BOT_ID = Config.BOT_TOKEN.split(':')[0]   # rules belong to this bot only
COPY_GAP = 3                              # seconds between two copies
RUNNING = {}                              # user_id -> (client, worker task)
LOCKS = {}
SYNCED = {}                               # (user, source, post) -> [(target, copy id)]

async def send_copy(user_id, client, post, target, album):
    """Copy one post, applying the user's text rules. Returns (source id, copy id) pairs."""
    if album:
        group = await client.get_media_group(post.chat.id, post.id)
        copies = await client.copy_media_group(target, post.chat.id, post.id)
        return list(zip([p.id for p in group], [c.id for c in copies]))
    rules = await transform.load_rules(user_id)
    new = transform.rewrite(rules, post)
    if new is None:
        copy = await client.copy_message(target, post.chat.id, post.id)
    elif post.text:
        copy = await client.send_message(target, new, link_preview_options=LinkPreviewOptions(is_disabled=rules.get('preview') is False))
    else:
        copy = await client.copy_message(target, post.chat.id, post.id, caption=new)
    return [(post.id, copy.id)]

async def sync_edit(user_id, client, post):
    rules = await transform.load_rules(user_id)
    if not rules.get('sync') or not post.chat:
        return
    for target, copy_id in SYNCED.get((user_id, post.chat.id, post.id), []):
        try:
            new = transform.rewrite(rules, post)
            if post.text:
                await client.edit_message_text(target, copy_id, new if new is not None else post.text.html)
            elif post.media:
                await client.edit_message_caption(target, copy_id, new if new is not None else (post.caption.html if post.caption else ""))
        except Exception as e:
            print(f"Sync edit error: {e}")

async def sync_delete(user_id, client, posts):
    if not (await transform.load_rules(user_id)).get('sync'):
        return
    for post in posts:
        if not post.chat:
            continue
        for target, copy_id in SYNCED.pop((user_id, post.chat.id, post.id), []):
            try:
                await client.delete_messages(target, copy_id)
            except Exception as e:
                print(f"Sync delete error: {e}")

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
            if not transform.passes(await transform.load_rules(user_id), post):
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
                        for source_id, copy_id in await send_copy(user_id, client, post, rule['target'], album):
                            SYNCED.setdefault((user_id, post.chat.id, source_id), []).append((rule['target'], copy_id))
                        while len(SYNCED) > 5000:   # keep memory small
                            SYNCED.pop(next(iter(SYNCED)))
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
        rules = (await db.get_rules(BOT_ID, user_id))[:await limit(user_id, 'auto')]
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

        sources = [r['source'] for r in rules]

        async def on_edit(_, message):
            await sync_edit(user_id, client, message)

        async def on_delete(_, messages):
            await sync_delete(user_id, client, messages)

        client.add_handler(MessageHandler(on_post, filters.chat(sources)))
        client.add_handler(EditedMessageHandler(on_edit, filters.chat(sources)))
        client.add_handler(DeletedMessagesHandler(on_delete))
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
    buttons.append([Button("✖️ Close", callback_data="close_btn", style=ButtonStyle.DANGER)])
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
        most = await limit(user_id, 'auto')
        if len(rules) >= most:
            return await query.answer(f"Your plan allows {most} auto forward rule(s). See /premium.", show_alert=True)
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
