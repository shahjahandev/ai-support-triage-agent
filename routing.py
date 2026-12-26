"""
Queue routing for triaged tickets.

Triage answers "what is this and how urgent is it". The next question
in a real support queue is "who owns it, and how fast do we owe the
customer a first reply". That is all this module does.

Example:
    from triage import triage
    from routing import route

    route(triage("Production API is down, all users blocked"))
    # Route(queue="oncall", sla_minutes=15, escalate=True, ...)
"""

from dataclasses import dataclass


# Which team owns each category. Small teams can collapse these queues,
# the point is that the mapping lives in one obvious place.
QUEUES = {
    "api_failure": "oncall",
    "auth": "identity",
    "billing": "billing",
    "data": "data-support",
    "how_to": "support",
    "general": "support",
}

# First response target in minutes, by urgency.
SLA_MINUTES = {
    "P1": 15,
    "P2": 120,
    "P3": 480,
}


@dataclass
class Route:
    queue: str
    sla_minutes: int
    escalate: bool
    reason: str


def route(result):
    """Pick a queue and SLA for a TriageResult from triage.py."""
    queue = QUEUES.get(result.category, "support")
    sla = SLA_MINUTES.get(result.urgency, SLA_MINUTES["P3"])

    # Low confidence plus high urgency is the risky mix: a human should
    # eyeball it before it sits in the wrong queue. P1 always escalates.
    escalate = result.urgency == "P1" or (
        result.urgency == "P2" and result.confidence < 0.5
    )

    if escalate and result.urgency == "P1":
        reason = "P1 ticket, page the owning queue"
    elif escalate:
        reason = "urgent but low confidence, needs a human check"
    else:
        reason = f"{result.category} tickets go to {queue}"

    return Route(queue=queue, sla_minutes=sla, escalate=escalate, reason=reason)


if __name__ == "__main__":
    from triage import triage

    samples = [
        "Production API returning 500 timeout errors, all users blocked, urgent!",
        "How do I configure SSO login for my team?",
        "Invoice charge looks wrong, need a refund review",
        "Something feels off with our account",
    ]
    for ticket in samples:
        result = triage(ticket)
        decision = route(result)
        print(f"{result.urgency} {result.category:12} -> {decision.queue:12} "
              f"first reply in {decision.sla_minutes} min, "
              f"escalate={decision.escalate} ({decision.reason})")
