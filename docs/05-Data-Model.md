# 🗄️ Data Model

**Last Updated:** August 1, 2026

---

## 📊 Database Schema

### Overview
- **Database:** SQLite 3
- **Total Tables:** 7
- **Foreign Keys:** Enabled
- **File:** `unified_database.db`

---

## 📋 Tables

### 1. user_credentials

**Purpose:** Store user authentication data

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| user_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique user identifier |
| username | TEXT | NOT NULL, UNIQUE | Login username |
| password | TEXT | NOT NULL | Hashed password (PBKDF2-SHA256) |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Account creation time |

**Indexes:**
- PRIMARY KEY on `user_id`
- UNIQUE on `username`

---

### 2. user_preferences

**Purpose:** Store user settings

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| user_id | INTEGER | PRIMARY KEY, FOREIGN KEY | References user_credentials(user_id) |
| dark_mode | INTEGER | DEFAULT 0 | Dark mode enabled (0=off, 1=on) |

**Relationships:**
- `user_id` → `user_credentials.user_id` (1:1)

---

### 3. projects

**Purpose:** Store user crochet/knit projects

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| user_id | INTEGER | PRIMARY KEY (composite), NOT NULL | Owner user ID |
| project_id | INTEGER | PRIMARY KEY (composite), NOT NULL | Project number (per user) |
| name | TEXT | NOT NULL | Project name |
| description | TEXT | | Project details |
| status | TEXT | DEFAULT 'Sketching/Designing' | Current status |
| image | BLOB | | Project image (future) |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Creation time |
| completed_at | TIMESTAMP | | Completion time |
| project_slug | TEXT | UNIQUE per user | URL-friendly name |

**Composite Primary Key:** `(user_id, project_id)`

**Indexes:**
- UNIQUE on `(user_id, project_slug)`

**Relationships:**
- `user_id` → `user_credentials.user_id`

**Valid Status Values:**
- `planning`
- `in-progress`
- `completed`
- `on-hold`

---

### 4. yarns

**Purpose:** Store yarn inventory

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique yarn ID |
| brand | TEXT | | Manufacturer name |
| yarn_name | TEXT | | Product name |
| color | TEXT | | Color name/code |
| weight_class | TEXT | | Yarn weight (worsted, dk, etc) |
| fiber_content | TEXT | | Fiber composition |
| yardage_per_skein | REAL | | Yards/meters per unit |
| dye_lot | TEXT | | Dye lot number |
| quantity | REAL | | Amount owned |
| unit | TEXT | | Units (skeins, balls, etc) |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Add date |
| created_by | INTEGER | FOREIGN KEY | References user_credentials(user_id) |

**Relationships:**
- `created_by` → `user_credentials.user_id`

**Yarn Weights:**
- lace (0)
- fingering (1)
- sport (2)
- dk (3)
- worsted (4)
- bulky (5)
- super bulky (6)

---

### 5. inventory

**Purpose:** Future use - detailed yarn inventory tracking

*(Schema to be defined)*

---

### 6. project_yarns

**Purpose:** Link projects to yarns used

*(Schema to be defined - future feature)*

---

### 7. supplies_to_order

**Purpose:** Track supplies needed for purchase

*(Schema to be defined - future feature)*

---

## 🔗 Relationships

```
user_credentials (1) ──── (1) user_preferences
      │
      │ (1) ──── (many) projects
      │
      └ (1) ──── (many) yarns
```

---

## 📏 Constraints & Rules

### Foreign Keys
- **Enabled:** YES
- **Cascade:** ON DELETE CASCADE (future consideration)
- **Enforcement:** Automatic

### Unique Constraints
- `user_credentials.username`
- `projects(user_id, project_slug)`

### Data Isolation
- All user-specific queries filtered by `user_id`
- Session `user_id` used for data access control

---

## 💾 Sample Data

### Example User
```sql
INSERT INTO user_credentials (username, password)
VALUES ('testuser', 'pbkdf2:sha256:600000$abc...');
```

### Example Project
```sql
INSERT INTO projects (user_id, project_id, name, description, status, project_slug)
VALUES (1, 1, 'Winter Scarf', 'Chunky scarf for cold days', 'planning', 'winter-scarf');
```

### Example Yarn
```sql
INSERT INTO yarns (brand, yarn_name, color, weight_class, fiber_content, 
                   yardage_per_skein, dye_lot, quantity, unit, created_by)
VALUES ('Lion Brand', 'Wool-Ease', 'Navy', 'worsted', '80% Acrylic 20% Wool',
        197, 'A12345', 5, 'skeins', 1);
```

---

**Last Updated:** August 1, 2026
