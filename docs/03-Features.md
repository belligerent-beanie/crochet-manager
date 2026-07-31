# ✨ Features

**Last Updated:** August 1, 2026  
**Version:** 1.0.0 MVP

---

## 🎯 Core Features

### 1. User Authentication
- ✅ Username/password signup
- ✅ Secure login with session management
- ✅ Password strength validation (8+ chars, letter + number)
- ✅ Logout functionality
- ⏳ Google OAuth (planned)

### 2. User Preferences
- ✅ Dark mode toggle
- ✅ Persistent preferences across sessions
- ✅ API endpoint for preference updates

### 3. Project Management
- ✅ Create projects with name, description, status
- ✅ View all user projects
- ✅ Unique project slugs (URL-friendly)
- ✅ Status tracking (planning, in-progress, completed, on-hold)
- ✅ CSV bulk import/export
- ⏳ Edit projects (planned)
- ⏳ Delete projects (planned)
- ⏳ Link yarns to projects (planned)

### 4. Yarn Inventory
- ✅ Track 9 yarn attributes:
  - Brand, Name, Color
  - Weight, Fiber content
  - Yardage per skein
  - Dye lot, Quantity, Unit
- ✅ User-specific inventory
- ✅ CSV bulk import/export
- ⏳ Edit yarns (planned)
- ⏳ Delete yarns (planned)
- ⏳ Search & filter (planned)

### 5. CSV Bulk Operations
- ✅ Download templates with instructions
- ✅ Import yarns from CSV
- ✅ Import projects from CSV
- ✅ Export data to CSV
- ✅ Error handling with partial imports
- ✅ Support for comment rows (#-prefixed)

### 6. Database Schema Viewer
- ✅ View all databases
- ✅ List tables per database
- ✅ View table schema details
- ✅ Public access (no login required)

---

## 📊 Feature Matrix

| Feature | User | Admin | Guest |
|---------|------|-------|-------|
| View Home Page | ✅ | ✅ | ✅ |
| Sign Up | ✅ | ✅ | ✅ |
| Login | ✅ | ✅ | ✅ |
| View Schemas | ✅ | ✅ | ✅ |
| Create Projects | ✅ | ✅ | ❌ |
| Create Yarns | ✅ | ✅ | ❌ |
| CSV Import/Export | ✅ | ✅ | ❌ |
| Dark Mode | ✅ | ✅ | ✅ |

---

## 🎨 User Interface Features

### Navigation
- Clean top navigation bar
- Active page highlighting
- User greeting when logged in
- Logout button

### Visual Design
- Purple gradient background
- Dark mode support
- Responsive layout
- Card-based design
- Smooth animations

### Forms
- Client-side validation
- Error message display
- AJAX submission (no page reload)
- Loading states

---

## 🔐 Security Features

- ✅ Password hashing (PBKDF2-SHA256)
- ✅ SQL injection protection
- ✅ XSS protection (template escaping)
- ✅ Session management
- ✅ Multi-user data isolation
- ✅ Input validation

---

**Last Updated:** August 1, 2026
