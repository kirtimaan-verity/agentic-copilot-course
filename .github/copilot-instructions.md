# Copilot Instructions — Automation Engineering

## Test Framework Rules
- Web UI tests use Playwright with TypeScript, never Selenium
- API tests use pytest with the requests library
- Database tests use pytest with direct SQL, no ORM

## File Naming
- Playwright specs: tests/web/<feature>.spec.ts
- pytest API tests: tests/api/test_<feature>.py

## Code Quality
- Never hardcode URLs — read BASE_URL / API_BASE_URL from the environment
- Never use hard waits (sleep, waitForTimeout); use web-first assertions
- Every test must be independent and leave no state behind

## Test Structure
- Test names state the expected behaviour: test_<action>_<condition>_<expected>
- One logical assertion per test
