# Shadow XForward | 𝙇𝙤𝙧𝙙 𝙎𝙝𝙖𝙙𝙤𝙬
# GitHub: https://github.com/Shadow100x

"""Text tools: header, footer, replace, remove, mono, blacklist, whitelist."""
import re
import html
from database import db
from pyrogram import Client, filters
from .premium import is_premium, limit

PREMIUM_KEYS = ('header', 'footer', 'replace', 'remove', 'mono', 'sync')
LINK = re.compile(r'(?:https?://|www\.|t\.me/)[^\s<>"]+', re.I)
USERNAME = re.compile(r'(?<![\w/.])@[A-Za-z]\w{3,}')
HASHTAG = re.compile(r'(?<![\w&/])#\w+')
TAG = re.compile(r'(<[^>]+>)')

async def load_rules(user_id):
    """The user's rules; premium ones are ignored once premium ends."""
    rules = await db.get_text_rules(user_id)
    if not await is_premium(user_id):
        for key in PREMIUM_KEYS:
            rules.pop(key, None)
    words = await limit(user_id, 'words')
    for key in ('black', 'white'):
        if rules.get(key):
            rules[key] = rules[key][:words]
    return rules

def rewrites(rules):
    """True when messages must be copied one by one to change their text."""
    return any(rules.get(k) for k in ('header', 'footer', 'replace', 'remove', 'mono')) or rules.get('preview') is False

def passes(rules, message):
    words = [message.text, message.caption]
    if message.media:
        words.append(getattr(getattr(message, message.media.value, None), 'file_name', None))
    text = " ".join(str(w) for w in words if w).lower()
    if any(w.lower() in text for w in rules.get('black') or []):
        return False
    white = rules.get('white')
    return not white or any(w.lower() in text for w in white)

def fill(template, message):
    """Placeholders for header and footer."""
    who = message.from_user or message.sender_chat or message.chat
    values = {'first_name': getattr(who, 'first_name', None) or getattr(who, 'title', ''),
              'username': getattr(who, 'username', '') or '', 'id': getattr(who, 'id', '')}
    out = html.escape(template)
    for key, value in values.items():
        out = out.replace('{' + key + '}', html.escape(str(value)))
    return out

def change(text_html, rules):
    """Apply replace, remove and mono to the visible text, keeping the formatting."""
    remove = rules.get('remove') or []
    if 'links' in remove:
        text_html = re.sub(r'<a href="(?!tg://user)[^"]*">(.*?)</a>', r'\1', text_html, flags=re.S)
    parts = TAG.split(text_html)
    in_code = False
    for i, part in enumerate(parts):
        if i % 2:   # a tag
            for old, new in rules.get('replace') or []:
                part = part.replace(old, new) if part.startswith('<a ') else part
            in_code = True if part.startswith(('<code', '<pre')) else False if part.startswith(('</code', '</pre')) else in_code
        else:
            for old, new in rules.get('replace') or []:
                part = part.replace(html.escape(old), html.escape(new))
            if 'links' in remove:
                part = LINK.sub('', part)
            if 'usernames' in remove:
                part = USERNAME.sub('', part)
            if 'hashtags' in remove:
                part = HASHTAG.sub('', part)
            if not in_code:
                for word in rules.get('mono') or []:
                    word = html.escape(word)
                    part = re.sub(re.escape(word), lambda m: f'<code>{m[0]}</code>', part, flags=re.I)
        parts[i] = part
    return "".join(parts).strip()

def rewrite(rules, message, caption=None):
    """New text or caption as HTML, or None to leave the message as it is."""
    if not rewrites(rules):
        return None
    if message.text:
        original = message.text.html
    elif message.media and message.media.value in ('photo', 'video', 'document', 'audio', 'animation', 'voice'):
        original = caption if caption is not None else (message.caption.html if message.caption else "")
    else:
        return None
    body = change(original, rules)
    header, footer = rules.get('header'), rules.get('footer')
    result = "\n\n".join(x for x in (header and fill(header, message), body, footer and fill(footer, message)) if x)
    if message.text and not result:
        return None
    return result

