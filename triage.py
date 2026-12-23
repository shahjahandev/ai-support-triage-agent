"""AI Support Triage Agent — Day 1
Classifies customer support tickets by category, urgency and suggested
first response, using keyword scoring + a small rules engine.
No external APIs needed; swap score_ticket() for an LLM call later.
"""
import json, re
from dataclasses import dataclass, asdict

CATEGORIES = {
    "api_failure": ["api", "500", "timeout", "endpoint", "rate limit"],
    "auth": ["login", "password", "token", "401", "unauthorized", "sso"],
    "billing": ["invoice", "charge", "refund", "payment", "billing"],
    "data": ["missing data", "export", "report", "dashboard", "sync"],
    "how_to": ["how do i", "how to", "setup", "configure", "tutorial"],
}
URGENT = ["down", "outage", "production", "urgent", "asap", "all users", "blocked"]
RESPONSES = {
    "api_failure": "Checking API logs and status; will confirm error rate and ETA.",
    "auth": "Verifying account access and token validity; will reset if needed.",
    "billing": "Pulling your invoice and payment history to review the charge.",
    "data": "Tracing the data pipeline for your account to find the gap.",
    "how_to": "Sending a step-by-step guide and offering a quick call.",
    "general": "Thanks for reaching out — investigating and will update shortly.",
}

@dataclass
class Triage:
    ticket: str; category: str; urgency: str; confidence: float; first_response: str

def triage(text: str) -> Triage:
    t = text.lower()
    scores = {c: sum(t.count(k) for k in ks) for c, ks in CATEGORIES.items()}
    best = max(scores, key=scores.get)
    total = sum(scores.values()) or 1
    category = best if scores[best] else "general"
    urgency = "P1" if any(u in t for u in URGENT) else ("P2" if category in ("api_failure","auth") else "P3")
    return Triage(text, category, urgency, round(scores[best]/total, 2) if scores[best] else 0.0, RESPONSES[category])

if __name__ == "__main__":
    demo = [
        "Production API returning 500 timeout errors, all users blocked, urgent!",
        "How do I configure SSO login for my team?",
        "Invoice charge looks wrong, need a refund review",
        "Dashboard export missing data since yesterday sync",
    ]
    for d in demo:
        print(json.dumps(asdict(triage(d)), indent=2))
