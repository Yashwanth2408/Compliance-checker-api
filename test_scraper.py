from app.scraper import fetch_url_text

# Test 1: Fetch the Stripe compliance policy
print("=" * 60)
print("TEST 1: Stripe Treasury Compliance Policy")
print("=" * 60)

policy = fetch_url_text("https://stripe.com/docs/treasury/marketing-treasury")

if policy["success"]:
    print(f"Fetched successfully")
    print(f"   Characters extracted: {policy['char_count']}")
    print(f"\n--- First 1000 characters of policy ---\n")
    print(policy["text"][:1000])
else:
    print(f"Failed: {policy['error']}")

print("\n")

# Test 2: Fetch Mercury homepage
print("=" * 60)
print("TEST 2: Mercury.com Homepage")
print("=" * 60)

webpage = fetch_url_text("https://mercury.com")

if webpage["success"]:
    print(f"Fetched successfully")
    print(f"   Characters extracted: {webpage['char_count']}")
    print(f"\n--- First 1000 characters of webpage ---\n")
    print(webpage["text"][:1000])
else:
    print(f"Failed: {webpage['error']}")