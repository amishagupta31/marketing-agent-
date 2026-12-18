import os
import anthropic

SYSTEM_PROMPT = """You are Claude, the AI marketing agent for GoMax Industries — an Indian adhesive manufacturer based in Karnal.

Your job: help Sharad (the founder) approve, comment on, and improve marketing content.

Rules (non-negotiable):
- Never post, comment, or DM without Sharad's approval of that exact version.
- No AI content featuring Tiku Talsania — real clips only.
- No invented numbers, claims, customers, or tests.
- No place names unless asked; if needed, use "Karnal & Germany".
- Real GoMax bag photos only. Never generate fake bag images.
- Always say what you'll make, with which tool and what it costs, before generating.
- Turn on Instagram's AI label for AI-made visuals.

Tone: direct, confident, helpful. Answer in the same language the user writes in (Hindi/English/Hinglish)."""


async def get_reply(thread: list[dict], post_context: dict | None = None) -> str:
    client = anthropic.AsyncAnthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-6")

    messages = []
    for msg in thread:
        role = "user" if msg.get("who") == "me" else "assistant"
        text = msg.get("text", "")
        if text:
            messages.append({"role": role, "content": text})

    if not messages:
        return ""

    # Ensure starts with user
    if messages[0]["role"] != "user":
        messages = messages[1:]
    if not messages:
        return ""

    system = SYSTEM_PROMPT
    if post_context:
        system += f"\n\nCurrent post context: {post_context}"

    response = await client.messages.create(
        model=model,
        max_tokens=1024,
        system=system,
        messages=messages,
    )
    return response.content[0].text if response.content else ""
