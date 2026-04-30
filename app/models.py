from pydantic import BaseModel, field_validator


class ComplianceCheckRequest(BaseModel):
    """
    Input to the compliance check endpoint.
    Both URLs are REQUIRED - no defaults, no hardcoding.
    The caller always decides what to check and what policy to use.
    """
    webpage_url: str
    policy_url: str

    @field_validator("webpage_url", "policy_url")
    @classmethod
    def must_be_valid_url(cls, v: str) -> str:
        v = v.strip()
        if not v.startswith(("http://", "https://")):
            raise ValueError(f"Must be a full URL starting with http:// or https:// - got: {v}")
        return v

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "webpage_url": "https://example-fintech.com",
                    "policy_url": "https://example-policy-page.com"
                }
            ]
        }
    }


class Finding(BaseModel):
    severity: str           # "HIGH" | "MEDIUM" | "LOW"
    category: str           # e.g. "Prohibited Term", "Missing Disclosure"
    issue: str              # which rule is broken
    violating_text: str     # exact quote from the webpage
    recommendation: str     # how to fix it


class ComplianceCheckResponse(BaseModel):
    webpage_url: str
    policy_url: str
    webpage_char_count: int
    policy_char_count: int
    total_findings: int
    high_count: int
    medium_count: int
    low_count: int
    summary: str
    findings: list[Finding]