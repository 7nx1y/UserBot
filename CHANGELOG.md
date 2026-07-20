# Changelog

All notable changes to ¥$BÖT are documented here.

---

## [2.0.0] — 2025

### Added
- **Jiya AI Mode** — full conversational AI persona powered by Groq (LLaMA 3) with per-user memory, personality adaptation, and life memories
- **Roast Mode** — AI-powered continuous roast sessions (`¥roast`, `¥rroast`, `¥stoproast`) with conversation memory
- **AI Spam** — AI-generated message spam (`¥aispam on/off`)
- **Bot Fleet** — manage multiple bot tokens simultaneously; fleet-wide spam, flood, react, gcnc, swipe
- **Macros** — chain commands + delays + messages into a single trigger keyword
- **Auto-Reply** — global keyword → response rules across all chats
- **Triggers** — per-chat keyword → text or media response rules
- **NCEMO** — loop group name + random emoji combinations
- **Swipe Spam** — non-stop reply to a specific message
- **Super Swipe** — 5 replies per message trigger
- **Nuclear commands** — `¥muteall`, `¥unmuteall`, `¥demoteall`
- **Purge** — delete ALL messages from a specific user in a chat
- **Notes** — save and retrieve personal notes anywhere
- **Sudo users** — grant other accounts access to your bot
- **Anti-link** — auto-delete messages with links
- **Welcome messages** — auto-greet new group members
- **AFK mode** — auto-reply when mentioned while away
- **Schedule / Remind** — delayed messages and DM reminders
- **Voice / TTS** — text-to-voice with gTTS and edge-tts (20+ languages)
- **Groq model management** — `¥listmodels`, `¥setmodel`, auto-fallback on rate limit
- **Customizable prefix** — `¥setprefix [char]`
- **STFU / UNSTFU** — silently auto-delete a specific user's messages
- **Text effects** — mock, aesthetic, zalgo, morse, bigtext, base64, calculator
- **Ghost ping, countdown, typewriter, faketyping** — trick utilities
- **Panel** — comprehensive live status dashboard
- **8-page help system** — `¥help [1-8]`

### Changed
- Rewritten as a class-based architecture (`YSBot`) for cleaner state management
- All persistent data moved to `data/` JSON files — no database required
- Flood wait handling improved with automatic retry and per-command locks
- React system now uses per-chat async locks to prevent cross-chat blocking

---

## [1.0.0] — 2024

- Initial release
