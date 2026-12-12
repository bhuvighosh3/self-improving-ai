"""Seed new clients and emails into Firestore for a richer demo dataset."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from self_improving_ai.client_store import ClientStore
from self_improving_ai.email_store import EmailStore

NEW_CLIENTS = [
    {
        "client_id": "CLI-006",
        "profile": {
            "name": "Chen Family Trust",
            "primary_contact": "Jian Chen",
            "aliases": ["Jian Chen", "the Jian Chen trust"],
            "age": 68,
            "annual_income": 420000,
            "goals": ["estate_planning", "income_generation"],
            "risk_tolerance": "conservative",
            "investment_horizon": "10 years",
            "tax_bracket": "35%",
            "state": "NY",
        },
        "crm_notes": [
            {"text": "Jian wants to review trust distribution schedule for 2027.", "date": "2026-10-28", "author": "J. Smith"},
            {"text": "Discussed shifting from growth to income-generating assets.", "date": "2026-09-15", "author": "J. Smith"},
        ],
    },
    {
        "client_id": "CLI-007",
        "profile": {
            "name": "Smith Family",
            "primary_contact": "Dan Smith",
            "aliases": ["the Smiths", "Dan Smith", "Smith family"],
            "age": 45,
            "annual_income": 195000,
            "goals": ["retirement", "home_purchase"],
            "risk_tolerance": "moderate",
            "investment_horizon": "20 years",
            "tax_bracket": "24%",
            "state": "TX",
        },
        "crm_notes": [
            {"text": "Dan asked about dollar-cost averaging into international equities.", "date": "2026-11-01", "author": "J. Smith"},
            {"text": "Annual review — on track for retirement at 65. Home purchase in 3 years.", "date": "2026-09-10", "author": "J. Smith"},
        ],
    },
    {
        "client_id": "CLI-008",
        "profile": {
            "name": "Nguyen Household",
            "primary_contact": "Linh Nguyen",
            "aliases": ["Linh Nguyen", "the Nguyens"],
            "age": 38,
            "annual_income": 310000,
            "goals": ["college_funding", "wealth_accumulation"],
            "risk_tolerance": "aggressive",
            "investment_horizon": "25 years",
            "tax_bracket": "32%",
            "state": "WA",
        },
        "crm_notes": [
            {"text": "Linh interested in adding tech sector ETFs. Comfortable with higher volatility.", "date": "2026-10-20", "author": "J. Smith"},
            {"text": "Opened 529 plan for twins, age 3. Maxing annual contributions.", "date": "2026-08-12", "author": "J. Smith"},
        ],
    },
    {
        "client_id": "CLI-009",
        "profile": {
            "name": "Rossi Family",
            "primary_contact": "Marco Rossi",
            "aliases": ["Marco Rossi", "the Rossis"],
            "age": 55,
            "annual_income": 175000,
            "goals": ["retirement", "charitable_giving"],
            "risk_tolerance": "moderate",
            "investment_horizon": "12 years",
            "tax_bracket": "24%",
            "state": "IL",
        },
        "crm_notes": [
            {"text": "Marco exploring donor-advised fund for year-end charitable giving.", "date": "2026-10-30", "author": "J. Smith"},
            {"text": "Rebalanced to reduce single-stock concentration in MSFT.", "date": "2026-09-05", "author": "J. Smith"},
        ],
    },
    {
        "client_id": "CLI-010",
        "profile": {
            "name": "Johnson Family",
            "primary_contact": "Karen Johnson",
            "aliases": ["Karen Johnson", "the Johnsons"],
            "age": 62,
            "annual_income": 230000,
            "goals": ["retirement", "income_generation"],
            "risk_tolerance": "conservative",
            "investment_horizon": "8 years",
            "tax_bracket": "32%",
            "state": "FL",
        },
        "crm_notes": [
            {"text": "Karen retiring end of 2027. Need to model Social Security timing strategies.", "date": "2026-11-05", "author": "J. Smith"},
            {"text": "Reviewed Medicare supplement options. Referred to insurance partner.", "date": "2026-09-22", "author": "J. Smith"},
        ],
    },
    {
        "client_id": "CLI-011",
        "profile": {
            "name": "Haddad Household",
            "primary_contact": "Omar Haddad",
            "aliases": ["Omar Haddad", "the Haddads"],
            "age": 41,
            "annual_income": 350000,
            "goals": ["wealth_accumulation", "estate_planning"],
            "risk_tolerance": "aggressive",
            "investment_horizon": "22 years",
            "tax_bracket": "35%",
            "state": "MA",
        },
        "crm_notes": [
            {"text": "Omar looking into real estate investment trusts for diversification.", "date": "2026-10-25", "author": "J. Smith"},
            {"text": "Set up irrevocable life insurance trust. Estate plan review complete.", "date": "2026-08-20", "author": "J. Smith"},
        ],
    },
    {
        "client_id": "CLI-012",
        "profile": {
            "name": "Kowalski Family",
            "primary_contact": "Ewa Kowalski",
            "aliases": ["Ewa Kowalski", "the Kowalskis"],
            "age": 50,
            "annual_income": 160000,
            "goals": ["retirement", "college_funding"],
            "risk_tolerance": "moderate",
            "investment_horizon": "15 years",
            "tax_bracket": "24%",
            "state": "PA",
        },
        "crm_notes": [
            {"text": "Ewa's son starting college 2028. Need to plan 529 withdrawals.", "date": "2026-11-02", "author": "J. Smith"},
            {"text": "Discussed catch-up contributions to 401(k) now that Ewa is 50.", "date": "2026-09-18", "author": "J. Smith"},
        ],
    },
    {
        "client_id": "CLI-013",
        "profile": {
            "name": "Martinez Family",
            "primary_contact": "Sofia Martinez",
            "aliases": ["Sofia Martinez", "the Martinezes", "Martinez family"],
            "age": 34,
            "annual_income": 275000,
            "goals": ["home_purchase", "wealth_accumulation"],
            "risk_tolerance": "aggressive",
            "investment_horizon": "30 years",
            "tax_bracket": "32%",
            "state": "CO",
        },
        "crm_notes": [
            {"text": "Sofia and partner saving for first home. Target: $150K down payment by mid-2027.", "date": "2026-11-01", "author": "J. Smith"},
            {"text": "Maxing out Roth IRA and backdoor Roth. Interested in tax-efficient growth strategies.", "date": "2026-09-25", "author": "J. Smith"},
        ],
    },
]

NEW_EMAILS = [
    # CLI-006 — Chen Family Trust
    {"id": "EML-f1a2b3c4", "subject": "Trust Distribution Schedule — Q1 2027",
     "from_name": "Legal Department", "from_addr": "legal@wealthadvisors.com",
     "to_name": "You", "to_addr": "advisor@wealthadvisors.com",
     "client_id": "CLI-006", "category": "compliance",
     "date": "2026-11-04", "time": "10:30",
     "body": "The Chen Family Trust distribution schedule for Q1 2027 is due for review by December 15. Current beneficiary elections remain unchanged. Please confirm with Jian Chen that the quarterly income distribution of $18,500 should continue at the current level.\n\nAttached: Trust_Distribution_Q1_2027_draft.pdf",
     "read": False, "starred": True, "folder": "inbox"},

    {"id": "EML-f2b3c4d5", "subject": "RE: Municipal Bond Ladder — Chen Trust",
     "from_name": "Jian Chen", "from_addr": "jian.chen@email.com",
     "to_name": "You", "to_addr": "advisor@wealthadvisors.com",
     "client_id": "CLI-006", "category": "client",
     "date": "2026-11-02", "time": "14:15",
     "body": "Thank you for the municipal bond ladder proposal. The 5-7 year duration looks appropriate for our income needs. Let's discuss the specific issuers at our December meeting.\n\nOne question: would adding Treasury TIPS help hedge against inflation for the trust?\n\nBest,\nJian",
     "read": True, "starred": False, "folder": "inbox"},

    # CLI-007 — Smith Family
    {"id": "EML-f3c4d5e6", "subject": "Smith Family — Annual Review Follow-Up",
     "from_name": "You", "from_addr": "advisor@wealthadvisors.com",
     "to_name": "Dan Smith", "to_addr": "dan.smith@email.com",
     "client_id": "CLI-007", "category": "client",
     "date": "2026-11-03", "time": "11:00",
     "body": "Hi Dan,\n\nFollowing up on our annual review. Here's a summary of action items:\n\n1. Increase international equity allocation from 15% to 20% via DCA over 6 months\n2. Review home purchase timeline in Q1 2027\n3. Increase emergency fund to 6 months of expenses\n\nI'll send the updated investment policy statement by next week.\n\nBest regards",
     "read": True, "starred": False, "folder": "sent"},

    {"id": "EML-f4d5e6f7", "subject": "Market Alert: International Equity Opportunity",
     "from_name": "Portfolio Analytics", "from_addr": "analytics@wealthadvisors.com",
     "to_name": "You", "to_addr": "advisor@wealthadvisors.com",
     "client_id": "CLI-007", "category": "market_update",
     "date": "2026-11-05", "time": "08:15",
     "body": "Alert for Smith Family (CLI-007): VXUS (Vanguard Total International Stock ETF) has pulled back 4.2% this month. Given the planned DCA into international equities, this may present an opportune entry point.\n\nCurrent allocation: 15% international (target: 20%)\nSuggested action: Consider accelerating the first DCA tranche.",
     "read": False, "starred": False, "folder": "inbox"},

    # CLI-008 — Nguyen Household
    {"id": "EML-f5e6f7a8", "subject": "529 Plan Contribution Confirmation — Nguyen Twins",
     "from_name": "Custodian Services", "from_addr": "notifications@custodian.com",
     "to_name": "You", "to_addr": "advisor@wealthadvisors.com",
     "client_id": "CLI-008", "category": "compliance",
     "date": "2026-11-01", "time": "09:00",
     "body": "Confirmation: Two 529 plan contributions of $8,000 each have been processed for the Nguyen household.\n\nAccount 1 (Nguyen Twin A): $8,000 deposited\nAccount 2 (Nguyen Twin B): $8,000 deposited\n\nYear-to-date contributions: $48,000 (of $80,000 annual gift tax exclusion for superfunding).",
     "read": True, "starred": False, "folder": "inbox"},

    {"id": "EML-f6f7a8b9", "subject": "Tech Sector ETF Analysis for Nguyen Portfolio",
     "from_name": "Research Desk", "from_addr": "research@wealthadvisors.com",
     "to_name": "You", "to_addr": "advisor@wealthadvisors.com",
     "client_id": "CLI-008", "category": "market_update",
     "date": "2026-11-04", "time": "13:45",
     "body": "Per your request for the Nguyen household:\n\nTop tech sector ETF candidates:\n- QQQ: Nasdaq-100, ER 0.20%, YTD +18.3%\n- VGT: Vanguard IT, ER 0.10%, YTD +16.7%\n- XLK: SPDR Tech Select, ER 0.09%, YTD +15.9%\n\nGiven Linh's aggressive risk profile and long horizon, QQQ provides the broadest tech exposure. VGT offers better cost efficiency.",
     "read": False, "starred": True, "folder": "inbox"},

    # CLI-009 — Rossi Family
    {"id": "EML-f7a8b9c0", "subject": "Donor-Advised Fund Setup — Rossi",
     "from_name": "Charitable Giving Desk", "from_addr": "giving@wealthadvisors.com",
     "to_name": "You", "to_addr": "advisor@wealthadvisors.com",
     "client_id": "CLI-009", "category": "compliance",
     "date": "2026-11-03", "time": "15:30",
     "body": "The donor-advised fund application for Marco Rossi has been submitted. Expected approval: 5-7 business days.\n\nProposed initial contribution: $25,000 (appreciated MSFT shares)\nEstimated tax benefit: ~$8,750 (35% bracket)\nCapital gains avoided: ~$4,200\n\nPlease confirm Marco's grant recommendations once the fund is established.",
     "read": True, "starred": True, "folder": "inbox"},

    # CLI-010 — Johnson Family
    {"id": "EML-f8b9c0d1", "subject": "Social Security Timing Analysis — Johnson",
     "from_name": "You", "from_addr": "advisor@wealthadvisors.com",
     "to_name": "Karen Johnson", "to_addr": "k.johnson@email.com",
     "client_id": "CLI-010", "category": "client",
     "date": "2026-11-04", "time": "16:00",
     "body": "Hi Karen,\n\nI've run the Social Security timing scenarios we discussed:\n\n- Claim at 62: $2,100/month ($25,200/year)\n- Claim at 67 (FRA): $3,000/month ($36,000/year)\n- Delay to 70: $3,720/month ($44,640/year)\n\nBreak-even age for delaying to 70 vs claiming at 67 is approximately 82. Given your family health history and other income sources, delaying looks favorable.\n\nLet's discuss at our December meeting.\n\nBest regards",
     "read": True, "starred": False, "folder": "sent"},

    {"id": "EML-f9c0d1e2", "subject": "RE: Retirement Income Plan",
     "from_name": "Karen Johnson", "from_addr": "k.johnson@email.com",
     "to_name": "You", "to_addr": "advisor@wealthadvisors.com",
     "client_id": "CLI-010", "category": "client",
     "date": "2026-11-05", "time": "10:20",
     "body": "Thanks for running those numbers. Delaying to 70 makes sense given my mother lived to 94.\n\nOne concern: will we have enough from the portfolio to bridge the gap between retirement (end of 2027) and Social Security at 70? That's about 5 years of withdrawals.\n\nAlso, should we convert some traditional IRA to Roth while I'm in a lower bracket during those bridge years?\n\nKaren",
     "read": False, "starred": True, "folder": "inbox"},

    # CLI-011 — Haddad Household
    {"id": "EML-g1d2e3f4", "subject": "REIT Analysis — Haddad Portfolio Diversification",
     "from_name": "Research Desk", "from_addr": "research@wealthadvisors.com",
     "to_name": "You", "to_addr": "advisor@wealthadvisors.com",
     "client_id": "CLI-011", "category": "market_update",
     "date": "2026-11-02", "time": "11:00",
     "body": "Per your request for Omar Haddad's portfolio diversification:\n\nREIT options analyzed:\n- VNQ: Vanguard Real Estate ETF, yield 3.8%, ER 0.12%\n- SCHH: Schwab US REIT, yield 3.5%, ER 0.07%\n- O: Realty Income Corp, yield 5.1%, monthly dividends\n\nRecommendation: 5-8% allocation to REITs via VNQ for broad exposure. Given Omar's aggressive profile and long horizon, the equity-like characteristics of REITs complement his growth strategy.",
     "read": True, "starred": False, "folder": "inbox"},

    # CLI-012 — Kowalski Family
    {"id": "EML-g2e3f4a5", "subject": "529 Withdrawal Planning — Kowalski",
     "from_name": "You", "from_addr": "advisor@wealthadvisors.com",
     "to_name": "Ewa Kowalski", "to_addr": "e.kowalski@email.com",
     "client_id": "CLI-012", "category": "client",
     "date": "2026-11-01", "time": "14:00",
     "body": "Hi Ewa,\n\nWith your son starting college in fall 2028, here's the withdrawal strategy I recommend:\n\n- Current 529 balance: $95,000\n- Estimated 4-year cost: $120,000 (state university)\n- Shortfall: ~$25,000 (can be funded from taxable account)\n\nI suggest shifting the 529 to a more conservative allocation now — move from the aggressive growth fund to a balanced fund to protect against a market downturn before withdrawal begins.\n\nLet's finalize this at our next meeting.\n\nBest regards",
     "read": True, "starred": False, "folder": "sent"},

    # CLI-013 — Martinez Family
    {"id": "EML-g3f4a5b6", "subject": "Backdoor Roth IRA — 2027 Planning",
     "from_name": "Tax Planning", "from_addr": "tax@wealthadvisors.com",
     "to_name": "You", "to_addr": "advisor@wealthadvisors.com",
     "client_id": "CLI-013", "category": "compliance",
     "date": "2026-11-05", "time": "09:30",
     "body": "Reminder: Sofia Martinez's backdoor Roth IRA conversion for 2026 is pending. The traditional IRA contribution of $7,000 was made on 10/15. Please initiate the Roth conversion before year-end to avoid pro-rata complications.\n\nAlso: 2027 contribution limits are expected to increase to $7,500. Recommend setting up automatic January contribution.",
     "read": False, "starred": True, "folder": "inbox"},

    {"id": "EML-g4a5b6c7", "subject": "Home Purchase Savings Update",
     "from_name": "Sofia Martinez", "from_addr": "sofia.martinez@email.com",
     "to_name": "You", "to_addr": "advisor@wealthadvisors.com",
     "client_id": "CLI-013", "category": "client",
     "date": "2026-11-04", "time": "18:30",
     "body": "Hi,\n\nQuick update — we've saved $110K toward our $150K down payment target. With our current savings rate we should hit the target by June 2027.\n\nShould we keep the down payment fund in the money market, or is there something slightly higher-yielding that's still safe for a 7-month horizon?\n\nThanks,\nSofia",
     "read": False, "starred": False, "folder": "inbox"},
]


def main():
    print("Seeding new clients...")
    accounts = json.loads(Path(__file__).with_name("demo_client_accounts.json").read_text(encoding="utf-8"))
    project = os.getenv("SIA_GOOGLE_CLOUD_PROJECT") or os.getenv("GOOGLE_CLOUD_PROJECT")
    if not project:
        raise SystemExit("Set SIA_GOOGLE_CLOUD_PROJECT to the intended synthetic data project.")
    cs = ClientStore(project=project)
    existing = {c["client_id"] for c in cs.list_clients()}

    for client in NEW_CLIENTS:
        cid = client["client_id"]
        if cid in existing:
            print(f"  {cid} already exists, skipping")
            continue
        cs.create_client({**client, "accounts": accounts[cid]})
        print(f"  {cid} ({client['profile']['name']}) created")

    print(f"\nSeeding {len(NEW_EMAILS)} new emails...")
    es = EmailStore(project=project)
    existing_emails = {e["id"] for e in es.list_all_emails()}

    for email in NEW_EMAILS:
        if email["id"] in existing_emails:
            print(f"  {email['id']} already exists, skipping")
            continue
        es.collection.document(email["id"]).set(email)
        print(f"  {email['id']} ({email['subject'][:50]}) created")

    print("\nDone! Verifying...")
    clients = cs.list_clients()
    emails = es.list_all_emails()
    print(f"  Total clients: {len(clients)}")
    print(f"  Total emails: {len(emails)}")


if __name__ == "__main__":
    main()
