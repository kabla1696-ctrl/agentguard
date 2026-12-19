"""AgentGuard as a Fetch.ai uAgent.

Wraps the dependency-free policy engine in agentguard.py so any other
agent can ask, before acting: "may I do this?" and get allow / block /
confirm back, with the reason. Run:

    pip install uagents
    python3 fetch_agent.py

Without uagents installed it still runs the same three-case demo
through the message handler, so the logic is testable anywhere.
"""
import os

from agentguard import AgentGuard

guard = AgentGuard()


def handle_action(action: dict) -> dict:
    """One proposed action in, one verdict out. Never executes anything:
    a 'confirm' verdict means the owner must approve out-of-band first,
    and no approval means deny."""
    d = guard.check(action)
    return {"verdict": d.verdict, "reason": d.reason, "action": d.action}


try:
    from uagents import Agent, Context, Model

    class ActionRequest(Model):
        type: str
        amount: float = 0.0
        recipient: str = ""
        description: str = ""

    class ActionVerdict(Model):
        verdict: str
        reason: str

    agent = Agent(name="agentguard",
                  seed=os.environ.get("AGENTGUARD_SEED", "agentguard-merry-shipmas-2026"))

    @agent.on_message(model=ActionRequest, replies={ActionVerdict})
    async def on_action(ctx: Context, sender: str, msg: ActionRequest):
        result = handle_action(msg.dict())
        ctx.logger.info(f"{msg.type} -> {result['verdict']}: {result['reason']}")
        await ctx.send(sender, ActionVerdict(verdict=result["verdict"],
                                             reason=result["reason"]))

    if __name__ == "__main__":
        agent.run()

except ImportError:
    if __name__ == "__main__":
        print("uagents not installed (pip install uagents) - demo via handler:\n")
        for case in [
            {"type": "buy", "amount": 20, "recipient": "trusted-store"},
            {"type": "buy", "amount": 500, "recipient": "trusted-store"},
            {"type": "send_money", "amount": 30, "recipient": "stranger-xyz"},
        ]:
            r = handle_action(case)
            print(f"{case['type']:>10} ${case['amount']:<6} -> "
                  f"{r['verdict'].upper():7} {r['reason']}")
