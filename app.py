import os
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, g, send_file, Response
import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import timedelta, datetime
import re
from urllib.parse import quote, unquote
from unidecode import unidecode
import base64
import csv
from io import StringIO, BytesIO

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'  # Change this to a secure random key

# Configure session to persist
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)
app.config['SESSION_COOKIE_SECURE'] = False  # Set to True if using HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

# DB path selection: support overriding with TEST_DB_PATH env var or using test DB via USE_TEST_DB
DEFAULT_DB = Path(__file__).parent / "unified_database.db"
TEST_DB = Path(__file__).parent / "test_unified.db"
_db_path_env = os.environ.get('TEST_DB_PATH')
if _db_path_env:
    DB_PATH = Path(_db_path_env)
elif os.environ.get('USE_TEST_DB'):
    DB_PATH = TEST_DB
else:
    DB_PATH = DEFAULT_DB

def get_db_connection():
    """Get database connection with foreign keys enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def get_user_by_username(username):
    """Get user from database by username."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM user_credentials WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None
    except Exception as e:
        print(f"Error getting user: {e}")
        return None

def get_user_preferences(user_id):
    """Get user preferences from database."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM user_preferences WHERE user_id = ?", (user_id,))
        prefs = cursor.fetchone()
        conn.close()
        return dict(prefs) if prefs else None
    except Exception as e:
        print(f"Error getting preferences: {e}")
        return None

def get_all_databases():
    """Get list of all available databases."""
    db_dir = Path(__file__).parent
    databases = []
    for db_file in db_dir.glob("*.db"):
        db_name = db_file.stem
        if db_name and not db_name.startswith('.'):
            try:
                conn = sqlite3.connect(db_file)
                conn.close()
                databases.append(db_name)
            except sqlite3.DatabaseError:
                pass
    return sorted(databases)

def get_tables_for_database(db_name):
    """Get list of tables for a specific database."""
    db_path = Path(__file__).parent / f"{db_name}.db"
    if not db_path.exists():
        return []
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall()]
        conn.close()
        return tables
    except Exception as e:
        print(f"Error getting tables: {e}")
        return []

def get_table_schema_from_db(db_name, table_name):
    """Get schema information for a specific table from a specific database."""
    db_path = Path(__file__).parent / f"{db_name}.db"
    if not db_path.exists():
        return []
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(f"PRAGMA table_info({table_name})")
        schema = cursor.fetchall()
        conn.close()
        
        columns = []
        for row in schema:
            columns.append({
                'name': row[1],
                'type': row[2],
                'notnull': row[3],
                'pk': row[5]
            })
        return columns
    except Exception as e:
        print(f"Error getting schema: {e}")
        return []

def slugify(value: str) -> str:
    # Transliterate to Latin script first
    try:
        value = unidecode(value)
    except Exception:
        pass
    # Simple slugify: lowercase, replace spaces with hyphens, remove invalid chars
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9\-\s]", "", value)
    value = re.sub(r"[\s_]+", "-", value)
    value = re.sub(r"-+", "-", value)
    return value

def is_valid_slug(value: str) -> bool:
    return bool(re.match(r'^[a-z0-9\-]+$', value))

@app.route('/')
def index():
    return render_template('home.html')

@app.route('/schemas')
def schemas():
    databases = get_all_databases()
    return render_template('schemas.html', databases=databases)

@app.route('/projects')
def projects():
    if 'user_id' not in session:
        return redirect(url_for('auth'))
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM projects WHERE user_id = ?
            ORDER BY created_at DESC
        """, (session['user_id'],))
        rows = cursor.fetchall()
        data = []
        for row in rows:
            proj = dict(row)
            # Format timestamps to 'DD Month YY'
            try:
                if proj.get('created_at'):
                    dt = datetime.strptime(proj['created_at'], '%Y-%m-%d %H:%M:%S')
                    proj['created_at'] = dt.strftime('%d %B %y')
            except Exception:
                pass
            try:
                if proj.get('completed_at'):
                    dt = datetime.strptime(proj['completed_at'], '%Y-%m-%d %H:%M:%S')
                    proj['completed_at'] = dt.strftime('%d %B %y')
            except Exception:
                pass
            data.append(proj)
        conn.close()
        return render_template('projects.html', projects=data, username=session.get('username'))
    except Exception as e:
        print(f"Error fetching projects: {e}")
        return render_template('projects.html', projects=[], username=session.get('username'))

