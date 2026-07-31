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

# UI Consistency Guardrail

## When Creating New UI Elements

Before generating code for new pages, modals, dialogs, forms, or other UI components:

1. **Search the codebase** for existing similar components
   - Look for components of the same type (e.g., existing modals when creating a new modal)
   - Identify patterns in component structure, styling, and implementation

2. **Present options to the user**
   - If similar components exist, show the user 2-3 relevant examples
   - Ask which component should serve as the reference/template
   - Example: "I found these existing modals: `ConfirmationModal`, `SettingsModal`, and `UserProfileModal`. Which should I use as a reference for the new modal?"

3. **Maintain consistency**
   - Use the selected component as a template for:
     - Styling approach (CSS modules, Tailwind, styled-components, etc.)
     - Structure and organization
     - Props pattern and naming conventions
     - Animation/transition patterns
     - Accessibility patterns (ARIA attributes, focus management, etc.)
   - Preserve project-wide design system conventions

## Benefits

- Ensures visual and functional consistency across the application
- Reduces maintenance burden by following established patterns
- Improves user experience through predictable UI behavior
- Speeds up development by leveraging existing, tested code

## Example Workflow

```
User: "Create a new confirmation dialog for deleting users"

Copilot: I found these existing dialogs in the codebase:
1. `ConfirmDeleteItemDialog` - uses shadcn/ui AlertDialog
2. `WarningModal` - custom modal with Tailwind
3. `ActionConfirmationDialog` - uses MUI Dialog

Which would you like me to use as a reference for styling and structure?
```

# Temporary Changelog Management

## Purpose and Scope

`changes_made.txt` is a **temporary, human-readable reference file** used at the end of development sessions to help draft commit messages. It is NOT a source-of-truth for the repository and should never be used for programmatic logic, CI/CD pipelines, or production workflows.

## File Location and Format

**Location:** `changes_made.txt` at the repository root

**Date Header Format:**
```
DD Month_name YYYY
```
Example: `27 Feb 2026`

**Entry Format:**
Under each date header, use one of these formats:
- `- [HH:MM:SS] <short-commit-hash> <description>` (when added by script)
- `- <description>` (when added manually)

Example:
```
27 Feb 2026
- [14:32:15] a3f2c1b Fixed user authentication bug
- [15:20:03] Updated API documentation
- Added new validation for form inputs
```

## Update Policy

1. **Prefer manual updates** using `scripts/scripts/update_changelog.py` or by running the script directly
2. **Do NOT rely on this file** for any programmatic logic, automation, or CI workflows
3. **Add to .gitignore** (recommended) to prevent accidental commits and maintain its temporary nature

## Automation Guidelines

If automated updates are desired:
- Use an explicit Git hook or CI job that calls `scripts/update_changelog.py`
- Remember: Guardrails document desired behavior but do NOT themselves execute code
- Keep automation optional and clearly documented

## Copilot Instructions

**When making code changes:**

- **DO NOT automatically update** `changes_made.txt` unless explicitly instructed by the user
- **Only append entries** if:
  - The user explicitly requests it, OR
  - A project-specific script/hook is present and documented
- **When mentioning the file**, remind the user it is temporary and should not be treated as a source-of-truth
- **If asked about commit messages**, suggest using `changes_made.txt` as a reference but emphasize it should be reviewed and not relied upon programmatically

**Example interaction:**
```
User: "Add error handling to the login function"

Copilot: [Makes code changes]

If user says "update the changelog":
Copilot: "I can add an entry to changes_made.txt (temporary reference file). 
Note: This file is for drafting commit messages and should be in .gitignore. 
Should I add: '- Added error handling to login function'?"
```

## Key Reminders

- ✅ Temporary human reference only
- ✅ Helps draft commit messages at end of session
- ✅ Should be in `.gitignore`
- ❌ Not a source-of-truth
- ❌ Not for programmatic use
- ❌ Not for CI/CD workflows
