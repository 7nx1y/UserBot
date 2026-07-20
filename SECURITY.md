# Security Policy

## ⚠️ Critical: Protecting Your Session File

The `ysbot_session.session` file that Telethon creates grants **complete access to your Telegram account**. Anyone who obtains this file can:
- Read all your messages
- Send messages as you
- Access all your chats and contacts
- Modify your profile

**Never:**
- Commit `ysbot_session.session` to any repository
- Share it with anyone
- Store it in a public cloud location

The `.gitignore` in this project already excludes `*.session` files. Double-check before every `git push`.

## Protecting Your API Credentials

Your `API_ID` and `API_HASH` from [my.telegram.org](https://my.telegram.org) are also sensitive. If you believe they've been compromised:

1. Go to [https://my.telegram.org](https://my.telegram.org)
2. Navigate to **API development tools**
3. Revoke and regenerate your API hash

## Protecting Your Groq API Key

If your Groq API key (`gsk_...`) is exposed:
1. Go to [https://console.groq.com](https://console.groq.com)
2. Navigate to **API Keys**
3. Delete the compromised key and create a new one
4. Update it in the bot with `¥addapikey NEW_KEY`

## Reporting Vulnerabilities

If you discover a security issue in this project, contact the author privately:

**Telegram:** [@liwisolos](https://t.me/liwisolos)

Please do not open a public GitHub issue for security vulnerabilities.
