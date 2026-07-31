# 🧶 Yarn Manager - Project Documentation

**Last Updated:** December 2024  
**Project Status:** 🟡 In Active Development (Phase 1 - MVP)

---

## 📋 Project Overview

Yarn Manager is a web-based application designed to help knitters and crocheters manage their yarn inventory, track projects, and organize supplies. The application supports multi-user accounts with personalized preferences and project management.

**Live Server:** http://localhost:4321

---

## ✅ Completed Features

### 1. User Authentication & Management ✅
- **Local Authentication**
  - Username/password signup and login
  - Password hashing with werkzeug security
  - Form validation on both client and server
  - Persistent sessions (30-day expiration)
  
- **User Preferences**
  - Dark mode toggle stored in database
  - Automatic preference restoration on login
  - Real-time sync between client and server
  
- **Multi-User Support**
  - User ID isolation for all data
  - Per-user projects and yarn inventory
  - User-specific dark mode preferences

### 2. Database Architecture ✅
- **Unified Database** (`unified_database.db`)
  - Single SQLite database for all user and project data
  - Foreign key constraints enabled
  - Composite primary keys for multi-user data isolation
  
- **Core Tables**
  - `user_credentials` - User login information
  - `user_preferences` - User settings (dark mode)
  - `yarns` - Global and user-created yarn catalog
  - `inventory` - Per-user yarn inventory with dye lot tracking
  - `projects` - Per-user project management
  - `project_yarns` - Project-yarn associations
  - `supplies_to_order` - Supply tracking (schema ready, UI pending)

### 3. Web Interface ✅
- **Responsive Design**
  - Dark mode support with persistent preferences
  - Mobile-friendly layout
  - Smooth theme transitions
  
- **Navigation**
  - Home page with feature cards
  - Schemas viewer for database inspection
  - Projects page (user-specific)
  - Yarns page (user-specific + global)
  - User authentication pages (login/signup)
  
- **User Session Display**
  - "Hey {username}!" greeting for logged-in users
  - Logout button in navbar
  - Login/Sign Up button for guests

### 4. API Endpoints ✅
- **Authentication**
  - `POST /api/signup` - Create new user account
  - `POST /api/login` - Authenticate user
  - `GET /logout` - Clear user session
  
- **User Management**
  - `PUT /api/user/preferences` - Update dark mode preference
  
- **Data Management**
  - `POST /api/yarns` - Create new yarn
  - `POST /api/projects` - Create new project
  - `GET /api/databases` - List available databases
  - `GET /api/tables/<db_name>` - Get tables for database
  - `GET /api/schema/<db_name>/<table_name>` - Get table schema

### 5. Create Forms ✅
- **Create Yarn Modal**
  - All yarn fields with proper input types
  - Weight and length unit selectors
  - Scrollable modal for large forms
  
- **Add Project Modal**
  - Project name, description, status
  - Status dropdown with all valid options
  - Smooth animations

---

## 🚧 In Progress / Pending Features

### Phase 1 (MVP) - Current
- [ ] Supplies to order management UI
- [ ] Edit/Delete functionality for yarns and projects
- [ ] Inventory management interface
- [ ] Link yarns to projects

### Phase 2 - Next
- [ ] Progress tracking for projects
- [ ] Accessibility improvements (high contrast, text-to-speech, adjustable fonts)
- [ ] Stitch dictionary
- [ ] Pattern instruction viewer
- [ ] Photo upload for progress tracking

### Phase 3 - Future
- [ ] Google OAuth 2.0 integration
- [ ] Email verification on signup
- [ ] PDF/text pattern import with AI parsing
- [ ] Pattern search and filtering
- [ ] Community features (rate, review, share patterns)

### Phase 4 - Long Term
- [ ] iPad optimization and cell-based drawing interface
- [ ] Mobile app (React Native or Flutter)
- [ ] Advanced AI pattern generation
- [ ] Analytics and insights dashboard
- [ ] Integration with external platforms (Ravelry API)

---

## 📁 Project Structure

