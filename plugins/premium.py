# Shadow XForward | 𝙇𝙤𝙧𝙙 𝙎𝙝𝙖𝙙𝙤𝙬
# GitHub: https://github.com/Shadow100x

"""Premium plans: Telegram Stars, UPI (manual approval) and referrals."""
import time
from datetime import datetime, timezone
from database import db
from config import Config
from pyrogram import Client, filters
from pyrogram.enums import ButtonStyle
from pyrogram.types import (InlineKeyboardButton as Button, InlineKeyboardMarkup as Markup,
                            LabeledPrice, InputMediaPhoto)
from pyrogram import types

# days: (stars, rupees). Change prices here.
PLANS = {7: (25, 50), 30: (75, 150), 90: (200, 400), 365: (700, 1400)}
REFERRALS_NEEDED, REFERRAL_DAYS = 5, 3
FREE = {'job': 2000, 'targets': 2, 'sources': 2, 'auto': 1, 'words': 3}
PAID = {'job': None, 'targets': 30, 'sources': 30, 'auto': 10, 'words': 100}

async def is_premium(user_id):
    if int(user_id) == Config.BOT_OWNER:
        return True
    return await db.premium_until(user_id) > time.time()

async def limit(user_id, name):
    return (PAID if await is_premium(user_id) else FREE)[name]

async def add_days(user_id, days):
    until = max(await db.premium_until(user_id), time.time()) + days * 86400
    await db.set_premium(user_id, until)
    return until

