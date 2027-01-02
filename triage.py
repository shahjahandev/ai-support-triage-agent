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
import re
from dataclasses import dataclass, asdict


# Keywords I kept seeing in real tickets, grouped by issue type.
CATEGORIES = {
    "api_failure": ["api", "500", "timeout", "endpoint", "rate limit",
                    "crash", "crashing", "blank screen", "not loading"],
    "auth": ["login", "password", "token", "401", "unauthorized", "sso",
             "locked out", "can't log in", "cannot log in",
             "two-factor", "2fa", "verification code", "authenticator"],
    "billing": ["invoice", "charge", "refund", "payment", "billing",
                "charged twice", "double charged", "double charge"],
    "data": ["missing data", "export", "report", "dashboard", "sync"],
    "how_to": ["how do i", "how to", "setup", "configure", "tutorial"],
    # Security reports should never sit in a general queue. Even a
    # false alarm needs a human to look at it the same day.
    "security": ["hacked", "compromised", "data breach", "breach",
                 "phishing", "malware", "ransomware",
                 "suspicious login", "suspicious activity",
                 "someone else logged in", "unknown device"],
}

# Words that usually mean "drop everything".
URGENT_WORDS = ["down", "outage", "production", "urgent", "asap",
                "all users", "blocked"]

# Phrases that cancel an urgent word out. "Not urgent, invoice looks
# wrong" should not page anyone just because it contains "urgent".
CALM_PHRASES = ["not urgent", "isn't urgent", "is not urgent", "no rush",
                "not a rush", "low priority", "not blocked",
                "nobody is blocked", "no one is blocked",
                "whenever you get a chance"]

FIRST_RESPONSES = {
    "api_failure": "Checking API logs and status; will confirm error rate and ETA.",
    "auth": "Verifying account access and token validity; will reset if needed.",
    "billing": "Pulling your invoice and payment history to review the charge.",
    "data": "Tracing the data pipeline for your account to find the gap.",
    "how_to": "Sending a step-by-step guide and offering a quick call.",
    "security": "Treating this as a security report: locking the account down and checking recent activity now.",
    "general": "Thanks for reaching out - investigating and will update shortly.",
}


@dataclass
class TriageResult:
    ticket: str
    category: str
    urgency: str
    confidence: float
    first_response: str
    matched_keywords: list = None


def _count_word(text, word):
    """Count whole-word hits, so "download" is not "down" and
    "capital" is not "api". A trailing s still counts, so "APIs"
    and "rate limits" match their keywords."""
    pattern = r"\b" + re.escape(word) + r"s?\b"
    return len(re.findall(pattern, text.lower()))


def score_ticket(text):
    """Count keyword hits per category. Crude, but surprisingly effective."""
    return {name: sum(_count_word(text, word) for word in words)
            for name, words in CATEGORIES.items()}


def _looks_urgent(text):
    """True if an urgent word survives after removing calm phrases.

    "Not urgent" on its own is calm, but "not urgent, production is
    down" still pages: the calm phrase is stripped, "down" remains.
    """
    lowered = text.lower()
    for phrase in CALM_PHRASES:
        lowered = lowered.replace(phrase, " ")
    return any(_count_word(lowered, word) for word in URGENT_WORDS)


def triage(text):
    text = (text or "").strip()
    if not text:
        return TriageResult(
            ticket=text, category="general", urgency="P3", confidence=0.0,
            first_response=FIRST_RESPONSES["general"], matched_keywords=[],
        )
    scores = score_ticket(text)
    best_category = max(scores, key=scores.get)
    best_score = scores[best_category]
    # Security wins ties. "Phishing email about your invoice" is a
    # security report that mentions billing, not the other way round.
    if scores["security"] and scores["security"] == best_score:
        best_category = "security"

    if best_score == 0:
        category, confidence = "general", 0.0
    else:
        category = best_category
        confidence = round(best_score / sum(scores.values()), 2)

    # Urgency: explicit panic words first, then category-based defaults.
    if _looks_urgent(text) or category == "security":
        urgency = "P1"
    elif category in ("api_failure", "auth"):
        urgency = "P2"
    else:
        urgency = "P3"

    matched = []
    if category != "general":
        matched = [word for word in CATEGORIES[category]
                   if _count_word(text, word)]

    return TriageResult(
        ticket=text,
        category=category,
        urgency=urgency,
        confidence=confidence,
        first_response=FIRST_RESPONSES[category],
        matched_keywords=matched,
    )


def summarize(results):
    """Count a batch of triaged tickets by category and urgency.

    Handy for a morning queue check: how many P1s came in overnight,
    and are most tickets billing or auth today?
    """
    by_category, by_urgency = {}, {}
    for result in results:
        by_category[result.category] = by_category.get(result.category, 0) + 1
        by_urgency[result.urgency] = by_urgency.get(result.urgency, 0) + 1
    return {"total": len(results), "by_category": by_category,
            "by_urgency": by_urgency}


if __name__ == "__main__":
    import sys

    # Pass your own ticket: python3 triage.py "API is down for all users"
    if len(sys.argv) > 1:
        print(json.dumps(asdict(triage(" ".join(sys.argv[1:]))), indent=2))
        raise SystemExit

    sample_tickets = [
        "Production API returning 500 timeout errors, all users blocked, urgent!",
        "How do I configure SSO login for my team?",
        "Invoice charge looks wrong, need a refund review",
        "Dashboard export missing data since yesterday sync",
    ]
    for ticket in sample_tickets:
        print(json.dumps(asdict(triage(ticket)), indent=2))
