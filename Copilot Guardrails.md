# Copilot / AI Guardrails

## Database Assumptions

- This project uses **SQLite**.
- The main database is `unified_database.db` which contains all user, yarn, project, and inventory data.
- Do **NOT** use MySQL-specific types, syntax, or features.
- Avoid types such as `TINYINT`, `MEDIUMINT`, `UNSIGNED`, `AUTO_INCREMENT`, or MySQL-only index options.
- Use SQLite-compatible types and behaviors only (e.g. `INTEGER`, `TEXT`, `REAL`, `BLOB`).
- Assume SQLite's dynamic typing rules, not MySQL's strict typing.

## Schema Synchronization (Required)

- A `database.dbml` file exists and is the **source of truth** for database structure.
- **Any change** to the database schema **must** be reflected in `database.dbml`.
- This includes:
  - Creating or deleting tables
  - Adding, removing, or renaming columns
  - Changing column types or constraints
  - Adding or modifying indexes or relationships
- If a schema change is made and `database.dbml` is not updated, the change is considered incomplete.

When modifying database structure, update `database.dbml` in the same change set.

## Database Files

- `unified_database.db` - Main SQLite database (all tables)
- `database.dbml` - Database schema documentation (source of truth)
- `create_database.py` - Script to initialize the database
