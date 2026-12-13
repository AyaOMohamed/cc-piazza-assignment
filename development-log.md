# Development Log

This log records significant development milestones. The initial entries below are retrospective summaries compiled on 2026-12-13; dates for when the original work was completed were not recorded. Add a new dated entry whenever a future milestone is completed.

## Retrospective Milestones

### Application Package Structure

- Moved application modules, routers, schemas, and seed code into the `app` package.
- Updated imports and the Uvicorn entry point to use `app.main:app`.
- **Validation:** Full test suite passed after the import changes.

### Authentication and API Security

- Added or verified unique usernames and email addresses, password hashing, JWT authentication, and safe user/token response schemas.
- Expanded API tests for duplicate registration, protected endpoints, missing/invalid/expired tokens, and response data that must not reveal password hashes or secrets.
- **Validation:** Authentication tests and the full test suite passed.

### UTC Expiry Handling

- Standardized application time on UTC, normalized timezone-offset expiry timestamps, and rejected expiry timestamps without an explicit timezone.
- Added unit and API coverage for offset normalization, timezone-less input rejection, and expiry boundaries.
- **Validation:** UTC-focused tests and the full test suite passed.

### Database Integrity

- Added database uniqueness for usernames and for the `(post_id, user_id)` reaction pair.
- Added SQLite foreign-key enforcement through `create_sqlite_engine()` and a persistence test that verifies orphan records are rejected.
- **Validation:** Foreign-key enforcement and reaction behavior were tested; the full test suite passed.
- **Note:** Existing SQLite databases are not altered by SQLAlchemy `create_all`; schema changes to existing databases require migration or recreation.

### API Error Handling

- Standardized database write failure responses in authentication and post routes, including rollback behavior and non-sensitive error messages.
- Added API coverage for database errors during post and reaction writes.
- **Validation:** Relevant API tests and the full test suite passed.

### Continuous Integration

- Added GitHub Actions checks for Black formatting and the full pytest suite on pushes and pull requests.
- **Validation:** Workflow YAML, formatting check, and test suite were verified locally.

### Documentation and Technical Report

- Updated the README with API rules, setup and deployment guidance, CI/CD information, and linked section navigation.
- Created `TECHNICAL_REPORT.md` with architecture, implementation, testing, critical reflection, and containerisation content, including a Mermaid architecture diagram.
- **Validation:** README and report diagnostics were checked; the test suite passed after relevant changes.

## Future Entries

Use this format for new milestones:

### YYYY-MM-DD — Milestone title

- **Goal:** What was being addressed.
- **Changes:** Important implementation or documentation changes.
- **Validation:** Tests, formatting checks, or manual verification performed.
- **Follow-up:** Any known limitation or next step, if applicable.
