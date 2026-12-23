# AI Support Triage Agent 🤖

**Day 1 of my daily build series** — small, fun, useful projects in Python, SQL, APIs and LLM agents.

Classifies customer support tickets by **category**, **urgency (P1–P3)**, **confidence**, and drafts a **suggested first response** — the first 60 seconds of great AI support, automated.

## Run it
```bash
python3 triage.py
```

## Example
Input: `"Production API returning 500 timeout errors, all users blocked, urgent!"`
Output: category `api_failure`, urgency `P1`, first response drafted automatically.

## Next steps
- Swap the rules engine for an LLM call with tool/function calling
- Add log lookup + status-page check tools
- Human-in-the-loop approval before sending

Built by Shah Jahan — Data Analyst @ Motive (San Francisco, California) | AI Support & Production Reliability
