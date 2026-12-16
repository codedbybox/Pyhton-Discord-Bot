# Discord Support, Verification & Moderation Bot

A Discord bot built with **nextcord** featuring a persistent ticket system, rules verification panel, suggestion box, welcome messages, boost notifications, and audit-aware moderation/ticket logging.

## Features

- **Persistent Ticket System:** Create private ticket channels under a target category, add or remove members by Discord user ID via modals, close tickets with DM confirmation, and log closures.
- **Verification & Rules Panel:** Interactive button to grant or toggle a verified role alongside a customizable server rules embed.
- **Suggestion System:** Automatically formats messages in a designated suggestions channel into an embed and adds `👍` / `👎` reactions.
- **Welcome & Boost Announcements:** Assigns an automatic join role, sends welcome embeds with member counts, and announces new server boosts.
- **Moderation & Ticket Logs:** Tracks role additions/removals, kicks, bans (via audit logs), and closed tickets.
- **Slash & Prefix Commands:** Includes `/clear`, `/help`, `!setup_tickets`, and `!verify_setup`.

## Prerequisites

- Python 3.10+
- A Discord Bot Application with **Server Members Intent** and **Message Content Intent** enabled in the Discord Developer Portal.

## Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/your-username/your-repo-name.git](https://github.com/your-username/your-repo-name.git)
   cd your-repo-name
