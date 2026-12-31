# Shadow XForward | 𝙇𝙤𝙧𝙙 𝙎𝙝𝙖𝙙𝙤𝙬
# GitHub: https://github.com/Shadow100x

"""Rich message dashboard for help and settings."""
from database import db
from config import Config, temp
from script import Script
from pyrogram import Client, filters, types
from pyrogram.enums import ButtonStyle
from pyrogram.errors import MessageNotModified
from pyrogram.types import InlineKeyboardButton as Button, InlineKeyboardMarkup as Markup
from .premium import table, buttons, plan_name
from .test import get_configs, update_configs

SIZES = [1, 10, 25, 50, 75, 100]
DELAYS = [1, 3, 5, 10, 15, 20, 30, 45, 60]
GREEN, BLUE, RED, PLAIN = ButtonStyle.SUCCESS, ButtonStyle.PRIMARY, ButtonStyle.DANGER, ButtonStyle.DEFAULT

# key: (title, summary, [(command, explanation)])
MODULES = {
    'forward': ("🚀 Forwarding", "Copy old messages from a chat to your channel.", [
        ("/forward", "Start a task. Pick a target, then send the last message link."),
        ("/pause", "Pause the running task."), ("/resume", "Continue it."),
        ("/stop", "Cancel it."), ("/unequify", "Delete duplicate files in a chat.")]),
    'auto': ("⚡ Auto Forward", "New posts are copied by themselves.", [
        ("/autoforward", "Add a rule: choose a source, then a target."),
        ("/sync on", "Premium: edits and deletions are copied too.")]),
    'chats': ("🎯 Sources & Targets", "Save chats once and reuse them.", [
        ("/settarget", "Save a target channel."), ("/targets", "See your targets."), ("/deltarget", "Remove a target."),
        ("/setsource", "Save a source channel."), ("/sources", "Tap a source to forward from it."), ("/delsource", "Remove a source.")]),
    'text': ("✏️ Text Tools", "Change the text before it is sent. Send a command alone to see examples.", [
        ("/header Join @MyChannel", "Text above each message."), ("/footer Thanks", "Text below each message."),
        ("/replace old => new", "Change words or links."), ("/remove links", "Also: usernames, hashtags."),
        ("/mono 1080p", "Tap-to-copy words."), ("/preview off", "Hide link previews."), ("/myrules", "See your rules.")]),
    'filter': ("🕵 Filters", "Choose what gets forwarded.", [
        ("/filters", "Choose the media types to forward."), ("/sizewords", "Size limits, keywords and extensions."),
        ("/blacklist cam, trailer", "Skip messages with these words."), ("/whitelist 1080p", "Forward only these.")]),
    'premium': ("🎁 Premium", "Higher limits and text tools.", [
        ("/premium", "Plans and payment."), ("/myplan", "Your current plan."),
        ("/refer", "Invite friends for free Premium days."), ("/paysupport", "Payment help and terms.")]),
    'account': ("⚙️ General", "Basic commands.", [
        ("/start", "Check that I'm alive."), ("/help", "This menu."), ("/settings", "Settings dashboard."),
        ("/stats", "Bot statistics."), ("/reset", "Reset your settings.")]),
}
OWNER = {
    'account': [("/restart", "Restart the server."), ("/resetall", "Reset all users."), ("/broadcast", "Reply to a message to send it to all.")],
    'premium': [("/addpremium id days", "Admin: give Premium."), ("/removepremium id", "Admin: remove Premium."), ("/refund id charge", "Admin: refund Stars.")],
}
ORDER = list(MODULES)

def heading(text, size=2):
    return types.InputRichBlockSectionHeading(text=text, size=size)

def para(text):
    return types.InputRichBlockParagraph(text=text)

def bold(text):
    return types.RichTextBold(text=text)

def close_row():
    return buttons(("❌ Close", "close_btn", RED))

