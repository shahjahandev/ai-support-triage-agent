"""Tests for triage.py.

Run with: python3 -m pytest test_triage.py -v
"""

from triage import score_ticket, summarize, triage


def test_production_outage_is_p1_api_failure():
    result = triage("Production API returning 500 timeout errors, all users blocked")
    assert result.category == "api_failure"
    assert result.urgency == "P1"
    assert result.confidence > 0.5


def test_billing_ticket_is_not_urgent_by_default():
    result = triage("Invoice charge looks wrong, can I get a refund review?")
    assert result.category == "billing"
    assert result.urgency == "P3"


def test_auth_problems_get_p2():
    result = triage("SSO login fails with 401 unauthorized for new users")
    assert result.category == "auth"
    assert result.urgency == "P2"


def test_how_to_question():
    result = triage("How do I configure the dashboard export?")
    # Both how_to and data keywords show up here. I only care that it
    # lands in one of those two and stays in the normal queue.
    assert result.category in ("how_to", "data")
    assert result.urgency == "P3"


def test_unknown_ticket_falls_back_to_general():
    result = triage("Hello, just checking in about our account")
    assert result.category == "general"
    assert result.confidence == 0.0
    assert result.first_response


def test_urgent_words_beat_category_default():
    result = triage("Billing page is down and the team is blocked")
    assert result.urgency == "P1"


def test_scores_count_repeated_keywords():
    scores = score_ticket("api api api timeout")
    assert scores["api_failure"] == 4
    assert scores["billing"] == 0


def test_summarize_counts_batch():
    results = [
        triage("Production API down, all users blocked"),
        triage("Invoice charge looks wrong, refund please"),
        triage("Another billing invoice question"),
    ]
    summary = summarize(results)
    assert summary["total"] == 3
    assert summary["by_urgency"]["P1"] == 1
    assert summary["by_category"]["billing"] == 2


def test_summarize_empty_batch():
    assert summarize([]) == {"total": 0, "by_category": {}, "by_urgency": {}}


def test_matched_keywords_explain_the_category():
    result = triage("Production API returning 500 timeout errors")
    assert "api" in result.matched_keywords
    assert "timeout" in result.matched_keywords


def test_empty_ticket_is_general_not_a_crash():
    result = triage("   ")
    assert result.category == "general"
    assert result.matched_keywords == []


def test_not_urgent_does_not_page_anyone():
    result = triage("Not urgent, but my invoice charge looks wrong")
    assert result.category == "billing"
    assert result.urgency == "P3"


def test_calm_words_do_not_hide_a_real_outage():
    result = triage("Not urgent for me, but production is down for all users")
    assert result.urgency == "P1"


def test_no_rush_login_question_stays_p2():
    result = triage("No rush, how do I reset my login password?")
    assert result.urgency == "P2"


def test_download_does_not_count_as_down():
    # "down" inside "download" used to page the oncall queue.
    result = triage("How do I download my invoice?")
    assert result.urgency == "P3"


def test_capital_does_not_count_as_api():
    result = triage("Question about capital expenses on our account")
    assert result.category == "general"


def test_plural_keywords_still_match():
    result = triage("APIs keep hitting rate limits")
    assert result.category == "api_failure"
    assert "api" in result.matched_keywords


def test_locked_out_counts_as_auth():
    result = triage("I am locked out and can't log in since this morning")
    assert result.category == "auth"
    assert result.urgency == "P2"


def test_charged_twice_counts_as_billing():
    result = triage("Looks like we were charged twice for the same plan")
    assert result.category == "billing"
    assert "charged twice" in result.matched_keywords


def test_two_factor_trouble_counts_as_auth():
    result = triage("My two-factor verification code never arrives")
    assert result.category == "auth"
    assert "verification code" in result.matched_keywords


def test_authenticator_app_counts_as_auth():
    result = triage("New phone, authenticator app is not set up yet")
    assert result.category == "auth"


def test_crashing_app_counts_as_api_failure():
    result = triage("The app keeps crashing since the update")
    assert result.category == "api_failure"
    assert "crashing" in result.matched_keywords


def test_blank_screen_counts_as_api_failure():
    result = triage("Blank screen after signing in, page is not loading")
    assert result.category == "api_failure"
    assert result.urgency == "P2"


def test_hacked_account_counts_as_security():
    result = triage("I think my account was hacked, someone else logged in")
    assert result.category == "security"
    assert result.urgency == "P1"


def test_suspicious_login_counts_as_security():
    result = triage("Got a suspicious login alert from an unknown device")
    assert result.category == "security"
    assert "suspicious login" in result.matched_keywords


def test_phishing_report_counts_as_security():
    result = triage("A phishing email is pretending to be your billing team")
    assert result.category == "security"
    assert result.urgency == "P1"
