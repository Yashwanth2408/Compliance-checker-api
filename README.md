# Compliance Checker API

A simple FastAPI service that fetches a compliance policy and a target webpage, compares the page copy against the policy using an LLM, and returns structured non-compliance findings.

This project was built for the following task:
- Accept a webpage URL and a compliance policy URL.
- Check the webpage copy against the policy.
- Return the non-compliant findings in the API response.

Example policy and target:
- Policy: https://stripe.com/docs/treasury/marketing-treasury
- Target: https://mercury.com/

## Features
- FastAPI endpoint for compliance checks
- HTML scraping and cleanup for readable text extraction
- LLM-based policy comparison with structured JSON findings
- Severity levels and categories for each finding
- Health endpoint to verify LLM key configuration

## How It Works
1. The API fetches the policy URL and extracts readable text.
2. The API fetches the webpage URL and extracts readable text.
3. The LLM compares webpage content against the policy and returns JSON findings.
4. The API responds with a summary and structured violations.

## API Endpoints

### GET /
Returns service metadata and usage hints.

### GET /health
Returns whether `GROQ_API_KEY` is configured.

### POST /check
Runs the compliance check.

Request body:
```json
{
  "webpage_url": "https://mercury.com",
  "policy_url": "https://stripe.com/docs/treasury/marketing-treasury"
}
```

Response body (example shape):
```json
{
  "webpage_url": "https://mercury.com",
  "policy_url": "https://stripe.com/docs/treasury/marketing-treasury",
  "webpage_char_count": 10000,
  "policy_char_count": 10000,
  "total_findings": 3,
  "high_count": 1,
  "medium_count": 1,
  "low_count": 1,
  "summary": " 3 violation(s) found - 1 HIGH, 1 MEDIUM, 1 LOW.",
  "findings": [
    {
      "severity": "HIGH",
      "category": "Prohibited Term",
      "issue": "Uses restricted banking language not allowed by the policy",
      "violating_text": "...",
      "recommendation": "Replace with compliant wording per policy"
    }
  ]
}
```

## Local Setup

### 1) Create and activate a virtual environment
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 2) Install dependencies
```bash
pip install -r requirements.txt
```

### 3) Configure environment variables
Create a `.env` file in the project root:
```
GROQ_API_KEY=your_key_here
```

### 4) Run the API
```bash
uvicorn main:app --reload
```

The API will be available at:
- http://127.0.0.1:8000
- http://127.0.0.1:8000/docs

## Example Request
```bash
curl -X POST http://127.0.0.1:8000/check \
  -H "Content-Type: application/json" \
  -d '{
    "webpage_url": "https://mercury.com",
    "policy_url": "https://stripe.com/docs/treasury/marketing-treasury"
  }'
```

## Test Scripts
- Run a live API check: `python test_api.py`
- Run direct compliance check without the API: `python test_compliance.py`
- Run the scraper test: `python test_scraper.py`

## Notes
- Scraping limits the extracted text to 10,000 characters to keep the LLM prompt size manageable.
- The LLM is configured for deterministic output to reduce variability.
- The response format is enforced as JSON for reliable parsing.

## Tech Stack
- FastAPI
- Groq LLM (llama-3.3-70b-versatile)
- httpx
- BeautifulSoup4
- Pydantic
