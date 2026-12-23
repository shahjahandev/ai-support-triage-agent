# AI Support Triage Agent

A small Python tool that triages customer support tickets the way a good
support engineer does in the first minute: **what kind of issue is this,
how urgent is it, and what should we say first?**

For each ticket it returns:
- **Category** — api_failure, auth, billing, data, how_to, or general
- **Urgency** — P1 (drop everything) to P3 (normal queue)
- **Confidence** — how sure the classifier is
- **First response** — a sensible opening reply for that category

## Why I built it
In customer support work at Motive, I coordinated directly with fleet
customers on detection-event requests and investigated issues end to end.
The pattern was always the same: fast, correct triage = fast resolution.
This automates that first step.

## Run it
```bash
python3 triage.py
```

## Example
Input: `"Production API returning 500 timeout errors, all users blocked, urgent!"`

Output: category `api_failure`, urgency `P1`, confidence `1.0`, with a
first response drafted automatically.

## Where this goes next
- Replace keyword scoring with an LLM call + tool/function calling
- Add log lookup and status-page checks as tools
- Human approval before any reply is sent

---
Shah Jahan — Data Analyst | AI Support & Production Reliability | Python, SQL, LLM Agents
