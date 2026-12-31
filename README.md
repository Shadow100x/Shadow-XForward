<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:22015C,50:871F50,100:F44043&height=200&section=header&text=Shadow%20XForward&fontSize=46&fontColor=FFFFFF&fontAlignY=40&desc=Telegram%20Message%20Forwarding%20Bot&descAlignY=62&descAlign=50" width="100%" alt="Shadow XForward"/>
  <img src="https://readme-typing-svg.demolab.com?font=Poppins&weight=600&size=22&duration=3000&pause=800&color=20B2AA&center=true&vCenter=true&width=540&height=30&lines=Fast+Batch+Forwarding;Auto+Forward+with+Edit+%26+Delete+Sync;No+%22Forwarded+from%22+Label;Smart+Filters+%26+Duplicate+Skipping;Custom+Captions+%26+Buttons;Resumes+After+Restart" alt="Batch forwarding, auto forward with sync, filters, custom captions, auto-resume"/>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10-4B0082?style=for-the-badge&logo=python&logoColor=white" alt="Python"><br>
  <img src="https://img.shields.io/badge/Kurigram-MTProto-6A0DAD?style=for-the-badge&logo=telegram&logoColor=white" alt="Kurigram"><br>
  <img src="https://img.shields.io/badge/Docker-Ready-9D174D?style=for-the-badge&logo=docker&logoColor=white" alt="Docker"><br>
  <img src="https://img.shields.io/badge/MongoDB-Database-0F766E?style=for-the-badge&logo=mongodb&logoColor=white" alt="MongoDB"><br>
  <img src="https://img.shields.io/badge/License-MIT-B45309?style=for-the-badge" alt="License">
</p>

<p align="center"><a href="http://t.me/ShadowXForwardBot"><img src="https://img.shields.io/badge/Demo%20Bot-Telegram-E5484D?style=for-the-badge&logo=telegram&logoColor=white" alt="Demo Bot"></a></p>

---

## 📌 Features

| 🚀 Forwarding | 🧹 Filtering | ⚙️ Management |
| :--- | :--- | :--- |
| 🤖 **Public forwarding** (bot) | ♻️ **Skip duplicates** | 📝 **Custom caption** |
| 👤 **Private forwarding** (userbot) | 📂 **Message type filters** | 🔘 **Custom buttons** |
| ⚡ **Auto forward** new posts | 📏 **Size, keyword and extension filters** | 🎯 **Saved sources and targets** |
| 📦 **Adjustable batch size and delay** | 🚫 **Word blacklist and whitelist** | 🧭 **Rich help and settings dashboard** |
| ⏸ **Pause, resume and cancel** | ✏️ **Header, footer, replace** | 🎁 **Premium with Stars, UPI and referrals** |
| 🔄 **Auto-resume** after restart | 🔗 **Remove links, usernames, hashtags** | 📊 **Stats and new-user logs** |
| 🔁 **Sync edits and deletions** | 🔤 **Monospace words and preview control** | 📢 **Broadcast** |

---

## 🚀 Run

Set the environment variables below first (for Docker, put them in a `.env` file).

```bash
# Local
pip install -r requirements.txt
python3 main.py

# Docker
docker build -t shadow-xforward .
docker run --env-file .env -p 8000:8000 shadow-xforward
```

---

## 🔑 Environment Variables

| Variable | Required | Description |
| :--- | :---: | :--- |
| `API_ID` | Yes | API ID from [my.telegram.org](https://my.telegram.org) |
| `API_HASH` | Yes | API hash from [my.telegram.org](https://my.telegram.org) |
| `BOT_TOKEN` | Yes | Token from [@BotFather](https://t.me/BotFather) |
| `BOT_OWNER` | Yes | Telegram user ID of the owner |
| `DATABASE_URI` | Yes | MongoDB connection string |
| `LOG_CHANNEL` | No | Channel ID for new-user logs (bot must be admin) |
| `UPI_ID` | No | Shows a UPI payment option |
| `PREMIUM_PIC` | No | Image link for `/premium` |
| `PICS_URL` | No | Random picture service for the welcome message |
| `WELCOME_PICS` | No | Backup picture links, separated by spaces |
| `DATABASE_NAME` | No | Database name |

---

## 🎮 Commands

| Command | Description | Access |
| :--- | :--- | :---: |
| `/start` | Check that the bot is alive | Everyone |
| `/help` | Show all commands | Everyone |
| `/forward` | Forward messages | Everyone |
| `/unequify` | Delete duplicate media in chats | Everyone |
| `/settings` | Configure your settings | Everyone |
| `/pause` | Pause your ongoing task | Everyone |
| `/resume` | Resume a paused task | Everyone |
| `/settarget` | Add a target channel | Everyone |
| `/targets` | See saved targets | Everyone |
| `/deltarget` | Remove a target | Everyone |
| `/setsource` | Add a source channel | Everyone |
| `/sources` | See saved sources and forward | Everyone |
| `/delsource` | Remove a source | Everyone |
| `/autoforward` | Manage auto forward | Everyone |
| `/stats` | View bot statistics | Everyone |
| `/premium`, `/myplan`, `/refer` | Premium plans, your plan, referrals | Everyone |
| `/header`, `/footer`, `/replace`, `/remove`, `/mono` | Change message text | Premium |
| `/blacklist`, `/whitelist`, `/preview`, `/myrules` | Word filters and previews | Everyone |
| `/sync` | Copy edits and deletions in auto forward | Premium |
| `/paysupport` | Payment help and terms | Everyone |
| `/addpremium`, `/removepremium`, `/refund` | Manage premium | Owner |
| `/filters`, `/sizewords` | Media types, size limits, keywords and extensions | Everyone |
| `/stop` | Stop your ongoing task | Everyone |
| `/reset` | Reset your settings | Everyone |
| `/restart` | Restart the server | Owner |
| `/resetall` | Reset all users' settings | Owner |
| `/broadcast` | Message all bot users | Owner |

---

## 📜 License & Credits

- Licensed under the [MIT License](LICENCE).
- GitHub: [Shadow100x](https://github.com/Shadow100x)

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:22015C,50:871F50,100:F44043&height=100&section=footer" width="100%" alt="Footer"/>
</p>
