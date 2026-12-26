# Worked examples

Real output from `python3 triage.py` and `python3 routing.py`, so you
can see exactly what the tool does before running it.

## 1. Production outage

Input: `Production API returning 500 timeout errors, all users blocked, urgent!`

```json
{
  "category": "api_failure",
  "urgency": "P1",
  "confidence": 1.0,
  "first_response": "Checking API logs and status; will confirm error rate and ETA."
}
```

Routing: queue `oncall`, first reply in 15 minutes, escalate right away.
Urgent words like "production", "blocked" and "urgent" force P1 no
matter which category wins.

## 2. Login setup question

Input: `How do I configure SSO login for my team?`

```json
{
  "category": "auth",
  "urgency": "P2",
  "confidence": 0.5,
  "first_response": "Verifying account access and token validity; will reset if needed."
}
```

This one is honestly a how-to question, but "SSO" and "login" tie with
"how do i" and "configure", and auth wins the tie. Confidence 0.5 is
the tell: when confidence is low, a human should glance at the ticket
before it settles into a queue. Routing sends it to `identity` with a
120 minute first reply target, no escalation at exactly 0.5 confidence.

## 3. Billing question

Input: `Invoice charge looks wrong, need a refund review`

Category `billing`, urgency `P3`, confidence `1.0`. Routing sends it
to the `billing` queue with a 480 minute (one business day) target.
Nothing about money questions is urgent until the customer says it is.

## 4. Missing data

Input: `Dashboard export missing data since yesterday sync`

Category `data`, urgency `P3`, confidence `1.0`. Routing sends it to
`data-support`. If the same ticket said "production dashboard down",
the urgent words would bump it to P1 and page `data-support` instead.

## 5. No keywords at all

Input: `Something feels off with our account`

Category `general`, confidence `0.0`, queue `support`. The fallback is
deliberate: a ticket the classifier does not understand should land
with a human, not get forced into a category it does not fit.

## Try your own

```python
from triage import triage
from routing import route

result = triage("your ticket text here")
print(result)
print(route(result))
```
