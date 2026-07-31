# 📁 File Architecture

**Last Updated:** August 1, 2026

---

## 📂 Project Structure

```
crochet-manager/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── pytest.ini                  # Pytest configuration
├── run_tests.sh               # Test runner script
├── unified_database.db        # SQLite database (production)
├── test_unified.db           # SQLite database (testing)
├── unified_database.dbml     # Database schema documentation
│
├── docs/                      # 📚 Documentation
│   ├── 00-Manifest.md
│   ├── 01-File-Architecture.md (this file)
│   ├── 02-System-Architecture.md
│   ├── 03-Features.md
│   ├── 04-Glossary.md
│   ├── 05-Data-Model.md
│   ├── 06-API-Reference.md
│   ├── 07-Business-Rules.md
│   ├── 08-Roadmap.md
│   ├── 09-Decision-Log.md
│   ├── 10-Known-Issues.md
│   ├── 11-Testing.md
│   ├── 12-Deployment.md
│   └── CHANGELOG.md
│
├── static/                    # 🎨 Static assets
│   ├── css/
│   │   └── project.css       # Main stylesheet
│   ├── js/
│   │   └── (future)
│   └── images/
│       └── (future)
│
├── templates/                 # 🖼️ HTML templates (Jinja2)
│   ├── base.html             # Base template with navbar
│   ├── home.html             # Landing page
│   ├── auth.html             # Login/Signup page
│   ├── projects.html         # Projects management
│   ├── yarns.html            # Yarn inventory
│   └── schemas.html          # Database schema viewer
│
├── tests/                     # 🧪 Test suite
│   ├── __init__.py
│   ├── test_api.py           # API endpoint tests
│   ├── test_auth.py          # Authentication tests
│   └── conftest.py           # Pytest fixtures
│
└── scripts/                   # 🔧 Utility scripts
    ├── create_database.py    # Database initialization
    └── seed_data.py          # (future) Sample data seeder
```

---

## 📄 Core Files

### `app.py` (750+ lines)

**Purpose:** Main Flask application server

**Key Components:**
- Database connection management
- Route definitions (22 endpoints)
- Authentication logic
- Session management
- API handlers
- CSV import/export

**Dependencies:**
```python
Flask, sqlite3, werkzeug, csv, datetime, re, unidecode
```

**Key Functions:**
- `get_db_connection()` - Database connection
- `get_user_by_username()` - User retrieval
- `get_user_preferences()` - Preferences retrieval
- Route handlers for all endpoints

---

### `requirements.txt`

**Purpose:** Python package dependencies

**Contents:**
```
Flask==2.3.3
Werkzeug==2.3.7
unidecode==1.4.0
```

---

### `unified_database.db`

**Purpose:** Production SQLite database

**Size:** ~60KB  
**Tables:** 7  
**Relationships:** Foreign keys enabled

**Tables:**
- `user_credentials` - User authentication
- `user_preferences` - User settings
- `projects` - User projects
- `yarns` - Yarn inventory
- `inventory` - (future use)
- `project_yarns` - Project-yarn associations
- `supplies_to_order` - Supply tracking

---

## 🎨 Static Assets

### `/static/css/project.css`

**Purpose:** Main application stylesheet

**Features:**
- Dark mode support
- Responsive design
- Custom CSS variables
- Gradient backgrounds
- Card layouts
- Form styling

---

## 🖼️ Templates

### `base.html`

**Purpose:** Base template for all pages

**Features:**
- Navigation bar
- User session display
- Dark mode toggle
- Common styles
- JavaScript includes

**Blocks:**
- `{% block title %}` - Page title
- `{% block content %}` - Main content
- `{% block scripts %}` - Page-specific JS

---

### `auth.html`

**Purpose:** Login and signup forms

**Features:**
- Tabbed interface (Login/Signup)
- Form validation
- Error message display
- Dark mode preference setting
- AJAX form submission

---

### `projects.html`

**Purpose:** Project management interface

**Features:**
- Project list display
- Create project modal
- Empty state messaging
- CSV import/export buttons (future)

---

### `yarns.html`