def date(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime('%d %b %Y')

async def plan_name(user_id):
    if int(user_id) == Config.BOT_OWNER:
        return "Owner (Premium)"
    until = await db.premium_until(user_id)
    return f"Premium till {date(until)}" if until > time.time() else "Free"

async def add_referral(client, new_user, referrer):
    """Called only for people who never used the bot before."""
    if referrer == new_user or not await db.is_user_exist(referrer):
        return
    count = await db.add_referral(new_user, referrer)
    if count % REFERRALS_NEEDED == 0:
        await add_days(referrer, REFERRAL_DAYS)
        try:
            await client.send_message(referrer, f"<b>🎁 {REFERRALS_NEEDED} friends joined! You got {REFERRAL_DAYS} days of Premium.</b>")
        except Exception as e:
            print(f"Referral notice error: {e}")

# ---------------- screens ----------------
def table(rows):
    cell = types.RichBlockTableCell
    return types.InputRichBlockTable(
        cells=[[cell(text=c, is_header=(i == 0), align='left', valign='middle') for c in row] for i, row in enumerate(rows)],
        is_bordered=True, is_striped=True)

def buttons(*row):
    return types.InputRichBlockButtons(buttons=[
        types.RichMessageButton(text=t, callback_data=d, style=s) for t, d, s in row])

def premium_blocks(plan, owner=False):
    blocks = []
    if Config.PREMIUM_PIC:
        blocks.append(types.InputRichBlockPhoto(photo=InputMediaPhoto(Config.PREMIUM_PIC)))
    blocks += [
        types.InputRichBlockSectionHeading(text="🎁 Premium Features", size=2),
        types.InputRichBlockParagraph(text=f"Your plan: {plan}"),
        table([["Feature", "Free", "Premium"],
               ["Task limit", f"{FREE['job']:,}", "Unlimited"],
               ["Chats", f"{FREE['targets']} / {FREE['sources']}", f"{PAID['targets']} / {PAID['sources']}"],
               ["Auto rules", str(FREE['auto']), str(PAID['auto'])],
               ["Word lists", str(FREE['words']), str(PAID['words'])],
               ["Header", "✗", "✓"],
               ["Footer", "✗", "✓"],
               ["Replace", "✗", "✓"],
               ["Remove", "✗", "✓"],
               ["Mono", "✗", "✓"],
               ["Sync", "✗", "✓"]]),
        types.InputRichBlockSectionHeading(text="🎖 Available Plans", size=3),
        table([["Duration", "Stars ⭐", "UPI ₹"]] + [[f"{d} days", str(s), str(r)] for d, (s, r) in PLANS.items()]),
    ]
    if owner:   # only admins see this
        blocks.append(types.InputRichBlockParagraph(text="Admin: /addpremium user_id days"))
    blocks.append(buttons(("⭐ Stars", "prem#stars", ButtonStyle.PRIMARY), ("💳 UPI", "prem#upi", ButtonStyle.PRIMARY)))
    blocks.append(buttons(("🤝 Refer Friends", "prem#refer", ButtonStyle.PRIMARY)))
    blocks.append(buttons(("❌ Close", "close_btn", ButtonStyle.DANGER)))
    return blocks

async def show_premium(client, user_id, message=None, reply_to=None):
    plan = await plan_name(user_id)
    rich = types.InputRichMessage(blocks=premium_blocks(plan, user_id == Config.BOT_OWNER))
    try:
        if message:
            await client.edit_message_text(user_id, message.id, rich_message=rich)
        else:
            await client.send_rich_message(user_id, rich,
                reply_parameters=types.ReplyParameters(message_id=reply_to) if reply_to else None)
    except Exception as e:
        print(f"Rich premium screen error: {e}")
        text = f"<b>🎁 Premium</b>\n\nYour plan: {plan}\n\n" + "\n".join(f"• {d} days - {s} ⭐" for d, (s, _) in PLANS.items())
        await client.send_message(user_id, text, reply_markup=Markup([[Button("⭐ Buy with Stars", callback_data="prem#stars", style=ButtonStyle.PRIMARY)]]))

async def refer_text(client, user_id):
    me = client.me or await client.get_me()
    count = await db.referral_count(user_id)
    return ("<b><u>🤝 Refer and earn Premium</u></b>\n\n"
            f"<b>Every {REFERRALS_NEEDED} new users who join with your link give you {REFERRAL_DAYS} days of Premium.</b>\n\n"
            f"Your link:\nhttps://t.me/{me.username}?start=ref_{user_id}\n\n<b>Friends joined:</b> {count}")

# ---------------- commands ----------------
@Client.on_message(filters.private & filters.command(['premium']))
async def premium_command(client, message):
    await show_premium(client, message.from_user.id, reply_to=message.id)

@Client.on_message(filters.private & filters.command(['myplan']))
async def myplan_command(client, message):
    await message.reply_text(f"<b>Your plan:</b> {await plan_name(message.from_user.id)}")

@Client.on_message(filters.private & filters.command(['refer']))
async def refer_command(client, message):
    await message.reply_text(await refer_text(client, message.from_user.id))

@Client.on_message(filters.private & filters.command(['paysupport', 'terms']))
async def support_command(client, message):
    await message.reply_text(
        "<b><u>Payments and terms</u></b>\n\n"
        "• Premium unlocks extra bot features for the period you buy. It does not renew by itself.\n"
        "• Use the bot only for content you have the right to share.\n"
        "• For payment problems or refunds, contact @CineVerseSupport with a screenshot.")

@Client.on_message(filters.private & filters.command(['addpremium', 'removepremium']) & filters.user(Config.BOT_OWNER))
async def owner_premium(client, message):
    parts = message.command
    try:
        user_id = int(parts[1])
        if parts[0].lower() == 'removepremium':
            await db.set_premium(user_id, 0)
            return await message.reply_text("<b>Premium removed.</b>")
        until = await add_days(user_id, int(parts[2]))
    except (IndexError, ValueError):
        return await message.reply_text("<b>Use:</b> <code>/addpremium user_id days</code> or <code>/removepremium user_id</code>")
    await message.reply_text(f"<b>Premium added till {date(until)}.</b>")
    try:
        await client.send_message(user_id, f"<b>🎉 Premium is active till {date(until)}.</b>")
    except Exception as e:
        print(f"Premium notice error: {e}")

@Client.on_message(filters.private & filters.command(['refund']) & filters.user(Config.BOT_OWNER))
async def refund_command(client, message):
    try:
        user_id, charge = int(message.command[1]), message.command[2]
        payment = await db.get_payment(charge)
        if not payment or payment['user_id'] != user_id:
            return await message.reply_text("<b>Payment not found.</b>")
        await client.refund_star_payment(user_id, charge)
    except (IndexError, ValueError):
        return await message.reply_text("<b>Use:</b> <code>/refund user_id charge_id</code>")
    except Exception as e:
        return await message.reply_text(f"<b>Refund failed:</b> <code>{e}</code>")
    await db.set_premium(user_id, max(await db.premium_until(user_id) - payment['days'] * 86400, 0))
    await db.delete_payment(charge)
    await message.reply_text("<b>Stars refunded and premium days removed.</b>")

# ---------------- buying ----------------
@Client.on_callback_query(filters.regex(r'^prem#'))
async def premium_buttons(client, query):
    user_id = query.from_user.id
    action, *args = query.data.split("#")[1:]
    if action == "open":
        await query.answer()
        return await show_premium(client, user_id)
    if action == "stars":
        rows = [[Button(f"{d} days - {s} ⭐", callback_data=f"prem#buy#{d}", style=ButtonStyle.PRIMARY)] for d, (s, _) in PLANS.items()]
        await query.answer()
        return await client.send_message(user_id, "<b>Choose a plan to pay with Telegram Stars 👇</b>", reply_markup=Markup(rows))
    if action == "buy":
        days = int(args[0])
        await query.answer()
        return await client.send_invoice(user_id, title=f"Premium {days} days",
            description="Unlocks premium features of Shadow XForward.", payload=f"prem:{days}",
            currency="XTR", prices=[LabeledPrice(f"{days} days", PLANS[days][0])])
    if action == "refer":
        await query.answer()
        return await client.send_message(user_id, await refer_text(client, user_id))
    if action == "upi":
        await query.answer()
        if not Config.UPI_ID:
            return await client.send_message(user_id,
                "<b>💳 UPI ID - Not available right now.</b>\n\n<b>Please pay with Telegram Stars.</b>",
                reply_markup=Markup([[Button("⭐ Pay with Stars", callback_data="prem#stars", style=ButtonStyle.PRIMARY)]]))
        prices = "\n".join(f"• {d} days - ₹{r}" for d, (_, r) in PLANS.items())
        try:
            shot = await client.ask(chat_id=user_id, filters=filters.photo | filters.text, text=(
                f"<b><u>💳 Pay with UPI</u></b>\n\n{prices}\n\n<b>UPI ID:</b> <code>{Config.UPI_ID}</code>\n\n"
                "<b>After paying, send the payment screenshot here.</b>\n/cancel - Cancel this process"))
        except Exception:
            return
        if not shot.photo:
            return await shot.reply_text("<b>Process cancelled.</b>")
        rows = [[Button(f"✅ {d}d", callback_data=f"prem#ok#{user_id}#{d}", style=ButtonStyle.SUCCESS) for d in PLANS],
                [Button("✖️ Reject", callback_data=f"prem#no#{user_id}", style=ButtonStyle.DANGER)]]
        await client.send_photo(Config.BOT_OWNER, shot.photo.file_id,
            caption=f"<b>UPI payment</b>\nUser: <code>{user_id}</code>\nCheck your account before approving.", reply_markup=Markup(rows))
        return await shot.reply_text("<b>Screenshot sent. Premium is added after it is checked.</b>")
    if action in ("ok", "no"):
        if user_id != Config.BOT_OWNER:
            return await query.answer("Only the owner can do this.", show_alert=True)
        buyer = int(args[0])
        await query.message.edit_reply_markup(None)
        if action == "ok":
            until = await add_days(buyer, int(args[1]))
            note, mine = f"<b>🎉 Payment approved. Premium is active till {date(until)}.</b>", "Approved"
        else:
            note, mine = "<b>Your payment could not be verified. Contact @CineVerseSupport.</b>", "Rejected"
        await query.answer(mine, show_alert=True)
        await client.send_message(buyer, note)

@Client.on_pre_checkout_query()
async def checkout(client, query):
    payload = query.invoice_payload
    days = payload[5:] if payload.startswith("prem:") else ""
    good = days.isdigit() and int(days) in PLANS and query.total_amount == PLANS[int(days)][0]
    await client.answer_pre_checkout_query(query.id, ok=bool(good), error_message=None if good else "This plan has changed. Open /premium again.")

@Client.on_message(filters.private & filters.successful_payment)
async def paid(client, message):
    payment = message.successful_payment
    days = int(payment.invoice_payload[5:])
    charge = payment.telegram_payment_charge_id
    if await db.add_payment(message.chat.id, charge, days):   # never counted twice
        until = await add_days(message.chat.id, days)
        await message.reply_text(f"<b>🎉 Thank you! Premium is active till {date(until)}.</b>")
        try:
            await client.send_message(Config.BOT_OWNER, f"<b>⭐ Stars payment</b>\nUser: <code>{message.chat.id}</code>\nDays: {days}\nCharge: <code>{charge}</code>")
        except Exception as e:
            print(f"Owner notice error: {e}")
