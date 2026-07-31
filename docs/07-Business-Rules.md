# ⚖️ Business Rules

**Last Updated:** August 1, 2026

---

## 🔐 Authentication Rules

1. **Username must be unique** across all users
2. **Password minimum:** 8 characters
3. **Password must contain:** At least one letter AND one number
4. **Session duration:** 30 days
5. **Concurrent logins:** Allowed (same user, multiple devices)

---

## 👤 User Management

1. Users can only see their own data
2. User IDs are auto-incrementing integers
3. Usernames are case-sensitive
4. No email verification required (MVP)
5. No password reset functionality (MVP)

---

## 📋 Projects

1. **Name is required** for all projects
2. **Project slugs must be unique** per user
3. **Slug generation:** Lowercase, alphanumeric + hyphens only
4. **Valid statuses:** planning, in-progress, completed, on-hold
5. **Default status:** planning
6. **Project IDs** are unique per user (not globally unique)
7. **Composite primary key:** (user_id, project_id)

---

## 🧶 Yarns

1. **No required fields** (all optional)
2. **Yarn IDs** are globally unique (auto-increment)
3. **User isolation** via `created_by` foreign key
4. **Numeric fields** (quantity, yardage) accept decimals
5. **Weight values:** lace, fingering, sport, dk, worsted, bulky, super bulky
6. **Units:** Free-form text (skeins, balls, grams, ounces)

---

## 📊 CSV Import Rules

### General
1. **First row must be headers**
2. **Comment rows** (starting with #) are skipped
3. **Empty rows** are skipped
4. **Partial imports allowed:** Some rows can fail while others succeed
5. **File size limit:** 10MB (future enforcement)
6. **Format:** CSV only (.csv extension required)

### Yarns Import
1. All fields optional
2. Numeric fields auto-converted to float
3. Text fields trimmed of whitespace
4. `created_by` automatically set to current user

### Projects Import
1. `name` field required
2. `status` defaults to "planning" if omitted
3. `project_slug` auto-generated from name
4. Duplicate slugs will fail

---

## 🔒 Data Isolation

1. **Projects** filtered by `user_id` in session
2. **Yarns** filtered by `created_by` in session
3. **No cross-user data access** allowed
4. **Foreign keys enforce** referential integrity

---

## 📤 Export Rules

1. **Only user's own data** can be exported
2. **All rows included** (no pagination)
3. **Timestamp included** in export filename
4. **Format:** CSV with headers
5. **Encoding:** UTF-8

---

## 🎨 UI Rules

### Dark Mode
1. Preference stored per user in database
2. Synced between client and server
3. Applied immediately on toggle
4. Persists across sessions
5. Default: Light mode

### Navigation
1. **Public pages:** Home, Schemas, Auth
2. **Protected pages:** Projects, Yarns
3. **Redirect to /auth** if not logged in
4. **Active page highlighting** in navbar

---

## 📏 Validation Rules

### Username
- Minimum: 1 character
- Maximum: None enforced (database TEXT)
- Special characters: Allowed
- Whitespace: Allowed but not recommended

### Password
- Minimum: 8 characters
- Must contain: Letter AND number
- Maximum: None enforced
- Special characters: Allowed and recommended

### Project Name
- Minimum: 1 character
- Maximum: None enforced (database TEXT)
- Special characters: Allowed
- Emoji: Allowed

### Yarn Fields
- All fields: Optional
- Numeric fields: Accept decimals
- Text fields: Free-form

---

## 🚫 Constraints

1. **Cannot delete users** (no endpoint exists)
2. **Cannot edit projects** (MVP limitation)
3. **Cannot edit yarns** (MVP limitation)
4. **Cannot link yarns to projects** (MVP limitation)
5. **No pagination** on list views (all items shown)
6. **No search/filter** (MVP limitation)

---

**Last Updated:** August 1, 2026