```
c:\Users\ADMIN\Documents\Madhu Site\
├── app.py                           # Flask application & API endpoints
├── create_database.py               # Database initialization script
├── unified_database.db              # Main SQLite database
├── database.dbml                    # Database schema documentation
├── user_data.dbml                   # (Deprecated - kept for reference)
├── TBD.md                           # Feature roadmap & planning
├── Copilot Guardrails.md           # Development guidelines
├── README.md                        # This file
│
├── templates/
│   ├── base.html                    # Base template with navbar & theme
│   ├── home.html                    # Home page with feature cards
│   ├── auth.html                    # Login/signup pages
│   ├── schemas.html                 # Database schema viewer
│   ├── projects.html                # Projects page
│   └── yarns.html                   # Yarns page
│
├── requirements.txt                 # Python dependencies
└── [Other files...]
```

---

## 🛠️ Technology Stack

**Backend:**
- Flask (Python web framework)
- SQLite (Database)
- werkzeug (Password hashing)

**Frontend:**
- HTML5 / CSS3 / JavaScript (Vanilla)
- Dark mode support with localStorage + server sync

**Development:**
- Python 3.x
- Flask-based REST API

---

## 🚀 Getting Started

### Prerequisites
- Python 3.x
- pip (Python package manager)

### Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create the database:**
   ```bash
   python create_database.py
   ```

3. **Run the application:**
   ```bash
   python app.py
   ```

4. **Access the application:**
   Open your browser and navigate to `http://localhost:4321`

### First Time Setup
1. Sign up with a new account at `/auth`
2. Set your dark mode preference during signup
3. Create a project or add yarn to your inventory
4. Explore the database schemas page

---

## 📊 Database Schema

### User Tables
- `user_credentials` - Stores username and hashed password
- `user_preferences` - Stores user settings (dark_mode: 0/1)

### Content Tables
- `yarns` - Global and user-created yarn catalog
- `inventory` - User's yarn collection with dye lot tracking
- `projects` - User's crochet/knitting projects
- `project_yarns` - Links between projects and yarns
- `supplies_to_order` - Supply lists and tracking

**All user-specific tables are isolated using `user_id` for multi-user support.**

---

## 🔐 Security Notes

- Passwords are hashed using werkzeug's `generate_password_hash`
- Sessions are HTTP-only and SameSite restricted
- Foreign key constraints enforced in SQLite
- User data is isolated by user_id
- All user inputs are parameterized in SQL queries

---

## 📝 Development Guidelines

See `Copilot Guardrails.md` for:
- Database assumptions and requirements
- Schema synchronization rules
- SQLite-specific considerations

See `TBD.md` for:
- Detailed feature specifications
- Implementation roadmap
- Priority planning

---

## 🐛 Known Issues & Limitations

1. **Supplies to Order** - Schema exists but UI not yet implemented
2. **Edit/Delete** - Cannot modify or delete created items yet
3. **Global Yarns** - Only viewable, cannot create without `created_by` field
4. **Google Auth** - Not yet implemented
5. **Pattern Import** - AI-based PDF/text parsing not yet available

---

## 📈 Progress Metrics

**Completed:**
- ✅ User authentication system
- ✅ Database schema design
- ✅ Dark mode implementation
- ✅ Create forms for projects and yarns
- ✅ Multi-user data isolation
- ✅ Database schema viewer

**In Progress:**
- 🟡 Edit/Delete functionality
- 🟡 Supplies management

**Not Started:**
- ⭕ Google OAuth
- ⭕ Pattern importing
- ⭕ Mobile app
- ⭕ Advanced features (AI generation, analytics)

---

## 🤝 Contributing

When making changes:
1. Update `database.dbml` if schema changes
2. Update `TBD.md` if adding features
3. Keep `Copilot Guardrails.md` in sync
4. Test multi-user scenarios

---

## 📞 Support & Questions

For questions about the project structure or implementation details, refer to:
- `TBD.md` - Feature specifications and roadmap
- `database.dbml` - Current database schema
- `Copilot Guardrails.md` - Development standards

---

## 📜 License

This project is under development. License to be determined.

---

**Last Updated:** December 2024  
**Next Review:** After Phase 1 Completion
