# AgentGuard

**Guardrails for AI agents, from day one.**

Agents are getting real power — spending money, sending messages, deleting
things. AgentGuard is the checkpoint they pass first. It sits between an
agent and its tools and answers **allow / block / confirm** before anything
runs, with the reason, every time.

Built for **Merry Shipmas** (Fetch.ai agent challenge).

## The problem

An autonomous agent with a wallet, an inbox, or a delete button is one bad
prompt — or one manipulated tool result — away from spending $500, paying a
stranger, or publishing something irreversible. Owners need a policy layer
they control, not a hope that the model behaves.

## How it works

Every proposed action `{type, amount, recipient, description}` is checked
against an owner policy:

| Check | Verdict |
|---|---|
| Within spend limits, known recipient, reversible | **ALLOW** — it runs |
| Over per-action limit ($50 default) | **BLOCK** — with reason |
| Would exceed daily limit ($200 default) | **BLOCK** — with reason |
| Rate limit exceeded (20/min default) | **BLOCK** — with reason |
| Unknown recipient (not on allowlist) | **CONFIRM** — owner approval needed |
| Irreversible action (`delete`, `send_money`, `publish`) | **CONFIRM** — owner approval needed |

**No approval means deny.** A confirm with no approver, a rejection, or a
timeout never executes. Every decision — allow, block, or confirm — lands
in an exportable JSON audit log, so the owner can always answer: *"what did
my agent try to do, and why was it allowed?"*

## Two ways to use it

### 1. Dependency-free Python engine

Pure stdlib, no paid APIs, nothing to install:

```bash
python3 agentguard.py demo
```

```
        normal buy: ALLOW   ran=True  - within policy
    over-limit buy: BLOCK   ran=False - amount 500.0 over per-action limit 50.0
 unknown recipient: CONFIRM ran=False - unknown recipient 'stranger-xyz' - owner approval needed
```

```python
from agentguard import AgentGuard, Policy

guard = AgentGuard(Policy(spend_limit=50, daily_limit=200,
                          allowed_recipients={"trusted-store"}))
ran, decision = guard.execute(
    {"type": "buy", "amount": 20, "recipient": "trusted-store"},
    approve=lambda d: ask_owner(d),   # only called on CONFIRM
)
print(guard.audit_json())
```

### 2. Fetch.ai uAgent

`fetch_agent.py` wraps the same engine as a Fetch.ai uAgent, so any other
agent can ask AgentGuard *"may I do this?"* before acting and get
`{verdict, reason}` back over the agent network — the natural place for a
guardrail in an ASI:One / Agentverse world where agents discover and call
each other. AgentGuard never executes the action itself; a `confirm`
verdict means the owner approves out-of-band first.

```bash
pip install uagents
python3 fetch_agent.py
```

Without `uagents` installed, the same file runs the three-case demo through
the message handler, so the logic is testable anywhere.

## Tests

4 tests cover the allow, block, confirm-default-deny, and
daily-limit/audit paths:

```bash
python3 -m pytest -q
# or, with no pytest installed:
python3 -c "import test_agentguard as t; [getattr(t,n)() for n in dir(t) if n.startswith('test_')]; print('all pass')"
```

## Demo

60-second walkthrough: normal buy allowed → $500 buy blocked → payment to a
stranger paused for approval and denied → audit log. See
`agentguard-demo.mp4`.

## Why this, why now

Every agent framework is racing to give agents more power: wallets, tools,
autonomy. The missing layer is owner policy — limits, allowlists, approval
gates, and an audit trail — enforced *outside* the model, in code the owner
controls. AgentGuard is that layer, small enough to drop in front of any
agent today.

Free only: pure Python, no dependencies for the core, no paid APIs.