**Purpose:** Yarn inventory management

**Features:**
- Yarn catalog display
- Create yarn modal
- Filter/search (future)
- CSV import/export (future)

---

### `schemas.html`

**Purpose:** Database schema viewer

**Features:**
- Database selector
- Table list
- Schema details
- SQL field information

---

## 🧪 Tests Directory

### Structure
```
tests/
├── __init__.py          # Package initialization
├── conftest.py          # Pytest fixtures & config
├── test_api.py          # API endpoint tests
└── test_auth.py         # Authentication tests
```

### Test Coverage
- Authentication flows
- API endpoints
- Data validation
- Multi-user isolation
- CSV import/export

---

## 📊 Database Files

### `unified_database.db`
- **Type:** SQLite3
- **Purpose:** Production data
- **Location:** Project root
- **Backup:** Manual/scripted

### `test_unified.db`
- **Type:** SQLite3
- **Purpose:** Test data
- **Location:** Project root
- **Reset:** Before each test run

### `unified_database.dbml`
- **Type:** DBML (Database Markup Language)
- **Purpose:** Schema documentation
- **Use:** Generate diagrams, documentation

---

## 🔧 Configuration Files

### `pytest.ini`

**Purpose:** Pytest configuration

**Settings:**
```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
```

### `run_tests.sh`

**Purpose:** Test execution script

**Usage:**
```bash
./run_tests.sh
```

---

## 📝 Documentation Files

See `00-Manifest.md` for full documentation structure.

All documentation files follow consistent format:
- Markdown with emoji headers
- Tables for structured data
- Code examples with syntax highlighting
- Cross-references between docs

---

## 🗂️ Directory Purpose Summary

| Directory | Purpose | Git Tracked | Generated |
|-----------|---------|-------------|-----------|
| `/` | Root application files | ✅ | - |
| `/docs/` | Documentation | ✅ | - |
| `/static/` | CSS, JS, images | ✅ | - |
| `/templates/` | HTML templates | ✅ | - |
| `/tests/` | Test suite | ✅ | - |
| `/scripts/` | Utility scripts | ✅ | - |
| `/__pycache__/` | Python bytecode | ❌ | ✅ |

---

## 🚫 Ignored Files (`.gitignore`)

```
__pycache__/
*.pyc
*.pyo
*.db-journal
.env
.venv/
venv/
*.log
.DS_Store
.pytest_cache/
```

---

## 📏 File Conventions

### Naming
- **Python:** `snake_case.py`
- **Templates:** `lowercase.html`
- **CSS:** `kebab-case.css`
- **Docs:** `NN-Title-Case.md`

### Organization
- One main application file (`app.py`)
- Templates mirror routes
- Tests mirror application structure
- Documentation numbered for order

---

## 🔄 File Lifecycle

### Development Flow
1. Edit `app.py` for new features
2. Create/update templates
3. Add tests in `/tests/`
4. Update documentation
5. Run tests before commit

### Deployment Flow
1. Review `requirements.txt`
2. Check `unified_database.db` schema
3. Verify all templates exist
4. Test static asset loading
5. Follow `12-Deployment.md`

---

## 📊 File Statistics

| Type | Count | Total Lines |
|------|-------|-------------|
| Python | 5+ | ~1000 |
| HTML | 5 | ~800 |
| CSS | 1 | ~300 |
| Markdown | 14 | ~2500 |
| **Total** | **25+** | **~4600** |

---

## 🎯 Key Paths Reference

```python
# Database
DB_PATH = "unified_database.db"

# Templates
TEMPLATES_DIR = "templates/"

# Static files
STATIC_DIR = "static/"
CSS_PATH = "static/css/project.css"

# Configuration
REQUIREMENTS = "requirements.txt"
PYTEST_CONFIG = "pytest.ini"
```

---

## 📝 Notes

- All Python files use UTF-8 encoding
- Database uses SQLite3 (file-based)
- Templates use Jinja2 syntax
- CSS uses CSS3 with custom properties
- Documentation uses GitHub-flavored Markdown

---

**Last Updated:** August 1, 2026  
**Next Review:** September 1, 2026
