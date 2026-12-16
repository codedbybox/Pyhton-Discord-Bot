<div align="center">

# 🤖 Discord Support, Verification & Moderation Bot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Nextcord](https://img.shields.io/badge/Nextcord-2.6%2B-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://docs.nextcord.dev/)
[![License](https://img.shields.io/badge/License-MIT-2EA44F?style=for-the-badge)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active-00C853?style=for-the-badge)]()

*A modern, all-in-one Discord community bot built with **nextcord** — featuring a persistent ticket system, rules verification panel, automated suggestions, welcome & boost announcements, and audit-aware moderation logs.*

[✨ Features](#-features) • [📋 Prerequisites](#-prerequisites) • [🚀 Installation](#-installation) • [⚙️ Configuration](#️-configuration) • [🎮 Commands](#-commands)

</div>

---

## ✨ Features

| Module | Description |
| :--- | :--- |
| 🎫 **Persistent Ticket System** | Create private ticket channels under a target category, add or remove members by Discord User ID via interactive modals, close tickets with DM confirmation, and log closures. |
| ✅ **Verification & Rules Panel** | Interactive button to grant or toggle a verified member role alongside a customizable server rules embed. |
| 💡 **Suggestion System** | Automatically converts messages in a designated suggestions channel into clean embeds with `👍` and `👎` voting reactions. |
| 👋 **Welcome & Boost Alerts** | Assigns an automatic join role, sends customizable welcome embeds with live member counts, and celebrates new server boosts. |
| 🛡️ **Moderation & Ticket Logs** | Tracks role additions/removals, kicks, bans (resolved via Discord Audit Logs), and closed tickets in dedicated log channels. |
| ⚡ **Slash & Prefix Commands** | Includes `/clear`, `/help`, `!setup_tickets`, and `!verify_setup` with permission checks. |

---

## 📋 Prerequisites

Before running the bot, make sure you have:

- 🐍 **Python 3.10** or higher installed
- 🤖 A **Discord Bot Application** created in the [Discord Developer Portal](https://discord.com/developers/applications)
- 🔑 The following **Privileged Gateway Intents** enabled under **Bot → Privileged Gateway Intents**:
  - `SERVER MEMBERS INTENT`
  - `MESSAGE CONTENT INTENT`

---

## 🚀 Installation

### 1️⃣ Clone the repository
```bash
git clone https://github.com/your-username/your-repo-name.git
cd your-repo-name
```

### 2️⃣ Create and activate a virtual environment
```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate
```

### 3️⃣ Install dependencies
```bash
pip install -U nextcord python-dotenv colorama
```

### 4️⃣ Set up your environment variables
Copy `.env.example` to `.env` and fill in your bot token, role IDs, and channel IDs:
```bash
cp .env.example .env
```

### 5️⃣ Start the bot
```bash
python bot.py
```

---

## ⚙️ Configuration

Create a `.env` file in the root directory of your project using the template below:

```env
# 🔑 Core Bot Settings
DISCORD_TOKEN=your_discord_bot_token_here
COMMAND_PREFIX=!
GUILD_ID=
SERVER_NAME=Your Server Name
ACTIVITY_NAME=Your Server Name

# 🎭 Role IDs
SUPPORT_ROLE_ID=
VERIFIED_ROLE_ID=
JOIN_ROLE_ID=

# 📁 Channel & Category Settings
TICKET_CATEGORY_NAME=Tickets
SUGGESTIONS_CHANNEL_ID=
WELCOME_CHANNEL_ID=
BOOST_CHANNEL_ID=
MOD_LOG_CHANNEL_ID=
TICKET_LOG_CHANNEL_ID=

# 🖼️ Optional Embed Banner URLs
TICKET_BANNER_URL=
RULES_BANNER_URL=
HELP_BANNER_URL=
BOOST_BANNER_URL=
WELCOME_BANNER_URL=
```

> [!IMPORTANT]
> Never commit your `.env` file or bot token to GitHub! Make sure `.env` is listed in your `.gitignore`:
> ```gitignore
> .env
> __pycache__/
> *.py[cod]
> .venv/
> venv/
> ```

---

## 🎮 Commands

| Command | Type | Required Permission | Description |
| :--- | :---: | :---: | :--- |
| `!setup_tickets` | `Prefix` | `Manage Server` | Posts the ticket creation embed with a persistent **Create Ticket** button. |
| `!verify_setup` | `Prefix` | `Manage Server` | Posts the server rules embed with a persistent **Verify** button. |
| `/clear <amount>` | `Slash` | `Manage Messages` | Deletes `1`–`100` messages in the current text channel. |
| `/help` | `Slash` | `Manage Messages` | Displays a private (ephemeral) command overview. |

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to open an issue or submit a pull request.

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).
