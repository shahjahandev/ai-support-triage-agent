"""
Support ticket triage helper.

I built this after doing customer support work where the first minute
matters most: what kind of issue is this, how urgent is it, and what
should we say first? This script answers those three questions.

It's intentionally simple (keyword scoring, no APIs) so it runs anywhere.
The natural next step is swapping score_ticket() for an LLM call with
tool use for log lookups and status checks.
"""

import json
from dataclasses import dataclass, asdict


# Keywords I kept seeing in real tickets, grouped by issue type.
CATEGORIES = {
    "api_failure": ["api", "500", "timeout", "endpoint", "rate limit"],
    "auth": ["login", "password", "token", "401", "unauthorized", "sso"],
    "billing": ["invoice", "charge", "refund", "payment", "billing"],
    "data": ["missing data", "export", "report", "dashboard", "sync"],
    "how_to": ["how do i", "how to", "setup", "configure", "tutorial"],
}

# Words that usually mean "drop everything".
URGENT_WORDS = ["down", "outage", "production", "urgent", "asap",
                "all users", "blocked"]

FIRST_RESPONSES = {
    "api_failure": "Checking API logs and status; will confirm error rate and ETA.",
    "auth": "Verifying account access and token validity; will reset if needed.",
    "billing": "Pulling your invoice and payment history to review the charge.",
    "data": "Tracing the data pipeline for your account to find the gap.",
    "how_to": "Sending a step-by-step guide and offering a quick call.",
    "general": "Thanks for reaching out - investigating and will update shortly.",
}


@dataclass
class TriageResult:
    ticket: str
    category: str
    urgency: str
    confidence: float
    first_response: str


def score_ticket(text):
    """Count keyword hits per category. Crude, but surprisingly effective."""
    lowered = text.lower()
    return {name: sum(lowered.count(word) for word in words)
            for name, words in CATEGORIES.items()}


def triage(text):
    scores = score_ticket(text)
    best_category = max(scores, key=scores.get)
    best_score = scores[best_category]

    if best_score == 0:
        category, confidence = "general", 0.0
    else:
        category = best_category
        confidence = round(best_score / sum(scores.values()), 2)

    # Urgency: explicit panic words first, then category-based defaults.
    if any(word in text.lower() for word in URGENT_WORDS):
        urgency = "P1"
    elif category in ("api_failure", "auth"):
        urgency = "P2"
    else:
        urgency = "P3"

    return TriageResult(
        ticket=text,
        category=category,
        urgency=urgency,
        confidence=confidence,
        first_response=FIRST_RESPONSES[category],
    )


if __name__ == "__main__":
    sample_tickets = [
        "Production API returning 500 timeout errors, all users blocked, urgent!",
        "How do I configure SSO login for my team?",
        "Invoice charge looks wrong, need a refund review",
        "Dashboard export missing data since yesterday sync",
    ]
    for ticket in sample_tickets:
        print(json.dumps(asdict(triage(ticket)), indent=2))