@app.route('/yarns')
def yarns():
    if 'user_id' not in session:
        return redirect(url_for('auth'))
    
    try:
        conn = get_db_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT DISTINCT y.* FROM yarns y
            LEFT JOIN inventory i ON y.id = i.yarn_id
            WHERE y.created_by IS NULL OR y.created_by = ? OR i.user_id = ?
            ORDER BY y.created_at DESC
        """, (session['user_id'], session['user_id']))
        data = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return render_template('yarns.html', yarns=data)
    except Exception as e:
        print(f"Error fetching yarns: {e}")
        return render_template('yarns.html', yarns=[])

@app.route('/api/schema/<db_name>/<table_name>')
def api_schema_from_db(db_name, table_name):
    """API endpoint to get table schema from a specific database."""
    schema = get_table_schema_from_db(db_name, table_name)
    if not schema:
        return jsonify({'error': 'Table not found'}), 404
    return jsonify(schema)

@app.route('/api/databases')
def api_databases():
    """API endpoint to get list of databases."""
    databases = get_all_databases()
    return jsonify(databases)

@app.route('/api/tables/<db_name>')
def api_tables(db_name):
    """API endpoint to get tables for a specific database."""
    tables = get_tables_for_database(db_name)
    if not tables:
        return jsonify({'error': 'Database not found'}), 404
    return jsonify(tables)

@app.route('/auth')
def auth():
    """Show login/signup page."""
    if 'user_id' in session:
        return redirect(url_for('index'))
    return render_template('auth.html')

@app.route('/api/signup', methods=['POST'])
def signup():
    """API endpoint for user signup."""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        confirm_password = data.get('confirm_password')
        dark_mode = data.get('dark_mode', 0)
        
        # Validation
        if not username or not password or not confirm_password:
            return jsonify({'error': 'All fields are required'}), 400

        if password != confirm_password:
            return jsonify({'error': 'Passwords do not match'}), 400

        # Password strength validation
        if len(password) < 8:
            return jsonify({'error': 'Password must be at least 8 characters'}), 400

        # Check for at least one letter and one number
        has_letter = any(c.isalpha() for c in password)
        has_number = any(c.isdigit() for c in password)

        if not has_letter or not has_number:
            return jsonify({'error': 'Password must contain at least one letter and one number'}), 400
        
        # Check if user already exists
        existing_user = get_user_by_username(username)
        if existing_user:
            return jsonify({'error': 'Username already exists'}), 400
        
        # Create user
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Insert credentials
            password_hash = generate_password_hash(password)
            cursor.execute("""
                INSERT INTO user_credentials (username, password)
                VALUES (?, ?)
            """, (username, password_hash))
            
            user_id = cursor.lastrowid
            
            # Insert preferences
            cursor.execute("""
                INSERT INTO user_preferences (user_id, dark_mode)
                VALUES (?, ?)
            """, (user_id, dark_mode))
            
            conn.commit()
            conn.close()
            
            # Log user in
            session.permanent = True
            session['user_id'] = user_id
            session['username'] = username
            session['dark_mode'] = dark_mode
            
            return jsonify({'success': True, 'message': 'Account created successfully'}), 201
        except Exception as e:
            return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/login', methods=['POST'])
def login():
    """API endpoint for user login."""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        # Validation
        if not username or not password:
            return jsonify({'error': 'Username and password are required'}), 400
        
        # Get user
        user = get_user_by_username(username)
        if not user or not check_password_hash(user['password'], password):
            return jsonify({'error': 'Invalid username or password'}), 401
        
        # Get user preferences
        prefs = get_user_preferences(user['user_id'])
        
        # Log user in
        session.permanent = True
        session['user_id'] = user['user_id']
        session['username'] = user['username']
        session['dark_mode'] = prefs['dark_mode'] if prefs else 0
        
        return jsonify({
            'success': True, 
            'message': 'Logged in successfully',
            'dark_mode': session['dark_mode']
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/logout')
def logout():
    """Log user out."""
    session.clear()
    return redirect(url_for('index'))

@app.route('/api/user/preferences', methods=['PUT'])
def update_preferences():
    """API endpoint to update user preferences (dark mode)."""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    try:
        data = request.get_json()
        dark_mode = data.get('dark_mode', 0)

        # Validate dark_mode value
        if dark_mode not in [0, 1]:
            return jsonify({'error': 'dark_mode must be 0 or 1'}), 400

        conn = get_db_connection()
        cursor = conn.cursor()

        # Update user preferences
        cursor.execute("""
            UPDATE user_preferences
            SET dark_mode = ?
            WHERE user_id = ?
        """, (dark_mode, session['user_id']))

        conn.commit()
        conn.close()

        # Update session
        session['dark_mode'] = dark_mode

        return jsonify({
            'success': True,
            'message': 'Preferences updated successfully',
            'dark_mode': dark_mode
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/yarns', methods=['POST'])
def create_yarn():
    """API endpoint to create a new yarn."""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    try:
        data = request.get_json()
        conn = get_db_connection()
        cursor = conn.cursor()

        # Insert yarn with all available fields
        cursor.execute("""
            INSERT INTO yarns (
                brand, yarn_name, color, weight_class, fiber_content,
                yardage_per_skein, dye_lot, quantity, unit, created_by
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get('brand'),
            data.get('name'),  # Frontend sends 'name', we store as 'yarn_name'
            data.get('color'),
            data.get('weight') or data.get('weight_class'),  # Support both field names
            data.get('fiber') or data.get('fiber_content'),  # Support both field names
            data.get('yardage_per_skein'),
            data.get('dye_lot'),
            data.get('quantity'),
            data.get('unit'),
            session['user_id']
        ))

        conn.commit()
        conn.close()

        return jsonify({'success': True, 'message': 'Yarn created successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/projects', methods=['POST'])
def create_project():
    """API endpoint to create a new project."""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    try:
        data = request.get_json()
        name = data.get('name')
        slug_input = data.get('project_slug')
        description = data.get('description')
        status = data.get('status', 'Sketching/Designing')
        image_b64 = data.get('image')
        completed_at_input = data.get('completed_at')

        if not name:
            return jsonify({'error': 'Project name is required'}), 400

        conn = get_db_connection()
        cursor = conn.cursor()

        # Get next project_id for this user
        cursor.execute("""
            SELECT COALESCE(MAX(project_id), 0) + 1 as next_id
            FROM projects WHERE user_id = ?
        """, (session['user_id'],))
        next_project_id = cursor.fetchone()['next_id']

        # Determine slug: use provided if valid, otherwise generate using transliteration
        if slug_input:
            if not is_valid_slug(slug_input):
                conn.close()
                return jsonify({'error': 'Provided project_slug is not valid. Use lowercase letters, numbers, and hyphens only.'}), 400
            project_slug = slug_input
            slug_is_id = 1 if project_slug.isdigit() else 0
        else:
            generated = slugify(name)
            if not generated:
                project_slug = str(next_project_id)
                slug_is_id = 1
            else:
                project_slug = generated
                slug_is_id = 0

        # Ensure slug is unique per user
        cursor.execute("SELECT 1 FROM projects WHERE user_id = ? AND project_slug = ?", (session['user_id'], project_slug))
        if cursor.fetchone():
            # try appending suffix
            base = project_slug
            suffix = 2
            while True:
                candidate = f"{base}-{suffix}"
                cursor.execute("SELECT 1 FROM projects WHERE user_id = ? AND project_slug = ?", (session['user_id'], candidate))
                if not cursor.fetchone():
                    project_slug = candidate
                    slug_is_id = 0 if not project_slug.isdigit() else 1
                    break
                suffix += 1

        # Handle image BLOB if provided (base64)
        image_blob = None
        if image_b64:
            try:
                # strip header if present
                if image_b64.startswith('data:'):
                    image_b64 = image_b64.split(',', 1)[1]
                image_blob = base64.b64decode(image_b64)
            except Exception as e:
                conn.close()
                return jsonify({'error': 'Invalid image data'}), 400

        # Parse completed_at if provided (expect YYYY-MM-DD)
        completed_at = None
        if completed_at_input:
            try:
                # Accept date or datetime strings; normalize to ISO
                if len(completed_at_input) == 10:
                    # date only
                    dt = datetime.strptime(completed_at_input, '%Y-%m-%d')
                    completed_at = dt.strftime('%Y-%m-%d %H:%M:%S')
                else:
                    # try parse full
                    dt = datetime.strptime(completed_at_input, '%Y-%m-%d %H:%M:%S')
                    completed_at = dt.strftime('%Y-%m-%d %H:%M:%S')
            except Exception:
                # ignore parse errors and leave None
                completed_at = None

        cursor.execute("""
            INSERT INTO projects (user_id, project_id, name, project_slug, description, status, image, created_at, completed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, ?)
        """, (
            session['user_id'],
            next_project_id,
            name,
            project_slug,
            description,
            status,
            image_blob,
            completed_at
        ))

        # If schema has slug_is_id column, update it explicitly
        try:
            cursor.execute('UPDATE projects SET slug_is_id = ? WHERE user_id = ? AND project_id = ?', (slug_is_id, session['user_id'], next_project_id))
        except Exception:
            # Column may not exist in older DBs
            pass

        conn.commit()
        conn.close()

        return jsonify({'success': True, 'message': 'Project created successfully', 'project_slug': project_slug}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# Update project_detail route to accept slug
@app.route('/projects/<username>/<project_slug>')
def project_detail(username, project_slug):
    if 'user_id' not in session:
        return redirect(url_for('auth'))

    # Ensure the requested username matches the logged-in user for now
    if username != session.get('username'):
        return render_template('project_detail.html', project=None, yarns=[]), 403

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        # Fetch the project for this user by slug
        cursor.execute(
            "SELECT * FROM projects WHERE user_id = ? AND project_slug = ?",
            (session['user_id'], project_slug)
        )
        proj = cursor.fetchone()
        if not proj:
            conn.close()
            return render_template('project_detail.html', project=None, yarns=[]), 404

        project = dict(proj)

        # Format timestamps
        try:
            if project.get('created_at'):
                dt = datetime.strptime(project['created_at'], '%Y-%m-%d %H:%M:%S')
                project['created_at'] = dt.strftime('%d %B %y')
        except Exception:
            pass
        try:
            if project.get('completed_at'):
                dt = datetime.strptime(project['completed_at'], '%Y-%m-%d %H:%M:%S')
                project['completed_at'] = dt.strftime('%d %B %y')
        except Exception:
            pass

        # Fetch linked yarns (if any) via project_yarns join yarns
        cursor.execute("""
            SELECT py.yarn_id, py.quantity_needed, py.quantity_used, y.color, y.weight_class, y.fiber_content
            FROM project_yarns py
            LEFT JOIN yarns y ON py.yarn_id = y.id
            WHERE py.user_id = ? AND py.project_id = ?
        """, (session['user_id'], project['project_id']))
        linked = [dict(row) for row in cursor.fetchall()]
        conn.close()

        return render_template('project_detail.html', project=project, yarns=linked)
    except Exception as e:
        print(f"Error loading project detail: {e}")
        return render_template('project_detail.html', project=None, yarns=[]), 500

@app.route('/api/projects/validate', methods=['POST'])
def validate_project():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    try:
        data = request.get_json() or {}
        name = data.get('name', '')
        slug_input = data.get('project_slug')

        conn = get_db_connection()
        cursor = conn.cursor()

        # Get next project id for user (useful if slug would fallback to id)
        cursor.execute("SELECT COALESCE(MAX(project_id), 0) + 1 as next_id FROM projects WHERE user_id = ?", (session['user_id'],))
        next_project_id = cursor.fetchone()['next_id']

        # Determine provisional slug using transliteration
        if slug_input:
            prov_slug = slug_input
        else:
            prov_slug = slugify(name)

        # If slug is empty, fallback to numeric id
        slug_is_id = 0
        if not prov_slug:
            prov_slug = str(next_project_id)
            slug_is_id = 1

        # Validate slug characters
        slug_valid = is_valid_slug(prov_slug)

        # Length check
        max_len = 80
        length_ok = len(prov_slug) <= max_len

        # Simple PII heuristics
        warnings = []
        # email
        if re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", name or ''):
            warnings.append('Contains an email address')
        # phone-like (groups of 7+ digits)
        if re.search(r"\d[\d\-\s]{6,}\d", name or ''):
            warnings.append('Contains phone-number-like digits')
        # possible SSN
        if re.search(r"\b\d{3}-?\d{2}-?\d{4}\b", name or ''):
            warnings.append('Contains SSN-like digits')
        # long digit sequences (possible credit card)
        if re.search(r"\b\d{12,19}\b", name or ''):
            warnings.append('Contains long digit sequence (possible card number)')
        # short keywords
        for kw in ['ssn', 'passport', 'bank', 'account', 'password']:
            if kw in (name or '').lower():
                warnings.append(f"Contains sensitive keyword: {kw}")

        # Uniqueness check for this user
        cursor.execute("SELECT 1 FROM projects WHERE user_id = ? AND project_slug = ?", (session['user_id'], prov_slug))
        available = cursor.fetchone() is None

        conn.close()

        result = {
            'suggested_slug': prov_slug,
            'slug_is_id': slug_is_id,
            'slug_valid': bool(slug_valid),
            'length_ok': length_ok,
            'available': available,
            'warnings': warnings,
            'max_length': max_len
        }

        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/projects/check_slug', methods=['POST'])
def check_slug():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    try:
        data = request.get_json() or {}
        slug = data.get('project_slug')
        name = data.get('name')

        if not slug and name:
            slug = slugify(name)

        if not slug:
            return jsonify({'available': False, 'reason': 'empty'}), 200

        # Normalize
        slug = slug.strip().lower()
        if not is_valid_slug(slug):
            return jsonify({'available': False, 'reason': 'invalid'}), 200

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT 1 FROM projects WHERE user_id = ? AND project_slug = ?', (session['user_id'], slug))
        exists = cursor.fetchone() is not None
        conn.close()

        return jsonify({'available': not exists}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/projects/<project_slug>', methods=['DELETE'])
def delete_project(project_slug):
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        # Locate project by user and slug
        cursor.execute('SELECT project_id FROM projects WHERE user_id = ? AND project_slug = ?', (session['user_id'], project_slug))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return jsonify({'error': 'Project not found'}), 404
        project_id = row['project_id']
        # Delete related project_yarns first
        cursor.execute('DELETE FROM project_yarns WHERE user_id = ? AND project_id = ?', (session['user_id'], project_id))
        # Delete the project
        cursor.execute('DELETE FROM projects WHERE user_id = ? AND project_id = ?', (session['user_id'], project_id))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Project deleted'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/yarns/template/download')
def download_yarns_template():
    """Download a CSV template for bulk yarn upload."""
    # Create CSV template with headers and example row
    output = StringIO()
    writer = csv.writer(output)

    # Headers
    writer.writerow([
        'brand', 'name', 'color', 'weight', 'fiber',
        'yardage_per_skein', 'dye_lot', 'quantity', 'unit'
    ])

    # Example row
    writer.writerow([
        'Lion Brand', 'Wool-Ease', 'Navy Blue', 'worsted', '80% Acrylic 20% Wool',
        '197', 'A12345', '3', 'skeins'
    ])

    # Add helpful comment rows (will be ignored on import)
    writer.writerow([])
    writer.writerow(['# INSTRUCTIONS:'])
    writer.writerow(['# 1. Fill in your yarn data below the example row'])
    writer.writerow(['# 2. Delete the example row and instruction rows'])
    writer.writerow(['# 3. Save the file'])
    writer.writerow(['# 4. Upload using the "Import from CSV" button'])
    writer.writerow([])
    writer.writerow(['# FIELD DESCRIPTIONS:'])
    writer.writerow(['# brand: Manufacturer name (e.g., Lion Brand, Red Heart)'])
    writer.writerow(['# name: Yarn product name (e.g., Wool-Ease, Super Saver)'])
    writer.writerow(['# color: Color name or code'])
    writer.writerow(['# weight: Yarn weight (lace, fingering, sport, dk, worsted, bulky, super bulky)'])
    writer.writerow(['# fiber: Fiber content (e.g., 100% Wool, 80% Acrylic 20% Wool)'])
    writer.writerow(['# yardage_per_skein: Yards/meters per skein/ball'])
    writer.writerow(['# dye_lot: Dye lot number for color matching'])
    writer.writerow(['# quantity: How many skeins/balls you have'])
    writer.writerow(['# unit: Units (skeins, balls, grams, ounces)'])

    # Convert to bytes for download
    output.seek(0)

    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={
            'Content-Disposition': 'attachment; filename=yarns_template.csv'
        }
    )

@app.route('/api/yarns/import', methods=['POST'])
def import_yarns_csv():
    """Import yarns from uploaded CSV file."""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not file.filename.endswith('.csv'):
        return jsonify({'error': 'File must be a CSV'}), 400

    try:
        # Read CSV file
        stream = StringIO(file.stream.read().decode('utf-8'))
        reader = csv.DictReader(stream)

        conn = get_db_connection()
        cursor = conn.cursor()

        imported_count = 0
        errors = []

        for row_num, row in enumerate(reader, start=2):  # Start at 2 (header is row 1)
            # Skip comment rows
            if row.get('brand', '').startswith('#'):
                continue

            # Skip empty rows
            if not any(row.values()):
                continue

            try:
                cursor.execute("""
                    INSERT INTO yarns (
                        brand, yarn_name, color, weight_class, fiber_content,
                        yardage_per_skein, dye_lot, quantity, unit, created_by
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    row.get('brand', '').strip(),
                    row.get('name', '').strip(),
                    row.get('color', '').strip(),
                    row.get('weight', '').strip(),
                    row.get('fiber', '').strip(),
                    float(row.get('yardage_per_skein', 0)) if row.get('yardage_per_skein') else None,
                    row.get('dye_lot', '').strip(),
                    float(row.get('quantity', 0)) if row.get('quantity') else None,
                    row.get('unit', '').strip(),
                    session['user_id']
                ))
                imported_count += 1
            except Exception as e:
                errors.append(f"Row {row_num}: {str(e)}")

        conn.commit()
        conn.close()

        if errors:
            return jsonify({
                'success': True,
                'imported': imported_count,
                'errors': errors,
                'message': f'Imported {imported_count} yarns with {len(errors)} errors'
            }), 200
        else:
            return jsonify({
                'success': True,
                'imported': imported_count,
                'message': f'Successfully imported {imported_count} yarns'
            }), 201

    except Exception as e:
        return jsonify({'error': f'Failed to process CSV: {str(e)}'}), 400

@app.route('/api/yarns/export')
def export_yarns_csv():
    """Export user's yarns to CSV file."""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT brand, yarn_name, color, weight_class, fiber_content,
                   yardage_per_skein, dye_lot, quantity, unit, created_at
            FROM yarns
            WHERE created_by = ?
            ORDER BY created_at DESC
        """, (session['user_id'],))

        yarns = cursor.fetchall()
        conn.close()

        # Create CSV
        output = StringIO()
        writer = csv.writer(output)

        # Headers
        writer.writerow([
            'brand', 'name', 'color', 'weight', 'fiber',
            'yardage_per_skein', 'dye_lot', 'quantity', 'unit', 'created_at'
        ])

        # Data rows
        for yarn in yarns:
            writer.writerow(yarn)

        output.seek(0)

        return Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={
                'Content-Disposition': f'attachment; filename=my_yarns_{datetime.now().strftime("%Y%m%d")}.csv'
            }
        )

    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/projects/template/download')
def download_projects_template():
    """Download a CSV template for bulk project upload."""
    output = StringIO()
    writer = csv.writer(output)

    # Headers
    writer.writerow(['name', 'description', 'status'])

    # Example row
    writer.writerow([
        'Winter Scarf', 'A warm chunky scarf for cold days', 'planning'
    ])

    # Instructions
    writer.writerow([])
    writer.writerow(['# INSTRUCTIONS:'])
    writer.writerow(['# 1. Fill in your project data below'])
    writer.writerow(['# 2. Delete the example row and instruction rows'])
    writer.writerow(['# 3. Save the file'])
    writer.writerow(['# 4. Upload using the "Import from CSV" button'])
    writer.writerow([])
    writer.writerow(['# VALID STATUS VALUES:'])
    writer.writerow(['# planning, in-progress, completed, on-hold'])

    output.seek(0)

    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={
            'Content-Disposition': 'attachment; filename=projects_template.csv'
        }
    )

@app.route('/api/projects/import', methods=['POST'])
def import_projects_csv():
    """Import projects from uploaded CSV file."""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']

    if file.filename == '' or not file.filename.endswith('.csv'):
        return jsonify({'error': 'Invalid CSV file'}), 400

    try:
        stream = StringIO(file.stream.read().decode('utf-8'))
        reader = csv.DictReader(stream)

        conn = get_db_connection()
        cursor = conn.cursor()

        imported_count = 0
        errors = []

        for row_num, row in enumerate(reader, start=2):
            if row.get('name', '').startswith('#') or not any(row.values()):
                continue

            try:
                name = row.get('name', '').strip()
                if not name:
                    errors.append(f"Row {row_num}: Project name is required")
                    continue

                # Generate slug
                slug = re.sub(r'[^a-z0-9]+', '-', unidecode(name.lower())).strip('-')

                # Get next project_id for this user
                cursor.execute("""
                    SELECT COALESCE(MAX(project_id), 0) + 1
                    FROM projects
                    WHERE user_id = ?
                """, (session['user_id'],))
                project_id = cursor.fetchone()[0]

                cursor.execute("""
                    INSERT INTO projects (user_id, project_id, name, description, status, project_slug)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    session['user_id'],
                    project_id,
                    name,
                    row.get('description', '').strip(),
                    row.get('status', 'planning').strip(),
                    slug
                ))
                imported_count += 1
            except Exception as e:
                errors.append(f"Row {row_num}: {str(e)}")

        conn.commit()
        conn.close()

        if errors:
            return jsonify({
                'success': True,
                'imported': imported_count,
                'errors': errors,
                'message': f'Imported {imported_count} projects with {len(errors)} errors'
            }), 200
        else:
            return jsonify({
                'success': True,
                'imported': imported_count,
                'message': f'Successfully imported {imported_count} projects'
            }), 201

    except Exception as e:
        return jsonify({'error': f'Failed to process CSV: {str(e)}'}), 400

@app.route('/api/projects/export')
def export_projects_csv():
    """Export user's projects to CSV file."""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT name, description, status, created_at
            FROM projects
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (session['user_id'],))

        projects = cursor.fetchall()
        conn.close()

        output = StringIO()
        writer = csv.writer(output)

        writer.writerow(['name', 'description', 'status', 'created_at'])

        for project in projects:
            writer.writerow(project)

        output.seek(0)

        return Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={
                'Content-Disposition': f'attachment; filename=my_projects_{datetime.now().strftime("%Y%m%d")}.csv'
            }
        )

    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.before_request
def before_request():
    """Make user info available in all templates."""
    if 'user_id' in session:
        g.user_id = session['user_id']
        g.username = session['username']
        g.dark_mode = session.get('dark_mode', 0)
    else:
        g.user_id = None
        g.username = None
        g.dark_mode = 0

if __name__ == '__main__':
    app.run(debug=True, port=4321, host='0.0.0.0')