# ---------------- commands ----------------
HELP = {
    'header': "<b>Adds text above every message.</b>\n\n<b>Example:</b>\n<code>/header Join @MyChannel</code>\n<code>/header off</code>\n\nYou can use {first_name}, {username} and {id}.",
    'footer': "<b>Adds text below every message.</b>\n\n<b>Example:</b>\n<code>/footer Shared by MyChannel</code>\n<code>/footer off</code>",
    'replace': "<b>Changes a word, username or link. One per command.</b>\n\n<b>Examples:</b>\n<code>/replace @OldName => @NewName</code>\n<code>/replace https://t.me/old => https://t.me/mine</code>\n<code>/replace HDRip => </code> (deletes the word)\n<code>/replace off</code>",
    'remove': "<b>Removes things from the text. Send again to switch off.</b>\n\n<b>Examples:</b>\n<code>/remove links</code>\n<code>/remove usernames</code>\n<code>/remove hashtags</code>",
    'mono': "<b>Shows chosen words in tap-to-copy monospace.</b>\n\n<b>Example:</b>\n<code>/mono 1080p, HEVC</code>\n<code>/mono off</code>",
    'blacklist': "<b>Messages with these words are skipped.</b>\n\n<b>Example:</b>\n<code>/blacklist cam, trailer</code>\n<code>/blacklist off</code>",
    'whitelist': "<b>Only messages with these words are forwarded.</b>\n\n<b>Example:</b>\n<code>/whitelist 1080p, 720p</code>\n<code>/whitelist off</code>",
    'preview': "<b>Turns link previews on or off in text messages.</b>\n\n<b>Example:</b>\n<code>/preview off</code>",
    'sync': "<b>Auto forward also copies later edits and deletions.</b>\n\n<b>Example:</b>\n<code>/sync on</code>",
}
NOTE = "\n\n<i>Text changes need Forward Tag off and send files one by one.</i>"

@Client.on_message(filters.private & filters.command(list(HELP)))
async def rule_command(client, message):
    user_id = message.from_user.id
    name = message.command[0].lower()
    pieces = message.text.split(None, 1)
    value = pieces[1].strip() if len(pieces) > 1 else ""
    if not value:
        note = NOTE if name in ('header', 'footer', 'replace', 'remove', 'mono') else ""
        return await message.reply_text(HELP[name] + note)
    premium = await is_premium(user_id)
    if name in PREMIUM_KEYS and value.lower() != 'off' and not premium:
        return await message.reply_text("<b>🔒 This is a Premium feature. See /premium.</b>")
    rules = await db.get_text_rules(user_id)
    key = {'blacklist': 'black', 'whitelist': 'white'}.get(name, name)
    if name in ('preview', 'sync'):
        if value.lower() not in ('on', 'off'):
            return await message.reply_text(HELP[name])
        rules[key] = value.lower() == 'on'
    elif value.lower() == 'off':
        rules.pop(key, None)
    elif name in ('header', 'footer'):
        if len(value) > 500:
            return await message.reply_text("<b>Please keep it under 500 characters.</b>")
        rules[key] = value
    elif name == 'replace':
        old, arrow, new = value.partition('=>')
        if not arrow or not old.strip():
            return await message.reply_text(HELP[name])
        pairs = [p for p in rules.get(key, []) if p[0] != old.strip()]
        if len(pairs) >= 50:
            return await message.reply_text("<b>You can keep 50 replacements.</b>")
        rules[key] = pairs + [[old.strip(), new.strip()]]
    elif name == 'remove':
        if value.lower() not in ('links', 'usernames', 'hashtags'):
            return await message.reply_text(HELP[name])
        chosen = set(rules.get(key, [])) ^ {value.lower()}
        rules[key] = sorted(chosen)
    else:
        words = [w.strip() for w in value.split(',') if w.strip()]
        most = await limit(user_id, 'words') if key in ('black', 'white') else 50
        if len(words) > most:
            return await message.reply_text(f"<b>Your plan allows {most} words. See /premium.</b>")
        rules[key] = words
    await db.set_text_rules(user_id, rules)
    await message.reply_text("<b>Saved ✅</b> See all with /myrules.\n<i>Applies to the next task.</i>")

@Client.on_message(filters.private & filters.command(['myrules']))
async def my_rules(client, message):
    rules = await db.get_text_rules(message.from_user.id)
    lines = []
    for key, value in rules.items():
        if key == 'replace':
            value = "; ".join(f"{a} => {b}" for a, b in value)
        elif isinstance(value, list):
            value = ", ".join(value)
        elif isinstance(value, bool):
            value = "on" if value else "off"
        if value:
            lines.append(f"• <b>{key}:</b> {html.escape(str(value))}")
    await message.reply_text("<b><u>Your text rules</u></b>\n\n" + ("\n".join(lines) or "<b>No rules yet. See /help.</b>"))
