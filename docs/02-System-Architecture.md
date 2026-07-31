# 🏗️ System Architecture

**Last Updated:** August 1, 2026

---

## 🎯 Overview

Crochet Manager is a web-based application built using a simple 3-tier architecture:
1. **Presentation Layer** - HTML/CSS/JavaScript (Jinja2 templates)
2. **Application Layer** - Flask (Python)
3. **Data Layer** - SQLite database

---

## 📊 Architecture Diagram

```
┌─────────────────────────────────────────┐
│         Client Browser                   │
│  (HTML, CSS, JavaScript)                 │
└──────────────┬──────────────────────────┘
               │ HTTP/HTTPS
               │
┌──────────────▼──────────────────────────┐
│         Flask Application                │
│  ┌──────────────────────────────────┐   │
│  │  Routes & Controllers            │   │
│  │  - Authentication                │   │
│  │  - Projects API                  │   │
│  │  - Yarns API                     │   │
│  │  - CSV Import/Export             │   │
│  └──────────────────────────────────┘   │
│  ┌──────────────────────────────────┐   │
│  │  Business Logic                  │   │
│  │  - User management               │   │
│  │  - Session handling              │   │
│  │  - Data validation               │   │
│  └──────────────────────────────────┘   │
└──────────────┬──────────────────────────┘
               │ SQL
               │
┌──────────────▼──────────────────────────┐
│         SQLite Database                  │
│  - user_credentials                      │
│  - user_preferences                      │
│  - projects                              │
│  - yarns                                 │
│  - inventory                             │
│  - project_yarns                         │
│  - supplies_to_order                     │
└──────────────────────────────────────────┘
```

---

## 🔧 Technology Stack

### Backend
- **Language:** Python 3.11+
- **Framework:** Flask 2.3.3
- **Database:** SQLite 3
- **Security:** Werkzeug 2.3.7 (password hashing)

### Frontend
- **HTML:** HTML5
- **CSS:** CSS3 with custom properties
- **JavaScript:** Vanilla JS (ES6+)
- **Templates:** Jinja2

### Development
- **Testing:** Pytest
- **Package Management:** pip/conda
- **Version Control:** Git

---

## 🔐 Security Architecture

### Authentication Flow
```
User Login Attempt
    ↓
Retrieve user from database
    ↓
Check password hash (pbkdf2:sha256)
    ↓
Create session (Flask session)
    ↓
Set HTTP-only session cookie
    ↓
User authenticated
```

### Session Management
- **Storage:** Flask server-side sessions
- **Expiration:** 30 days
- **Security:** HTTP-only cookies, SameSite=Lax

### Password Security
- **Algorithm:** PBKDF2-SHA256
- **Salt:** Random per user
- **Iterations:** 600,000
- **Storage:** Never plain text

---

## 📡 API Architecture

### RESTful Principles
- **GET** - Retrieve resources
- **POST** - Create resources
- **PUT** - Update resources
- **DELETE** - Remove resources (future)

### Response Format
```json
{
  "success": true|false,
  "message": "Human-readable message",
  "data": {...},
  "errors": [...]
}
```

### Error Handling
- **400** - Bad request (validation errors)
- **401** - Unauthorized (not logged in)
- **404** - Not found
- **500** - Server error

---

## 🗄️ Data Architecture

### Multi-User Isolation
- All user-specific tables include `user_id`
- Foreign key constraints enforce relationships
- Queries filtered by session `user_id`

### Data Integrity
- **Foreign Keys:** Enabled
- **Transactions:** Auto-commit per request
- **Constraints:** NOT NULL, UNIQUE where applicable

---

## 🔄 Request Lifecycle

```
1. Client sends HTTP request
      ↓
2. Flask receives request
      ↓
3. @app.before_request
   - Check session
   - Set g.user_id
      ↓
4. Route handler executes
   - Validate input
   - Check authorization
   - Query database
   - Process data
      ↓
5. Generate response
   - JSON for API
   - HTML for pages
      ↓
6. Send to client
```

---

## 📦 Deployment Architecture

### Development
```
Local Machine
├── Python venv
├── SQLite file
└── Flask dev server (port 4321)
```

### Production (Future)
```
Server
├── Gunicorn/uWSGI
├── Nginx (reverse proxy)
├── SQLite or PostgreSQL
└── SSL/TLS certificate
```

---

## 🔌 Component Integration

### Flask ↔ SQLite
- Direct connection via `sqlite3` module
- Connection pooling: One per request
- Context manager for cleanup

### Flask ↔ Templates
- Jinja2 template engine
- Auto-escaping enabled (XSS protection)
- Global context via `g` object

### Client ↔ Server
- AJAX for API calls
- Traditional POST for forms
- JSON data exchange

---

## 📊 Scalability Considerations

### Current Limits
- **Concurrent Users:** ~100 (SQLite limit)
- **Database Size:** ~1GB practical
- **File Uploads:** CSV only, <10MB

### Future Scaling
- Migrate to PostgreSQL for >1000 users
- Add Redis for session storage
- Implement CDN for static assets
- Add load balancer for multiple instances

---

## 🛡️ Security Layers

1. **Input Validation** - Client & server side
2. **SQL Injection** - Parameterized queries
3. **XSS Protection** - Template auto-escaping
4. **CSRF Protection** - (Future: Flask-WTF)
5. **Session Security** - HTTP-only, secure cookies
6. **Password Hashing** - PBKDF2-SHA256

---

**Last Updated:** August 1, 2026
