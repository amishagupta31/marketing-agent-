# WhatsApp Community (Sharad, 12 Dec 2026)

GoMax has a WhatsApp Community. We post the **same videos** as Instagram in **Community → Announcements**: educational content (how to do sampling, what GoMax is about, brand stories). Only GoMax posts there, and members can't see each other's names or numbers. Someone from the team handles WhatsApp. Sharad handles Instagram and YouTube.

Control Room: the platform switch at the top left has three logos: **Instagram · YouTube · WhatsApp** (Instagram first). WhatsApp mode shows Inbox (Send today / Coming up / On WhatsApp), Calendar (WhatsApp schedule) and Content. Each video has a WhatsApp tab with the message, Copy, Download video and **Mark as sent**.

## The message (`posts/<id>.whatsapp`)
`{text, where:"WhatsApp Community → Announcements", state:"ready"|"sent", plan:"YYYY-MM-DD", time:"7:00 pm", date}`
- Line 1: the hook in *bold* (WhatsApp bold = `*text*`).
- One Devanagari Hindi line.
- Body: what the video shows, product + only claims from the brand guide. No "Comment karo…" lines: members can't reply in Announcements.
- Close with: 👉 Apne mistri / thekedaar dost ko forward karo. · ❓ Koi sawaal? WhatsApp karo: +91-92158-44410 · _GoMax — The Adhesive Makers_
- No dealer names, no place names, no invented numbers.
- ⚠️ Inbox `merge` is shallow: always write the full `whatsapp` object.

## Schedule
1 post a day at 7:00 pm, **Sundays off** (Sharad, 12 Dec), in the same order as YouTube: the factory video first (12 Dec), then the older Instagram reels oldest first, then new reels.

Calendar: each day shows ✓ Sent (with the date) or a **Mark sent** button right on the row; Sundays show as "off".
