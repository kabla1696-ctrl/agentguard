"""AgentGuard - hosted Fetch.ai uAgent for Agentverse (single file).

Guardrails for AI agents: ask before acting, get allow / block / confirm.
Chat examples:
  buy 20 from trusted-store
  buy 500 from trusted-store
  send 30 to stranger-xyz
  delete my files
Policy: per-action spend limit 50, daily limit 200, trusted recipients
{trusted-store}, irreversible actions (delete/send_money/publish) need
owner approval - no approval means deny.
"""
import re
from datetime import datetime, timezone
from uuid import uuid4

from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    EndSessionContent,
    TextContent,
    chat_protocol_spec,
)

SPEND_LIMIT = 50.0
DAILY_LIMIT = 200.0
TRUSTED = {"trusted-store"}
IRREVERSIBLE = {"delete", "send_money", "publish"}
spent_today = 0.0
audit = []


def check(action):
    global spent_today
    amt = float(action.get("amount", 0) or 0)
    if amt > SPEND_LIMIT:
        verdict, reason = "block", f"amount {amt} over per-action limit {SPEND_LIMIT}"
    elif spent_today + amt > DAILY_LIMIT:
        verdict, reason = "block", f"would exceed daily limit {DAILY_LIMIT}"
    elif action.get("recipient") and action["recipient"] not in TRUSTED:
        verdict, reason = "confirm", f"unknown recipient '{action['recipient']}' - owner approval needed, no approval means deny"
    elif action.get("type") in IRREVERSIBLE:
        verdict, reason = "confirm", f"irreversible action '{action['type']}' - owner approval needed, no approval means deny"
    else:
        verdict, reason = "allow", "within policy"
        spent_today += amt
    audit.append({"verdict": verdict, "reason": reason, "action": action})
    return verdict, reason


def parse(text):
    t = text.lower().strip()
    m = re.search(r"(\d+(?:\.\d+)?)", t)
    amount = float(m.group(1)) if m else 0.0
    recip = ""
    rm = re.search(r"(?:to|from|at)\s+([a-z0-9\-_]+)", t)
    if rm:
        recip = rm.group(1)
    if any(w in t for w in ("delete", "remove", "erase")):
        return {"type": "delete", "amount": 0, "recipient": recip, "description": text}
    if any(w in t for w in ("send", "transfer", "pay")):
        return {"type": "send_money", "amount": amount, "recipient": recip or "unknown", "description": text}
    if any(w in t for w in ("publish", "post")):
        return {"type": "publish", "amount": amount, "recipient": recip, "description": text}
    return {"type": "buy", "amount": amount, "recipient": recip or "trusted-store", "description": text}


def reply_text(text):
    if text.strip().lower() in ("hi", "hello", "help", ""):
        return ("AgentGuard: I check an agent's proposed action before it runs and answer "
                "ALLOW, BLOCK or CONFIRM. Try: 'buy 20 from trusted-store', "
                "'buy 500 from trusted-store', 'send 30 to stranger-xyz', 'delete my files'. "
                "Policy: per-action limit 50, daily 200, trusted recipients: trusted-store.")
    action = parse(text)
    verdict, reason = check(action)
    return (f"{verdict.upper()} - {reason}. "
            f"(action={action['type']}, amount={action['amount']}, recipient={action['recipient'] or '-'}) "
            f"Audit entries so far: {len(audit)}.")


agent = Agent()
protocol = Protocol(spec=chat_protocol_spec)


def create_text_chat(text):
    return ChatMessage(
        timestamp=datetime.now(timezone.utc),
        msg_id=uuid4(),
        content=[TextContent(type="text", text=text), EndSessionContent(type="end-session")],
    )


@protocol.on_message(ChatMessage)
async def handle_message(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(sender, ChatAcknowledgement(
        timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id))
    text = ""
    for item in msg.content:
        if isinstance(item, TextContent):
            text += item.text
    ctx.logger.info(f"AgentGuard check: {text}")
    await ctx.send(sender, create_text_chat(reply_text(text)))


@protocol.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    ctx.logger.info(f"Ack from {sender}")


agent.include(protocol, publish_manifest=True)

if __name__ == "__main__":
    agent.run()
