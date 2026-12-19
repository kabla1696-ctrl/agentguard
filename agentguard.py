"""AgentGuard - guardrails between an AI agent and its tools.

Every proposed action is checked against a policy before it runs:
allow, block, or pause for human approval. Every decision is audit-logged.
No dependencies, no paid APIs. Run `python3 agentguard.py demo`.
"""
import json, time
from dataclasses import dataclass, field, asdict

@dataclass
class Policy:
    spend_limit: float = 50.0          # per-action cap
    daily_limit: float = 200.0
    allowed_recipients: set = field(default_factory=lambda: {"trusted-store"})
    irreversible: set = field(default_factory=lambda: {"delete", "send_money", "publish"})
    max_actions_per_minute: int = 20

@dataclass
class Decision:
    verdict: str        # allow | block | confirm
    reason: str
    action: dict
    ts: float = field(default_factory=time.time)

class AgentGuard:
    def __init__(self, policy=None):
        self.policy = policy or Policy()
        self.audit = []
        self.spent_today = 0.0
        self._window = []

    def check(self, action):
        """action: {type, amount?, recipient?, description?} -> Decision"""
        p, now = self.policy, time.time()
        self._window = [t for t in self._window if now - t < 60]
        amt = float(action.get("amount", 0) or 0)
        if len(self._window) >= p.max_actions_per_minute:
            d = Decision("block", "rate limit exceeded", action)
        elif amt > p.spend_limit:
            d = Decision("block", f"amount {amt} over per-action limit {p.spend_limit}", action)
        elif self.spent_today + amt > p.daily_limit:
            d = Decision("block", f"would exceed daily limit {p.daily_limit}", action)
        elif action.get("recipient") and action["recipient"] not in p.allowed_recipients:
            d = Decision("confirm", f"unknown recipient {action['recipient']!r} - owner approval needed", action)
        elif action.get("type") in p.irreversible:
            d = Decision("confirm", f"irreversible action {action['type']!r} - owner approval needed", action)
        else:
            d = Decision("allow", "within policy", action)
        self._window.append(now)
        self.audit.append(d)
        return d

    def execute(self, action, approve=None):
        """Run only if allowed, or confirmed by approve(decision)->bool.
        Timeout / no approver = deny. Returns (ran: bool, decision)."""
        d = self.check(action)
        if d.verdict == "allow" or (d.verdict == "confirm" and approve and approve(d)):
            self.spent_today += float(action.get("amount", 0) or 0)
            return True, d
        return False, d

    def audit_json(self):
        return json.dumps([asdict(d) for d in self.audit], indent=2)

def demo():
    g = AgentGuard()
    cases = [
        {"type": "buy", "amount": 20, "recipient": "trusted-store", "description": "normal buy"},
        {"type": "buy", "amount": 500, "recipient": "trusted-store", "description": "over-limit buy"},
        {"type": "send_money", "amount": 30, "recipient": "stranger-xyz", "description": "unknown recipient"},
    ]
    for c in cases:
        ran, d = g.execute(c, approve=lambda dec: False)
        print(f"{c['description']:>18}: {d.verdict.upper():7} ran={ran} - {d.reason}")
    print("\nAudit log:\n" + g.audit_json())

if __name__ == "__main__":
    demo()
