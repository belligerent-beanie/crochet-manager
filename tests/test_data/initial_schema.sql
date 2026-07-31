-- Minimal schema for tests
CREATE TABLE user_credentials (
  user_id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT NOT NULL UNIQUE,
  password TEXT NOT NULL
);

CREATE TABLE user_preferences (
  user_id INTEGER PRIMARY KEY,
  dark_mode INTEGER NOT NULL DEFAULT 0,
  FOREIGN KEY (user_id) REFERENCES user_credentials(user_id)
);

CREATE TABLE yarns (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  color TEXT,
  weight_class TEXT,
  fiber_content TEXT,
  yardage_per_skein REAL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  created_by INTEGER,
  FOREIGN KEY (created_by) REFERENCES user_credentials(user_id)
);

CREATE TABLE projects (
  user_id INTEGER NOT NULL,
  project_id INTEGER NOT NULL,
  name TEXT NOT NULL,
  project_slug TEXT NOT NULL,
  slug_is_id INTEGER NOT NULL DEFAULT 0,
  description TEXT,
  status TEXT DEFAULT 'Sketching/Designing',
  image BLOB,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  completed_at TIMESTAMP,
  PRIMARY KEY (user_id, project_id),
  FOREIGN KEY (user_id) REFERENCES user_credentials(user_id)
);

CREATE TABLE inventory (
  user_id INTEGER NOT NULL,
  yarn_id INTEGER NOT NULL,
  dye_lot TEXT DEFAULT 'unknown',
  display_name TEXT NOT NULL,
  quantity REAL NOT NULL,
  quantity_unit TEXT NOT NULL,
  cost_per_unit REAL,
  purchase_date TEXT,
  notes TEXT,
  last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES user_credentials(user_id),
  FOREIGN KEY (yarn_id) REFERENCES yarns(id)
);

CREATE TABLE project_yarns (
  user_id INTEGER NOT NULL,
  project_id INTEGER NOT NULL,
  yarn_id INTEGER NOT NULL,
  quantity_needed REAL,
  quantity_used REAL DEFAULT 0,
  FOREIGN KEY (user_id) REFERENCES user_credentials(user_id),
  FOREIGN KEY (project_id) REFERENCES projects(project_id),
  FOREIGN KEY (yarn_id) REFERENCES yarns(id)
);
