# 📝 Decision Log

**Last Updated:** August 1, 2026

---

## Architecture Decisions

### ADR-001: SQLite vs PostgreSQL
**Date:** July 2026  
**Status:** Accepted  
**Context:** Choosing database for MVP

**Decision:** Use SQLite for MVP

**Rationale:**
- Zero configuration required
- File-based (easy backup)
- Sufficient for <1000 users
- Easy to migrate to PostgreSQL later

**Consequences:**
- Limited concurrent writes
- File locking on heavy load
- Migration path needed for scale

---

### ADR-002: Flask vs Django
**Date:** July 2026  
**Status:** Accepted

**Decision:** Use Flask

**Rationale:**
- Lightweight and simple
- Faster MVP development
- Less boilerplate than Django
- Sufficient for current needs

**Consequences:**
- Manual ORM (raw SQL)
- Need to add features Django includes
- More flexibility in structure

---

### ADR-003: Session Storage
**Date:** July 2026  
**Status:** Accepted

**Decision:** Flask server-side sessions with 30-day expiration

**Rationale:**
- Simple implementation
- Built into Flask
- Adequate security for MVP
- No external dependencies

**Consequences:**
- Sessions lost on server restart
- Not suitable for load balancing (yet)
- Future migration to Redis needed for scale

---

### ADR-004: Password Requirements
**Date:** August 2026  
**Status:** Accepted

**Decision:** Minimum 8 characters, must contain letter + number

**Rationale:**
- Balance security and usability
- Prevents weak passwords like "password" or "12345678"
- Industry standard minimum
- Clear error messages guide users

**Consequences:**
- Some users may find restrictive
- Need to communicate requirements clearly

---

### ADR-005: CSV Format for Bulk Import
**Date:** August 2026  
**Status:** Accepted

**Decision:** Support CSV only (not Excel/JSON)

**Rationale:**
- Universal format
- Easy to generate from any spreadsheet app
- Simple to parse
- Lightweight

**Consequences:**
- Users with .xlsx need to convert
- Future enhancement: native Excel support

---

### ADR-006: Composite Primary Key for Projects
**Date:** July 2026  
**Status:** Accepted

**Decision:** Use (user_id, project_id) as composite primary key

**Rationale:**
- Ensures unique project_id per user
- Allows simple incrementing IDs per user
- Natural data isolation
- Efficient querying

**Consequences:**
- More complex than single ID
- Requires both fields in queries
- URLs need user context or slug

---

### ADR-007: URL Slugs for Projects
**Date:** July 2026  
**Status:** Accepted

**Decision:** Auto-generate URL-friendly slugs from project names

**Rationale:**
- Better URLs than numeric IDs
- SEO-friendly (future)
- Human-readable
- Automatic (no user input required)

**Consequences:**
- Must handle slug collisions
- Slug changes if name changes (future concern)
- Complexity in slug generation logic

---

### ADR-008: No Authentication on Schema Viewer
**Date:** July 2026  
**Status:** Accepted

**Decision:** Allow public access to database schema viewer

**Rationale:**
- Educational tool
- No sensitive data exposed
- Demonstrates transparency
- Useful for developers

**Consequences:**
- Database structure is public knowledge
- Security through data isolation, not obscurity

---

### ADR-009: Dark Mode in Database
**Date:** August 2026  
**Status:** Accepted

**Decision:** Store dark mode preference in database, not just localStorage

**Rationale:**
- Syncs across devices
- Persists after cache clear
- Part of user profile
- Can be changed via API

**Consequences:**
- Requires API endpoint
- Extra database query on each page load
- More implementation work

---

### ADR-010: CSV Import Partial Success
**Date:** August 2026  
**Status:** Accepted

**Decision:** Allow partial imports (some rows succeed, others fail)

**Rationale:**
- Better UX than all-or-nothing
- Users can fix errors and re-import failed rows
- Common in data import tools
- Provides detailed error messages

**Consequences:**
- More complex error handling
- Need to report which rows failed
- Transaction handling complexity

---

## Technology Choices

| Technology | Alternative Considered | Reason Chosen |
|------------|------------------------|---------------|
| Python | Node.js, Ruby | Team familiarity, great libraries |
| Flask | Django, FastAPI | Simplicity, flexibility |
| SQLite | PostgreSQL, MySQL | Easy setup, sufficient for MVP |
| Jinja2 | React, Vue | Server-side rendering, simpler |
| Vanilla JS | jQuery, React | No build step, modern enough |
| Werkzeug | bcrypt, passlib | Included with Flask |

---

## Rejected Ideas

### User Emails
**Why Rejected:** Adds complexity (verification, password reset)  
**Future:** May add in v2.0.0

### Real-time Collaboration
**Why Rejected:** Out of scope for MVP  
**Future:** v3.0.0 feature

### Pattern Marketplace
**Why Rejected:** Legal/business complexity  
**Future:** Possible v3.0+ if there's demand

### Native Mobile App
**Why Rejected:** Web-first approach  
**Future:** v2.0.0 as PWA, v3.0.0 as native

---

**Last Updated:** August 1, 2026
