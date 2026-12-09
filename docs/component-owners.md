# Component owners

Who owns each part of the Task Manager. When a test fails or a release criterion is not met, the owner of the component the failure belongs to is the person to name. Agents that report blocking issues take owners from this file and never invent one.

| Component | Paths | Owner | Escalation |
|---|---|---|---|
| Task API | `api/`, `api/openapi.yaml` | API team (lead: API tech lead) | Engineering manager |
| Web app | `web-app/` | Web team (lead: front-end tech lead) | Engineering manager |
| Database and seed data | `db/` | Data team (lead: database engineer) | Engineering manager |
| API and database tests | `tests/api/`, `tests/db/` | QE team (lead: QE lead) | Test manager |
| Web tests | `tests/web/` | QE team (lead: QE lead) | Test manager |
| CI and release gate | `.github/workflows/` | DevOps team (lead: release manager) | Release manager |

If a failure spans components, name the owner of the component where the fault is, not where it was detected: a failing API test caused by an API change belongs to the API team.
