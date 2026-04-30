import os
import json
import re
from groq import Groq
from dotenv import load_dotenv
from app.models import Finding

load_dotenv()

# Initialize Groq client - picks up GROQ_API_KEY from .env automatically
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Best free model on Groq for reasoning tasks
GROQ_MODEL = "llama-3.3-70b-versatile"


def build_prompt(policy_text: str, webpage_text: str, webpage_url: str) -> str:
    """
    Construct the compliance checking prompt.
    Structured so the LLM understands its role, the rules, the content,
    and returns a strictly formatted JSON response.
    """
    return f"""You are a senior compliance officer specializing in financial services marketing regulations.

Your job is to analyze a webpage's marketing content against a compliance policy and identify ALL violations.

=== COMPLIANCE POLICY (Source of Truth) ===
{policy_text}

=== WEBPAGE CONTENT TO CHECK ===
URL: {webpage_url}

{webpage_text}

=== YOUR TASK ===
Carefully read every sentence of the webpage content.
Compare it against every rule in the compliance policy above.
Identify ALL non-compliant content — things that violate the policy rules.

Return a JSON object with a single key "findings" containing an array of violations.

Each violation object must have exactly these fields:
- "severity": "HIGH" or "MEDIUM" or "LOW"
  Use HIGH for: direct use of a prohibited term, missing required disclosure
  Use MEDIUM for: misleading implication, borderline language, ambiguous claim
  Use LOW for: best-practice improvement, minor language cleanup needed

- "category": a short label such as:
  "Prohibited Term" | "Missing Disclosure" | "FDIC Language" | "Banking Language" |
  "Interest/Yield Language" | "Misleading Claim" | "Cash Back Compliance" | "Other"

- "issue": a clear, specific explanation of which rule in the policy is being violated

- "violating_text": the EXACT quote copied from the webpage that is non-compliant (max 120 characters)

- "recommendation": specific corrective action or replacement wording

If there are NO violations found, return: {{"findings": []}}

STRICT RULES:
- Only flag content that actually appears in the webpage text provided
- Do not invent violations or flag things not present in the text
- Be precise — quote the exact violating text as it appears
- Return ONLY valid JSON. No markdown fences, no explanation outside JSON."""


def parse_llm_response(raw_response: str) -> list[Finding]:
    """
    Safely parse the LLM JSON response into Finding objects.
    Handles edge cases where model wraps output in markdown code blocks.
    """
    # Strip markdown code fences if present
    cleaned = re.sub(r"```(?:json)?\s*", "", raw_response).strip()
    cleaned = cleaned.rstrip("`").strip()

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"LLM returned invalid JSON.\n"
            f"Error: {e}\n"
            f"Raw response (first 500 chars):\n{raw_response[:500]}"
        )

    # Handle both {"findings": [...]} and a raw array []
    if isinstance(data, dict):
        items = data.get("findings", [])
    elif isinstance(data, list):
        items = data
    else:
        items = []

    findings = []
    for item in items:
        try:
            findings.append(Finding(
                severity=item.get("severity", "LOW").upper(),
                category=item.get("category", "Other"),
                issue=item.get("issue", ""),
                violating_text=item.get("violating_text", ""),
                recommendation=item.get("recommendation", ""),
            ))
        except Exception:
            continue  # skip malformed individual findings silently

    return findings


def run_compliance_check(
    policy_text: str,
    webpage_text: str,
    webpage_url: str
) -> list[Finding]:
    """
    Main function: sends policy + webpage to Groq LLM,
    returns a structured list of compliance violations.
    """
    prompt = build_prompt(policy_text, webpage_text, webpage_url)

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a compliance officer. You always respond with "
                    "valid JSON only. No markdown, no explanation outside JSON."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1,          # low = factual, consistent
        max_tokens=4096,
        response_format={"type": "json_object"},   # forces JSON output
    )

    raw_text = response.choices[0].message.content
    findings = parse_llm_response(raw_text)
    return findings