import httpx
import json

response = httpx.post(
    "http://127.0.0.1:8000/check",
    json={
        "webpage_url": "https://brex.com",
        "policy_url": "https://stripe.com/docs/treasury/marketing-treasury"
    },
    timeout=60.0
)

data = response.json()

print(f"Status     : {response.status_code}")
print(f"Summary    : {data['summary']}")
print(f"Findings   : {data['total_findings']} ({data['high_count']} HIGH, {data['medium_count']} MEDIUM, {data['low_count']} LOW)")
print()

for i, f in enumerate(data["findings"], 1):
    icon = " " if f["severity"] == "HIGH" else " " if f["severity"] == "MEDIUM" else " "
    print(f"{icon} #{i} [{f['severity']}] {f['category']}")
    print(f"   Issue     : {f['issue']}")
    print(f"   Violating : \"{f['violating_text']}\"")
    print(f"   Fix       : {f['recommendation']}")
    print()