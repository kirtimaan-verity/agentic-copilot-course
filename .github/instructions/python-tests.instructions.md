---
applyTo: "tests/api/**,tests/db/**"
---

# Copilot Instructions — Python Test Files

## Python Style
- PEP 8; maximum line length 120
- Type hints on every function signature
- f-strings only — never % or .format()

## pytest Rules
- Use pytest.raises(ExceptionType), not try/except, for exception tests
- Use pytest.mark.parametrize when the same logic is tested with several inputs
- Fixture scope is function by default; session only for expensive setup
