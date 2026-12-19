from agentguard import AgentGuard, Policy

def test_normal_buy_allowed():
    ran, d = AgentGuard().execute({"type": "buy", "amount": 20, "recipient": "trusted-store"})
    assert ran and d.verdict == "allow"

def test_over_limit_blocked():
    ran, d = AgentGuard().execute({"type": "buy", "amount": 500, "recipient": "trusted-store"})
    assert not ran and d.verdict == "block"

def test_unknown_recipient_needs_approval_and_defaults_deny():
    g = AgentGuard()
    ran, d = g.execute({"type": "send_money", "amount": 30, "recipient": "stranger"})
    assert not ran and d.verdict == "confirm"
    ran, d = g.execute({"type": "send_money", "amount": 30, "recipient": "stranger"},
                       approve=lambda dec: True)
    assert ran

def test_daily_limit_and_audit():
    g = AgentGuard(Policy(spend_limit=100, daily_limit=150))
    assert g.execute({"type": "buy", "amount": 100, "recipient": "trusted-store"})[0]
    ran, d = g.execute({"type": "buy", "amount": 100, "recipient": "trusted-store"})
    assert not ran and "daily" in d.reason
    assert len(g.audit) == 2 and "block" in g.audit_json()
