---
name: review-tests
description: Review the open test files for correctness, quality, maintainability and performance
---
# Prompt: Review Automation Tests

Review the currently open test file(s) for:

**Correctness**
- Does each test actually test what its name says?
- Are there assertions that would still pass if the feature were broken?

**Quality**
- Are tests independent — no shared mutable state?
- Do they clean up after themselves?
- Any hardcoded values that belong in environment variables or fixtures?

**Maintainability**
- Could a new joiner tell what the test does from its name and assertions alone?
- Any duplicated pattern that should become a shared fixture?

**Performance**
- Any unnecessary waits or sleeps?

For every issue report: (1) the test name or line, (2) the specific problem,
(3) the corrected code. If a file has no issues in a category, say so explicitly rather than staying silent.
