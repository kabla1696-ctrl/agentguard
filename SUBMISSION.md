# AgentGuard — Merry Shipmas submission pack

Deadline: **20 Dec 2026, 13:59 Dhaka** (19 Dec 23:59 PT). Target: submit
19 Dec evening, ~18h buffer. Challenge: Fetch.ai agent challenge
(1st $1,000 / 2nd $500, People's Choice $500).

## One-liner
Guardrails for AI agents, from day one: AgentGuard sits between an agent
and its tools and answers allow / block / confirm before anything runs.

## Description (paste-ready)
Agents are getting real power — spending money, sending messages,
deleting things. AgentGuard is the checkpoint they pass first. Every
proposed action is checked against an owner policy: per-action and daily
spend limits, a recipient allowlist, a rate limit, and an
irreversible-action gate. Within policy, the action runs. Over a limit,
it is blocked with the reason. An unknown recipient or an irreversible
action pauses for owner approval — and no approval means deny, never
"probably fine". Every decision lands in an exportable JSON audit log,
so the owner can always answer "what did my agent try to do, and why
was it allowed?"

It ships two ways: a dependency-free Python policy engine
(`agentguard.py`, pure stdlib, no paid APIs) and a Fetch.ai uAgent
(`fetch_agent.py`) so any other agent can ask AgentGuard for a verdict
before acting. Four tests cover the allow, block, confirm-default-deny
and daily-limit/audit paths.

## Demo video script (≤90 seconds, screen only)
1. (0:00) Title card / terminal: "My agent can spend money. Watch what
   stops it." Run `python3 agentguard.py demo`.
2. (0:15) Normal $20 buy at a trusted store → **ALLOW, ran=True**.
   "Within policy, it just works."
3. (0:35) $500 buy → **BLOCK**, "over per-action limit 50".
   "A runaway or manipulated agent hits the cap, not my wallet."
4. (0:55) Send $30 to an unknown recipient → **CONFIRM**, ran=False.
   "Unknown recipient pauses for my approval. No approval, no action."
5. (1:15) Scroll the audit log JSON. "Every decision, logged with its
   reason. That's AgentGuard: ship agents with guardrails from day one."

Record with any screen recorder; no face needed. Upload unlisted/public
per the submission form's requirement.

## Checklist before submit
- [ ] Public GitHub repo pushed (agentguard.py, fetch_agent.py,
      test_agentguard.py, README.md, this file)
- [x] Demo video recorded 18 Dec (agentguard-demo.mp4, 60s, allow/block/confirm)
- [ ] Demo uploaded, link works logged-out
- [ ] app.merryshipmas.com: Fetch.ai challenge picked, form filled with
      the description above + repo + video links
- [ ] Submit, then screenshot/verify the "received" state — never
      assume a click landed
- [ ] Free only throughout: no paid API, no wallet connect

## Honest status (18 Dec)
Core engine + tests done 16 Dec (4/4 pass, re-verified 18 Dec).
Fetch.ai uAgent wrapper added 18 Dec; handler demo verified without
uagents installed (allow/block/confirm all correct). Remaining is only
repo push, demo recording and the submit itself.

## Judge-facing pitch (added 19 Dec ultra-deep check)

Short (form one-liner / People's Choice):
"My agent can spend money. AgentGuard is what stops it: allow / block /
confirm against owner policy, every decision audit-logged — a Fetch.ai
uAgent other agents ask before they act."

Why it fits Fetch.ai specifically: the sponsor line is "build AI agents
and put them in front of users with ASI:One". As agents discover and call
each other, the missing layer is owner policy enforced outside the model.
AgentGuard is that layer as a uAgent: any agent sends a proposed action,
gets a verdict + reason back, and a confirm means the owner approves
out-of-band — no approval, no action.

Honest limits (say them before a judge finds them): policy is rule-based,
not learned; approval is a callback, not yet a chat/web UI; the uAgent is
not registered on Agentverse/ASI:One yet. The core is deliberately tiny
and dependency-free so it can sit in front of any agent today.
