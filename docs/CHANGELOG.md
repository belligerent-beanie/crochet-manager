# 📝 Changelog

All notable changes to Crochet Manager will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] - 2026-08-01

### 🎉 Initial MVP Release

#### Added
- User authentication (signup/login/logout)
- Password strength validation (8+ chars, letter + number)
- User preferences (dark mode)
- Project management (create, view, list)
- Yarn inventory (create, view, list with 9 fields)
- CSV bulk import/export for yarns
- CSV bulk import/export for projects
- Database schema viewer
- Multi-user data isolation
- Dark mode UI support
- Responsive design

#### Security
- Password hashing with PBKDF2-SHA256
- SQL injection protection via parameterized queries
- XSS protection via template auto-escaping
- Session-based authentication
- HTTP-only session cookies

#### Documentation
- Complete API documentation
- System architecture docs
- Deployment guide
- Testing documentation
- 14 comprehensive docs in `/docs/`

#### Testing
- 30+ automated API tests
- 11 visual browser tests
- 100% critical feature coverage
- Security testing (SQL injection, XSS)

---

## [Unreleased]

### Planned for v1.1.0
- Edit functionality for projects
- Edit functionality for yarns
- Delete functionality for projects
- Delete functionality for yarns
- Search and filter for yarns
- Link yarns to projects

### Planned for v2.0.0
- Google OAuth integration
- Email verification
- Pattern import from PDF
- Stitch dictionary
- Progress tracking
- Photo upload

---

**Version Format:** MAJOR.MINOR.PATCH
- **MAJOR** - Incompatible API changes
- **MINOR** - New features (backward compatible)
- **PATCH** - Bug fixes (backward compatible)
