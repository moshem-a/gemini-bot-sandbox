# AgentOps Live Test Sandbox

This repository is an isolated sandbox for exercising AgentOps live automation workflows
powered by Google ADK 2.0 and Gemini 4:

- **PR Review Loop:** inspects open pull requests (e.g. `feat/invoice-batch-summary`),
  runs `pytest`, posts review feedback, and pushes verified fixes.
- **Scraping Fleet (HITL):** checks `scrapers/catalog_scraper.py` against
  `https://books.toscrape.com/`, diagnoses the broken CSS selector, pauses for approval,
  and opens a remediation pull request.
- **Architect Agent:** inspects the repository layout and opens an ADR pull request.

## Structure

- `services/billing/client.py` — billing HTTP client
- `tests/test_billing_client.py` — unit tests for the billing client
- `scrapers/catalog_scraper.py` — catalog price scraper (intentionally broken selector)
- `tests/test_catalog_scraper.py` — unit test for `parse_prices`