def help_menu(back=False):
    b = lambda key, style=GREEN, label=None: (label or MODULES[key][0], f"menu#{key}", style)
    return ([heading("Help Menu"), para("Select a module below to view its commands and details:"),
             heading("Forwarding", 4), buttons(b('forward'), b('auto')),
             heading("Customise", 4), buttons(b('text'), b('filter')),
             buttons(b('chats', label="🎯 Chats"), ("⚙️ Settings", "dash#help", GREEN)),
             heading("Explore", 4), buttons(("📖 How to use", "how_to_use", GREEN), ("ℹ️ About", "about", GREEN)),
             buttons(b('account'), ("📊 Stats", "status#menu", GREEN)),
             heading("Premium", 4), buttons(b('premium', BLUE), ("🤝 Refer", "prem#refer", BLUE))]
            + ([buttons(("‹ Back", "back", PLAIN))] if back else []) + [close_row()])

def module_page(key, owner):
    title, summary, commands = MODULES[key]
    if owner:   # admin commands are hidden from everyone else
        commands = commands + OWNER.get(key, [])
    i = ORDER.index(key)
    blocks = [heading(title), heading("Summary", 4), para(summary), heading("Commands", 4)]
    blocks += [para([bold(c), f" – {text}"]) for c, text in commands]
    blocks += [buttons(("‹ Prev", f"menu#{ORDER[i - 1]}", PLAIN), ("Menu", "menu#home", GREEN),
                       ("Next ›", f"menu#{ORDER[(i + 1) % len(ORDER)]}", PLAIN)),
               close_row()]
    return blocks

def pill(text, data, style):
    return types.RichTextButton(button=types.RichMessageButton(text=text, callback_data=data, style=style))

def toggle(on, data):
    return pill("Enabled" if on else "Disabled", data, GREEN if on else RED)

def stepper(name):
    return [pill("−", f"dash#{name}#-1", PLAIN), " ", pill("+", f"dash#{name}#1", PLAIN)]

async def settings_page(user_id, back=None):
    data = await get_configs(user_id)
    size, delay = data.get('batch_size') or Config.BATCH_SIZE, data.get('batch_delay') or Config.BATCH_DELAY
    accounts = [n for n, got in (("Bot", await db.get_bot(user_id)), ("Userbot", await db.get_userbot(user_id))) if got]
    rows = [["Setting", "Value", "Action"],
            ["Plan", await plan_name(user_id), pill("Premium", "prem#open", BLUE)],
            ["Bots", ", ".join(accounts) or "None", pill("Manage", "settings#bots", PLAIN)],
            ["Targets", str(len(await db.get_user_channels(user_id))), pill("Manage", "settings#channels", PLAIN)],
            ["Sources", str(len(await db.get_sources(user_id))), pill("Manage", "dash#sources", PLAIN)],
            ["Forward tag", toggle(data['forward_tag'], "dash#flip#forward_tag"), ""],
            ["Skip duplicate", toggle(data['duplicate'], "dash#flip#duplicate"), ""],
            ["Protect content", toggle(data.get('protect'), "dash#flip#protect"), ""],
            ["Batch size", str(size), stepper("size")],
            ["Batch delay", f"{delay}s", stepper("delay")],
            ["Caption", "Set" if data['caption'] else "Default", pill("Edit", "settings#caption", PLAIN)],
            ["Button", "Set" if data['button'] else "None", pill("Edit", "settings#button", PLAIN)],
            ["MongoDB", "Set" if data['db_uri'] else "None", pill("Edit", "settings#database", PLAIN)],
            ["Filters", "Media types", pill("Open", "settings#filters", PLAIN)],
            ["Size & words", "Limits", pill("Open", "settings#extra", PLAIN)]]
    row = []
    if back:
        row.append(("‹ Back", back, PLAIN))
    if back != 'menu#home':   # from Help, Back already leads to the commands
        row.append(("Commands", "menu#home", PLAIN))
    row.append(("Refresh", "dash#home", PLAIN))
    return [heading("Settings"), para("Tap a button to change a setting."), table(rows), buttons(*row), close_row()]

def solo(user_id, message_id, markup):
    """Menus opened by a command get Close instead of a Back to Settings."""
    if (user_id, message_id) not in temp.SOLO:
        return markup
    rows = [[b for b in row if b.callback_data != 'settings#main'] for row in markup.inline_keyboard]
    rows = [row for row in rows if row]
    close = Button("✖️ Close", callback_data="close_btn", style=RED)
    for row in reversed(rows):   # keep Close beside Back or Next
        if any(b.callback_data in ('settings#nextfilters', 'settings#filters') for b in row):
            row.insert(0, close)
            return Markup(rows)
    return Markup(rows + [[close]])

