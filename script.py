import os
from config import Config

class  Script(object):
  START_TXT = """<b>ʜᴇʏ {}, {}</b>

<b>ɪ'ᴍ Sʜᴀᴅᴏᴡ XFᴏʀᴡᴀʀᴅ, ᴀɴ ᴀᴅᴠᴀɴᴄᴇᴅ ꜰᴏʀᴡᴀʀᴅ ʙᴏᴛ 🚀</b>

<b>ʏᴏᴜʀ sᴍᴀʀᴛ &amp; ᴘᴏᴡᴇʀғᴜʟ ᴛᴏᴏʟ ғᴏʀ ᴀᴜᴛᴏ-ғᴏʀᴡᴀʀᴅɪɴɢ &amp; ʙᴜʟᴋ ᴛʀᴀɴsғᴇʀs ᴡɪᴛʜ ᴄᴜsᴛᴏᴍ ғɪʟᴛᴇʀs.</b>

<blockquote>⚡ ᴀᴜᴛᴏ ғᴏʀᴡᴀʀᴅ ɴᴇᴡ ᴘᴏsᴛs
📦 ʙᴜʟᴋ ғᴏʀᴡᴀʀᴅ ᴏʟᴅ ᴏɴᴇs
✏️ ᴇᴅɪᴛ ᴛᴇxᴛ ᴀɴᴅ ғɪʟᴛᴇʀ ғɪʟᴇs
🎁 ᴘʀᴇᴍɪᴜᴍ ᴀɴᴅ ʀᴇғᴇʀ ʀᴇᴡᴀʀᴅs</blockquote>

<b>ᴛᴀᴘ ʜᴇʟᴘ ᴛᴏ ɢᴇᴛ sᴛᴀʀᴛᴇᴅ 👇</b>"""
  HELP_TXT = """<b><u>🔆 Help</u></b>

<u>**📚 Available commands:**</u>
<b>⏣ __/start - check if I'm alive__
⏣ __/help - list all commands__
⏣ __/forward - forward messages__
⏣ __/settings - configure your settings__
⏣ __/settarget - add a target channel__
⏣ __/targets - see saved targets__
⏣ __/deltarget - remove a target__
⏣ __/setsource - add a source channel__
⏣ __/sources - see saved sources and forward__
⏣ __/delsource - remove a source__
⏣ __/autoforward - manage auto forward__
⏣ __/premium - plans and payment__
⏣ __/myplan - see your plan__
⏣ __/refer - invite friends for free Premium__
⏣ __/header, /footer - add text to messages__
⏣ __/replace, /remove, /mono - change message text__
⏣ __/blacklist, /whitelist - filter by words__
⏣ __/preview, /sync - link previews and syncing__
⏣ __/myrules - see your text rules__
⏣ __/filters, /sizewords - choose what to forward__
⏣ __/stats - view bot statistics__
⏣ __/unequify - delete duplicate media in chats__
⏣ __/pause - pause your ongoing task__
⏣ __/resume - resume a paused task__
⏣ __/stop - stop your ongoing task__
⏣ __/reset - reset your settings__
⏣ __/restart - restart the server (owner only)__
⏣ __/resetall - reset all users' settings (owner only)__
⏣ __/broadcast - reply to a message to send it to all users (owner only)__</b>

<b><u>💢 Features:</u></b>
<b>► __Forward from public channels without admin rights; private ones need a bot admin or a userbot (ban risk, use a spare account)__

► __Custom caption__

► __Custom button__

► __Skip duplicate messages__

► __Filter message types__

► __Choose the batch size__</b>
"""
  COMMANDS_TXT = """<u>**📚 Available commands:**</u>
<b>⏣ __/start - check if I'm alive__
⏣ __/help - list all commands__
⏣ __/forward - forward messages__
⏣ __/settings - configure your settings__
⏣ __/settarget - add a target channel__
⏣ __/targets - see saved targets__
⏣ __/deltarget - remove a target__
⏣ __/setsource - add a source channel__
⏣ __/sources - see saved sources and forward__
⏣ __/delsource - remove a source__
⏣ __/autoforward - manage auto forward__
⏣ __/premium - plans and payment__
⏣ __/myplan - see your plan__
⏣ __/refer - invite friends for free Premium__
⏣ __/header, /footer - add text to messages__
⏣ __/replace, /remove, /mono - change message text__
⏣ __/blacklist, /whitelist - filter by words__
⏣ __/preview, /sync - link previews and syncing__
⏣ __/myrules - see your text rules__
⏣ __/filters, /sizewords - choose what to forward__
⏣ __/stats - view bot statistics__
⏣ __/unequify - delete duplicate media in chats__
⏣ __/pause - pause your ongoing task__
⏣ __/resume - resume a paused task__
⏣ __/stop - stop your ongoing task__
⏣ __/reset - reset your settings__
⏣ __/restart - restart the server (owner only)__
⏣ __/resetall - reset all users' settings (owner only)__
⏣ __/broadcast - reply to a message to send it to all users (owner only)__</b>"""
  
  HOW_USE_TXT = """<b><u>⚠️ Before Forwarding:</u></b>
<b>► __Add a bot or userbot__
► __Add at least one target channel__ `(your bot/userbot must be an admin there)`
► __You can add chats or bots using /settings__
► __If the source channel is private, your userbot must be a member of it, while your bot must have admin access.__
► __Then use /forward and start forwarding__ 🚀</b>"""
  
  ABOUT_TXT = """<b>
╔════❰ sʜᴀᴅᴏᴡ xғᴏʀᴡᴀʀᴅ ❱═❍⊱❁۪۪
║╭━━━━━━━━━━━━━━━➣
║┣⪼📃ʙᴏᴛ : [Sʜᴀᴅᴏᴡ XFᴏʀᴡᴀʀᴅ](https://t.me/ShadowXForwardBot)
║┣⪼👦Cʀᴇᴀᴛᴏʀ : [𝙇𝙤𝙧𝙙 𝙎𝙝𝙖𝙙𝙤𝙬 👑](https://t.me/LordShadow10x)
║┣⪼🔗Sᴏᴜʀᴄᴇ Cᴏᴅᴇ : [Sʜᴀᴅᴏᴡ-XFᴏʀᴡᴀʀᴅ](https://github.com/Shadow100x/Shadow-XForward.git)
║┣⪼🤖Uᴘᴅᴀᴛᴇs : [CineVerse Updates](https://t.me/CineVerseUpdates10x)
║┣⪼💬Sᴜᴘᴘᴏʀᴛ : [CineVerse Support](https://t.me/CineVerseSupport)
║┣⪼🗣️Lᴀɴɢᴜᴀɢᴇ : Pʏᴛʜᴏɴ 3
║┣⪼📚Lɪʙʀᴀʀʏ : Kᴜʀɪɢʀᴀᴍ
║┣⪼🗄️Dᴀᴛᴀʙᴀsᴇ : MᴏɴɢᴏDB
║┣⪼🛠️Bᴜɪʟᴅ Sᴛᴀᴛᴜs : ᴠ1.0.0 [ ꜱᴛᴀʙʟᴇ ]
║╰━━━━━━━━━━━━━━━➣
╚══════════════════❍⊱❁۪۪
</b>"""
  STATUS_TXT = """
╔════❰ ʙᴏᴛ sᴛᴀᴛᴜs  ❱═❍⊱❁۪۪
║╭━━━━━━━━━━━━━━━➣
║┣⪼**⏳ ʙᴏᴛ ᴜᴘᴛɪᴍᴇ:**`{}`
║┃
║┣⪼**👱 Tᴏᴛᴀʟ Usᴇʀs:** `{}`
║┃
║┣⪼**🤖 Tᴏᴛᴀʟ Bᴏᴛs:** `{}`
║┃
║┣⪼**🔃 Fᴏʀᴡᴀʀᴅɪɴɢs:** `{}`
║┃
║╰━━━━━━━━━━━━━━━➣
╚══════════════════❍⊱❁۪۪
"""
  FROM_MSG = "<b>❪ SET SOURCE CHAT ❫\n\nForward the last message of the source chat, or send its link.\n/cancel - Cancel this process</b>"
  TO_MSG = "<b>❪ CHOOSE TARGET CHAT ❫\n\nChoose your target chat from the given buttons.\n/cancel - Cancel this process</b>"
  SKIP_MSG = "<b>❪ SET NUMBER OF MESSAGES TO SKIP ❫</b>\n\n<b>The number of messages you enter will be skipped and the rest will be forwarded.\nDefault Skip Number =</b> <code>0</code>\n<code>eg: You enter 0 = 0 messages skipped\n You enter 5 = 5 messages skipped</code>\n/cancel <b>- Cancel this process</b>"
  CANCEL = "<b>Process Cancelled Successfully!</b>"
  BOT_DETAILS = "<b><u>📄 BOT DETAILS</b></u>\n\n<b>➣ NAME:</b> <code>{}</code>\n<b>➣ BOT ID:</b> <code>{}</code>\n<b>➣ USERNAME:</b> @{}"
  USER_DETAILS = "<b><u>📄 USERBOT DETAILS</b></u>\n\n<b>➣ NAME:</b> <code>{}</code>\n<b>➣ USER ID:</b> <code>{}</code>\n<b>➣ USERNAME:</b> @{}"  
         
  TEXT = """
╔════❰ ғᴏʀᴡᴀʀᴅ sᴛᴀᴛᴜs  ❱═❍⊱❁۪۪
║╭━━━━━━━━━━━━━━━➣
║┣⪼<b>🕵 ғᴇᴛᴄʜᴇᴅ Msɢ :</b> <code>{}</code>
║┃
║┣⪼<b>✅ sᴜᴄᴄᴇssғᴜʟʟʏ Fᴡᴅ :</b> <code>{}</code>
║┃
║┣⪼<b>👥 ᴅᴜᴘʟɪᴄᴀᴛᴇ Msɢ :</b> <code>{}</code>
║┃
║┣⪼<b>🗑 ᴅᴇʟᴇᴛᴇᴅ Msɢ :</b> <code>{}</code>
║┃
║┣⪼<b>🪆 Sᴋɪᴘᴘᴇᴅ Msɢ :</b> <code>{}</code>
║┃
║┣⪼<b>🔁 Fɪʟᴛᴇʀᴇᴅ Msɢ :</b> <code>{}</code>
║┃
║┣⪼<b>📊 Cᴜʀʀᴇɴᴛ Sᴛᴀᴛᴜs:</b> <code>{}</code>
║┃
║┣⪼<b>𖨠 Pᴇʀᴄᴇɴᴛᴀɢᴇ:</b> <code>{}</code> %
║╰━━━━━━━━━━━━━━━➣ 
╚════❰ {} ❱══❍⊱❁۪۪
"""
  PROGRESS = """📊 ᴘᴇʀᴄᴇɴᴛᴀɢᴇ: {0} %
🕵 ғᴇᴛᴄʜᴇᴅ: {1}
✅ ғᴏʀᴡᴀʀᴅᴇᴅ: {2}
⏳ ʀᴇᴍᴀɪɴɪɴɢ: {3}
🔁 sᴛᴀᴛᴜs: {4}
⏰ ᴛɪᴍᴇ ʟᴇғᴛ: {5}
⌛ ʀᴜɴɴɪɴɢ: {6}"""
  DUPLICATE_TEXT = """
╔════❰ ᴜɴᴇǫᴜɪғʏ sᴛᴀᴛᴜs ❱═❍⊱❁۪۪
║╭━━━━━━━━━━━━━━━➣
║┣⪼ <b>ғᴇᴛᴄʜᴇᴅ ғɪʟᴇs:</b> <code>{}</code>
║┃
║┣⪼ <b>ᴅᴜᴘʟɪᴄᴀᴛᴇ ᴅᴇʟᴇᴛᴇᴅ:</b> <code>{}</code> 
║╰━━━━━━━━━━━━━━━➣
╚════❰ {} ❱══❍⊱❁۪۪
"""
  DOUBLE_CHECK = """<b><u>DOUBLE CHECKING ⚠️</u></b>
<code>Before forwarding, check the following and then click the Yes button</code>

<b>★ YOUR BOT:</b> [{botname}](t.me/{botuname})
<b>★ FROM CHANNEL:</b> `{from_chat}`
<b>★ TO CHANNEL:</b> `{to_chat}`
<b>★ SKIP MESSAGES:</b> `{skip}`

<i>° [{botname}](t.me/{botuname}) must be an admin in the **TARGET CHAT**</i> (`{to_chat}`)
<i>° If the **SOURCE CHAT** is private, your userbot must be a member or your bot must be an admin there</i>

<b>If everything above is correct, click the Yes button</b>"""
  
SETTINGS_TXT = """<b>Change your settings as you wish</b>"""
