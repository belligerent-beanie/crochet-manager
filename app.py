from flask import Flask, render_template, request, jsonify, session, redirect, url_for, g
import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import timedelta

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'  # Change this to a secure random key

# Configure session to persist
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)
app.config['SESSION_COOKIE_SECURE'] = False  # Set to True if using HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

DB_PATH = Path(__file__).parent / "unified_database.db"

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
        data = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return render_template('projects.html', projects=data)
    except Exception as e:
        print(f"Error fetching projects: {e}")
        return render_template('projects.html', projects=[])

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
        
        if len(password) < 6:
            return jsonify({'error': 'Password must be at least 6 characters'}), 400
        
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

@app.route('/api/yarns', methods=['POST'])
def create_yarn():
    """API endpoint to create a new yarn."""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.get_json()
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO yarns (color, weight_class, fiber_content, yardage_per_skein, created_by)
            VALUES (?, ?, ?, ?, ?)
        """, (
            data.get('color'),
            data.get('weight_class'),
            data.get('fiber_content'),
            data.get('yardage_per_skein'),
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
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get next project_id for this user
        cursor.execute("""
            SELECT COALESCE(MAX(project_id), 0) + 1 as next_id
            FROM projects WHERE user_id = ?
        """, (session['user_id'],))
        next_project_id = cursor.fetchone()['next_id']
        
        cursor.execute("""
            INSERT INTO projects (user_id, project_id, name, description, status)
            VALUES (?, ?, ?, ?, ?)
        """, (
            session['user_id'],
            next_project_id,
            data.get('name'),
            data.get('description'),
            data.get('status', 'Sketching/Designing')
        ))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Project created successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/user/preferences', methods=['PUT'])
def update_user_preferences():
    """API endpoint to update user preferences."""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.get_json()
        user_id = session['user_id']
        dark_mode = data.get('dark_mode', 0)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE user_preferences 
            SET dark_mode = ?
            WHERE user_id = ?
        """, (dark_mode, user_id))
        
        conn.commit()
        conn.close()
        
        session['dark_mode'] = dark_mode
        
        return jsonify({'success': True, 'message': 'Preferences updated'}), 200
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
    app.run(debug=True, port=4321)
