import os
from dotenv import load_dotenv
from app.scraper import fetch_url_text
from app.compliance import run_compliance_check

load_dotenv()

print("=" * 60)
print("STEP 1: Fetching Stripe compliance policy...")
print("=" * 60)
policy = fetch_url_text("https://stripe.com/docs/treasury/marketing-treasury")
if not policy["success"]:
    print(f" Policy fetch failed: {policy['error']}")
    exit(1)
print(f" Policy fetched - {policy['char_count']} characters\n")

print("=" * 60)
print("STEP 2: Fetching Mercury.com webpage...")
print("=" * 60)
webpage = fetch_url_text("https://mercury.com")
if not webpage["success"]:
    print(f" Webpage fetch failed: {webpage['error']}")
    exit(1)
print(f" Webpage fetched - {webpage['char_count']} characters\n")

print("=" * 60)
print("STEP 3: Running compliance check via Groq (llama-3.3-70b)...")
print("=" * 60)

findings = run_compliance_check(
    policy_text=policy["text"],
    webpage_text=webpage["text"],
    webpage_url="https://mercury.com"
)

print(f"\n Total findings: {len(findings)}\n")

if not findings:
    print(" No violations found.")
else:
    high   = [f for f in findings if f.severity == "HIGH"]
    medium = [f for f in findings if f.severity == "MEDIUM"]
    low    = [f for f in findings if f.severity == "LOW"]

    print(f"  HIGH   : {len(high)}")
    print(f"  MEDIUM : {len(medium)}")
    print(f"  LOW    : {len(low)}")
    print()

    for i, f in enumerate(findings, 1):
        icon = " " if f.severity == "HIGH" else " " if f.severity == "MEDIUM" else " "
        print(f"{icon} Finding #{i} [{f.severity}] - {f.category}")
        print(f"   Issue      : {f.issue}")
        print(f"   Violating  : \"{f.violating_text}\"")
        print(f"   Fix        : {f.recommendation}")
        print()