async def sources_screen(user_id, message):
    chats = await db.get_sources(user_id)
    rows = [[Button(f"🗑️ {c['title']}", callback_data=f"src#delsource#{c['chat_id']}", style=RED)] for c in chats]
    rows.append([Button("Bᴀᴄᴋ", callback_data="settings#main")])
    text = "<b><u>📥 Sources</u></b>\n\n<b>Add one with /setsource. Tap a name to remove it.</b>"
    await message.edit_text(text if chats else "<b><u>📥 Sources</u></b>\n\n<b>No sources yet. Add one with /setsource.</b>",
                            reply_markup=Markup(rows))

async def fallback(client, chat_id, kind):
    """Plain screen if the rich one can't be sent."""
    if kind == 'settings':
        from .settings import main_buttons
        return await client.send_message(chat_id, "<b>Hᴇʀᴇ Is Tʜᴇ Sᴇᴛᴛɪɴɢs Pᴀɴᴇʟ⚙</b>", reply_markup=main_buttons())
    await client.send_message(chat_id, Script.COMMANDS_TXT, reply_markup=Markup([[Button("✖️ Close", callback_data="close_btn", style=RED)]]))

async def show(client, chat_id, blocks, message=None, kind='help', reply_to=None):
    """Send or edit a rich screen and return the message that shows it."""
    rich = types.InputRichMessage(blocks=blocks)
    try:
        if message and getattr(message, 'photo', None):   # a picture can't become a menu
            await message.delete()
            message = None
        if message:
            await client.edit_message_text(chat_id, message.id, rich_message=rich)
            return message
        return await client.send_rich_message(chat_id, rich,
            reply_parameters=types.ReplyParameters(message_id=reply_to) if reply_to else None)
    except MessageNotModified:
        return message
    except Exception as e:
        print(f"Rich message error: {e}")
        return await fallback(client, chat_id, kind)

async def show_settings(client, user_id, message=None, reply_to=None, via=None):
    via = via or temp.VIA.get((user_id, getattr(message, 'id', None)))
    sent = await show(client, user_id, await settings_page(user_id, via), message, 'settings', reply_to)
    if via and sent:
        temp.VIA[(user_id, sent.id)] = via

async def show_help(client, user_id, message=None, reply_to=None, from_start=False):
    from_start = from_start or (user_id, getattr(message, 'id', None)) in temp.ROOT
    sent = await show(client, user_id, help_menu(from_start), message, reply_to=reply_to)
    if from_start and sent:
        temp.ROOT.add((user_id, sent.id))

@Client.on_callback_query(filters.regex(r'^menu#'))
async def menu_buttons(client, query):
    key = query.data.split("#")[1]
    await query.answer()
    user_id = query.from_user.id
    if key not in MODULES:
        return await show_help(client, user_id, query.message)
    await show(client, user_id, module_page(key, user_id == Config.BOT_OWNER), query.message)

@Client.on_callback_query(filters.regex(r'^dash#'))
async def settings_buttons(client, query):
    user_id = query.from_user.id
    action, *args = query.data.split("#")[1:]
    if action in ('start', 'help'):   # opened from a menu, so it gets a Back button
        await query.answer()
        return await show_settings(client, user_id, query.message, via='back' if action == 'start' else 'menu#home')
    if action == 'sources':
        await query.answer()
        return await sources_screen(user_id, query.message)
    if action == 'flip':
        data = await get_configs(user_id)
        await update_configs(user_id, args[0], not data.get(args[0]))
    elif action in ('size', 'delay'):
        choices, key = (SIZES, 'batch_size') if action == 'size' else (DELAYS, 'batch_delay')
        current = (await get_configs(user_id)).get(key) or (Config.BATCH_SIZE if action == 'size' else Config.BATCH_DELAY)
        nearest = min(range(len(choices)), key=lambda i: abs(choices[i] - current))
        value = choices[max(0, min(len(choices) - 1, nearest + int(args[0])))]
        await update_configs(user_id, key, value)
        if user_id in temp.LIVE:   # apply to the running task
            temp.LIVE[user_id][action] = value
    await query.answer()
    await show_settings(client, user_id, query.message)
