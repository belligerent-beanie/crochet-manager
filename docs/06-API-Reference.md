# 🔌 API Reference

**Last Updated:** August 1, 2026  
**Base URL:** `http://localhost:4321`  
**Version:** 1.0.0

---

## 📋 Endpoints Summary

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/` | GET | No | Home page |
| `/auth` | GET | No | Login/signup page |
| `/projects` | GET | Yes | Projects management page |
| `/yarns` | GET | Yes | Yarns inventory page |
| `/schemas` | GET | No | Database schema viewer |
| `/logout` | GET | Yes | Clear session and logout |
| `/api/signup` | POST | No | Create new user account |
| `/api/login` | POST | No | Authenticate user |
| `/api/user/preferences` | PUT | Yes | Update user preferences |
| `/api/projects` | POST | Yes | Create new project |
| `/api/projects/import` | POST | Yes | Bulk import projects from CSV |
| `/api/projects/export` | GET | Yes | Export projects to CSV |
| `/api/projects/template/download` | GET | No | Download CSV template |
| `/api/yarns` | POST | Yes | Create new yarn |
| `/api/yarns/import` | POST | Yes | Bulk import yarns from CSV |
| `/api/yarns/export` | GET | Yes | Export yarns to CSV |
| `/api/yarns/template/download` | GET | No | Download CSV template |
| `/api/databases` | GET | No | List all databases |
| `/api/tables/<db_name>` | GET | No | List tables in database |
| `/api/schema/<db_name>/<table>` | GET | No | Get table schema |

---

## 🔐 Authentication

### POST `/api/signup`

Create a new user account.

**Request:**
```json
{
  "username": "string",
  "password": "string",
  "confirm_password": "string",
  "dark_mode": 0 | 1
}
```

**Validation:**
- Username required
- Password min 8 characters
- Password must contain letter + number
- Passwords must match

**Response (201):**
```json
{
  "success": true,
  "message": "Account created successfully"
}
```

**Errors:**
- `400` - Validation failed
- `400` - Username already exists

---

### POST `/api/login`

Authenticate user and create session.

**Request:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Logged in successfully",
  "dark_mode": 0 | 1
}
```

**Errors:**
- `400` - Missing fields
- `401` - Invalid credentials

---

### GET `/logout`

Clear user session and redirect to home.

**Response:** 302 Redirect to `/`

---

## 👤 User Preferences

### PUT `/api/user/preferences`

Update user preferences (dark mode).

**Auth:** Required

**Request:**
```json
{
  "dark_mode": 0 | 1
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Preferences updated successfully",
  "dark_mode": 1
}
```

**Errors:**
- `401` - Not authenticated
- `400` - Invalid dark_mode value

---

## 📋 Projects

### POST `/api/projects`

Create a new project.

**Auth:** Required

**Request:**
```json
{
  "name": "string",
  "description": "string",
  "status": "planning" | "in-progress" | "completed" | "on-hold"
}
```

**Response (201):**
```json
{
  "success": true,
  "message": "Project created successfully",
  "project_slug": "winter-scarf"
}
```

**Errors:**
- `401` - Not authenticated
- `400` - Validation failed

---

### POST `/api/projects/import`

Bulk import projects from CSV file.

**Auth:** Required  
**Content-Type:** `multipart/form-data`

**Request:**
```
file: CSV file
```

**CSV Format:**
```csv
name,description,status
Winter Scarf,A warm chunky scarf,planning
```

**Response (201):**
```json
{
  "success": true,
  "imported": 4,
  "message": "Successfully imported 4 projects"
}
```

**With Errors (200):**
```json
{
  "success": true,
  "imported": 3,
  "errors": ["Row 5: Project name is required"],
  "message": "Imported 3 projects with 1 errors"
}
```

---

### GET `/api/projects/export`

Export all user projects to CSV.

**Auth:** Required

**Response:** CSV file download
```csv
name,description,status,created_at
Winter Scarf,Warm scarf,planning,2026-08-01 12:00:00
```

---

### GET `/api/projects/template/download`

Download CSV template for projects.

**Auth:** Not required

**Response:** CSV template file with instructions

---

## 🧶 Yarns

### POST `/api/yarns`

Create a new yarn entry.

**Auth:** Required

**Request:**
```json
{
  "brand": "string",
  "name": "string",
  "color": "string",
  "weight": "string",
  "fiber": "string",
  "yardage_per_skein": number,
  "dye_lot": "string",
  "quantity": number,
  "unit": "string"
}
```

**Response (201):**
```json
{
  "success": true,
  "message": "Yarn created successfully"
}
```

---

### POST `/api/yarns/import`

Bulk import yarns from CSV.

**Auth:** Required  
**Content-Type:** `multipart/form-data`

**CSV Format:**
```csv
brand,name,color,weight,fiber,yardage_per_skein,dye_lot,quantity,unit
Lion Brand,Wool-Ease,Navy,worsted,80% Acrylic 20% Wool,197,A12345,5,skeins
```

**Response (201):**
```json
{
  "success": true,
  "imported": 10,
  "message": "Successfully imported 10 yarns"
}
```

---

### GET `/api/yarns/export`

Export all user yarns to CSV.

**Auth:** Required

**Response:** CSV file download

---

### GET `/api/yarns/template/download`

Download CSV template for yarns.

**Auth:** Not required

**Response:** CSV template file with instructions and field descriptions

---

## 🗄️ Database Schema Viewer

### GET `/api/databases`

List all available databases.

**Response (200):**
```json
["unified_database", "test_unified"]
```

---

### GET `/api/tables/<db_name>`

List all tables in a database.

**Parameters:**
- `db_name` - Database name (without .db extension)

**Response (200):**
```json
["user_credentials", "projects", "yarns", ...]
```

**Errors:**
- `404` - Database not found

---

### GET `/api/schema/<db_name>/<table_name>`

Get schema details for a table.

**Response (200):**
```json
{
  "columns": [
    {"name": "user_id", "type": "INTEGER", "notnull": 1, "pk": 1},
    {"name": "username", "type": "TEXT", "notnull": 1, "pk": 0}
  ]
}
```

**Errors:**
- `404` - Table not found

---

## 📊 Response Codes

| Code | Meaning | Usage |
|------|---------|-------|
| 200 | OK | Successful GET/PUT |
| 201 | Created | Successful POST |
| 302 | Redirect | After login/logout |
| 400 | Bad Request | Validation errors |
| 401 | Unauthorized | Not logged in |
| 404 | Not Found | Resource doesn't exist |
| 500 | Server Error | Unexpected error |

---

## 🔒 Authentication Headers

All authenticated endpoints require a valid session cookie.

**Cookie:** `session=<session-token>`

Set automatically by `/api/login` endpoint.

---

**Last Updated:** August 1, 2026
