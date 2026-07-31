#!/usr/bin/env python3
"""Migration: add project_slug to projects and populate unique slugs per user.

Usage:
  python scripts/migrate_add_project_slug.py [--db /path/to/unified_database.db]

The script will:
- Back up the DB to unified_database.db.bak.TIMESTAMP
- ALTER TABLE projects ADD COLUMN project_slug TEXT if missing
- For projects missing slugs, generate slugs from name and ensure per-user uniqueness
- Create UNIQUE INDEX on (user_id, project_slug)

This script is idempotent and safe to run multiple times.
"""
import sqlite3
import sys
import time
from pathlib import Path
import re
import shutil


def slugify(value: str) -> str:
    if not value:
        return ''
    v = value.strip().lower()
    v = re.sub(r"[^a-z0-9\-\s]", "", v)
    v = re.sub(r"[\s_]+", "-", v)
    v = re.sub(r"-+", "-", v)
    v = v.strip('-')
    return v[:100]


def ensure_unique_slug(conn, user_id, base_slug, project_id):
    slug = base_slug or f"project-{project_id}"
    cur = conn.cursor()
    candidate = slug
    suffix = 1
    while True:
        cur.execute("SELECT 1 FROM projects WHERE user_id = ? AND project_slug = ?", (user_id, candidate))
        if not cur.fetchone():
            return candidate
        suffix += 1
        candidate = f"{slug}-{suffix}"


def has_column(conn, table, column_name):
    cur = conn.cursor()
    cur.execute(f"PRAGMA table_info({table})")
    cols = [r[1] for r in cur.fetchall()]
    return column_name in cols


def backup_db(db_path: Path):
    t = int(time.time())
    bak = db_path.with_suffix(f".db.bak.{t}")
    shutil.copy2(db_path, bak)
    return bak


def main():
    db_arg = None
    if len(sys.argv) > 1:
        if sys.argv[1] in ('--db', '-d') and len(sys.argv) > 2:
            db_arg = Path(sys.argv[2])
        else:
            db_arg = Path(sys.argv[1])

    if db_arg:
        db_path = db_arg
    else:
        db_path = Path(__file__).parent.parent / 'unified_database.db'

    if not db_path.exists():
        print('Database not found at', db_path)
        sys.exit(1)

    print('Backing up DB...')
    bak = backup_db(db_path)
    print('Backup created at', bak)

    conn = sqlite3.connect(db_path)
    conn.execute('PRAGMA foreign_keys = ON')
    cur = conn.cursor()

    try:
        # Add column if missing
        if not has_column(conn, 'projects', 'project_slug'):
            print('Adding project_slug column to projects...')
            cur.execute('ALTER TABLE projects ADD COLUMN project_slug TEXT')
            conn.commit()
        else:
            print('project_slug column already exists; skipping ALTER')

        # Add slug_is_id column if missing
        if not has_column(conn, 'projects', 'slug_is_id'):
            print('Adding slug_is_id column to projects...')
            cur.execute('ALTER TABLE projects ADD COLUMN slug_is_id INTEGER DEFAULT 0')
            conn.commit()
        else:
            print('slug_is_id column already exists; skipping ALTER')

        # Find projects missing a slug
        cur.execute("SELECT user_id, project_id, name, project_slug FROM projects")
        rows = cur.fetchall()

        to_update = []
        for user_id, project_id, name, project_slug in rows:
            if project_slug is None or str(project_slug).strip() == '':
                base = slugify(name) if name else ''
                unique = ensure_unique_slug(conn, user_id, base, project_id)
                to_update.append((unique, user_id, project_id))

        print(f'Found {len(to_update)} projects needing slugs')
        for slug, user_id, project_id in to_update:
            cur.execute(
                'UPDATE projects SET project_slug = ? WHERE user_id = ? AND project_id = ?',
                (slug, user_id, project_id)
            )
        conn.commit()

        # Populate slug_is_id for rows where slug is numeric
        print('Populating slug_is_id where slug is numeric...')
        cur.execute("UPDATE projects SET slug_is_id = 1 WHERE project_slug GLOB '[0-9]*'")
        conn.commit()

        # Create unique index
        print('Creating unique index on (user_id, project_slug) if not exists...')
        cur.execute('CREATE UNIQUE INDEX IF NOT EXISTS idx_projects_user_slug ON projects(user_id, project_slug)')
        conn.commit()

        print('Migration completed successfully.')
        if to_update:
            print('Updated slugs for projects:')
            for slug, user_id, project_id in to_update:
                print(f' user_id={user_id} project_id={project_id} -> {slug}')
    except Exception as e:
        print('Migration failed:', e)
    finally:
        conn.close()


if __name__ == '__main__':
    main()
