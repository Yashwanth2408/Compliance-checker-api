import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.models import ComplianceCheckRequest, ComplianceCheckResponse, Finding
from app.scraper import fetch_url_text
from app.compliance import run_compliance_check

load_dotenv()

# ── App setup ────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Compliance Checker API",
    description="Checks any webpage against a compliance policy using Groq LLM.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Routes ───────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {
        "service": "Compliance Checker API",
        "version": "1.0.0",
        "llm": "Groq - llama-3.3-70b-versatile",
        "usage": "POST /check with { webpage_url, policy_url }",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    groq_key_set = bool(os.getenv("GROQ_API_KEY"))
    return {
        "status": "ok" if groq_key_set else "missing GROQ_API_KEY",
        "groq_key_configured": groq_key_set,
    }


@app.post("/check", response_model=ComplianceCheckResponse)
def check_compliance(req: ComplianceCheckRequest):
    """
    Main endpoint.
    Takes a webpage URL + policy URL, fetches both,
    runs LLM compliance check, returns structured findings.
    """

    # ── 1. Fetch compliance policy ───────────────────────────────────────────
    policy_result = fetch_url_text(req.policy_url)
    if not policy_result["success"]:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to fetch policy URL: {policy_result['error']}"
        )

    # ── 2. Fetch webpage ─────────────────────────────────────────────────────
    webpage_result = fetch_url_text(req.webpage_url)
    if not webpage_result["success"]:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to fetch webpage URL: {webpage_result['error']}"
        )

    # ── 3. Run LLM compliance check ──────────────────────────────────────────
    try:
        findings = run_compliance_check(
            policy_text=policy_result["text"],
            webpage_text=webpage_result["text"],
            webpage_url=req.webpage_url,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=500,
            detail=f"LLM response parsing failed: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Compliance check failed: {str(e)}"
        )

    # ── 4. Build summary counts ──────────────────────────────────────────────
    high_count   = sum(1 for f in findings if f.severity == "HIGH")
    medium_count = sum(1 for f in findings if f.severity == "MEDIUM")
    low_count    = sum(1 for f in findings if f.severity == "LOW")

    if not findings:
        summary = " No violations found. Webpage appears compliant with the policy."
    else:
        summary = (
            f" {len(findings)} violation(s) found - "
            f"{high_count} HIGH, {medium_count} MEDIUM, {low_count} LOW."
        )

    return ComplianceCheckResponse(
        webpage_url=req.webpage_url,
        policy_url=req.policy_url,
        webpage_char_count=webpage_result["char_count"],
        policy_char_count=policy_result["char_count"],
        total_findings=len(findings),
        high_count=high_count,
        medium_count=medium_count,
        low_count=low_count,
        summary=summary,
        findings=findings,
    )