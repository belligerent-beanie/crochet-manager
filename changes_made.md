# Changes made — 27 Feb 2026

This file summarizes the edits made on 27 Feb 2026. It is a temporary, human-readable record used to draft commit messages and should not be treated as a source-of-truth.

## Test suite & test DB
- Added pytest configuration and helpers: tests/conftest.py, tests/fixtures.py, pytest.ini, run_tests.sh
- Added unit and integration tests: tests/unit/* and tests/integration/* (auth, projects, yarns)
- Test schema: tests/test_data/initial_schema.sql updated to include project_slug and slug_is_id
- Test DB convenience script: scripts/insert_test_entries.py (creates fixed test user: `test_user` / `TestPass123!`, sample yarn and project). Supports API path or direct DB insert and honors USE_TEST_DB / TEST_DB_PATH.

## Schema & migration
- DBML updated: unified_database.dbml now documents `project_slug` and `slug_is_id` on `projects`
- Migration script: scripts/migrate_add_project_slug.py added/updated to backup DB, add columns if missing, populate slugs (transliteration fallback to id), set slug_is_id, and create unique index (user_id, project_slug)
- tests/test_data/initial_schema.sql aligned with DBML changes for test DB creation

## Backend (app.py)
- DB selection: honor TEST_DB_PATH or USE_TEST_DB to point to test_unified.db
- Slug logic: added `unidecode` transliteration, `slugify()`, `is_valid_slug()`, and `slug_is_id` handling
- Project endpoints:
  - POST /api/projects (create; accepts project_slug, image base64, completed_at; enforces per-user slug uniqueness)
  - POST /api/projects/validate (suggest slug, heuristics, PII warnings)
  - POST /api/projects/check_slug (availability)
  - DELETE /api/projects/<project_slug> (delete project and related rows)
  - GET /projects/<username>/<project_slug> (project detail; owner-only)
- Formatting: projects list and detail format timestamps to `DD Month YY` where possible

## Frontend templates & assets
- templates/projects.html: project list uses card-style entries, create button opens modal, per-item Edit/Delete actions, delete confirmation modal, links use `username` + `project_slug`
- templates/project_detail.html: new project detail view showing metadata and linked yarns
- templates/base.html: exposes `window.__USERNAME__` and includes project CSS
- Static assets added/updated:
  - static/js/project_slug_check.js — debounced validation, transliteration-aware suggestion, availability checks, image preview and resizing, file-input reset handling, AJAX create
  - static/js/projects_actions.js — edit navigation and delete modal wiring
  - static/css/project.css — card styling, create-btn, spinner, modal styles, action buttons

## Docs & misc
- docs/example_project_create.md — walkthrough and API examples
- tbd_27feb.txt and changes_made_feb27.txt created as task notes

## Notes & next steps
- Existing `unified_database.db` requires running the migration script to add new columns and indexes.
- Server performs final validation — client-side checks are UX aids only.
- Consider adding slug uniqueness suggestion improvements, edit modal for projects, and accessible animations for modals.

---

(End of 27 Feb 2026 summary)
