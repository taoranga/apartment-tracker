import re

c = open('app.py', 'r', encoding='utf-8').read()

# 1. Add imports
c = c.replace(
    "from flask import Flask, request, jsonify",
    "import hashlib\nimport secrets\nfrom flask import Flask, request, jsonify, make_response"
)

# 2. Add users table and sessions dict after init_db conn.execute for apartments
old_init = "conn.execute('''CREATE TABLE IF NOT EXISTS apartments ("
new_init = '''conn.execute(\'\'\'CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )\'\'\')
    conn.execute(\'\'\'CREATE TABLE IF NOT EXISTS apartments ('''
c = c.replace(old_init, new_init)

# 3. Add user_id column to apartments
c = c.replace(
    "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP\n    )''')",
    "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,\n        user_id INTEGER REFERENCES users(id)\n    )''')"
)

# 4. Add sessions dict and auth helper after init_db function
old_route = "@app.route('/')"
new_route = '''# In-memory sessions (ok for single replica)
sessions = {}

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def get_user():
    token = request.cookies.get('session_token')
    if not token or token not in sessions:
        return None
    uid = sessions[token]
    conn = get_db()
    user = conn.execute('SELECT id, email, first_name, last_name FROM users WHERE id=?', (uid,)).fetchone()
    conn.close()
    return dict(user) if user else None

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or not data.get('email') or not data.get('password') or not data.get('first_name') or not data.get('last_name'):
        return jsonify({'error': 'All fields required'}), 400
    conn = get_db()
    existing = conn.execute('SELECT id FROM users WHERE email=?', (data['email'],)).fetchone()
    if existing:
        conn.close()
        return jsonify({'error': 'Email already exists'}), 409
    conn.execute('INSERT INTO users (email, password_hash, first_name, last_name) VALUES (?,?,?,?)',
        (data['email'], hash_pw(data['password']), data['first_name'], data['last_name']))
    conn.commit()
    user_id = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
    conn.close()
    token = secrets.token_hex(32)
    sessions[token] = user_id
    resp = make_response(jsonify({'id': user_id, 'email': data['email'], 'first_name': data['first_name'], 'last_name': data['last_name']}))
    resp.set_cookie('session_token', token, httponly=True, samesite='Lax', max_age=30*86400)
    return resp, 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password required'}), 400
    conn = get_db()
    user = conn.execute('SELECT id, email, first_name, last_name, password_hash FROM users WHERE email=?', (data['email'],)).fetchone()
    conn.close()
    if not user or user['password_hash'] != hash_pw(data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    token = secrets.token_hex(32)
    sessions[token] = user['id']
    resp = make_response(jsonify({'id': user['id'], 'email': user['email'], 'first_name': user['first_name'], 'last_name': user['last_name']}))
    resp.set_cookie('session_token', token, httponly=True, samesite='Lax', max_age=30*86400)
    return resp

@app.route('/api/me', methods=['GET'])
def me():
    user = get_user()
    if not user:
        return jsonify({'error': 'Not logged in'}), 401
    return jsonify(user)

@app.route('/api/logout', methods=['POST'])
def logout():
    token = request.cookies.get('session_token')
    if token and token in sessions:
        del sessions[token]
    resp = make_response(jsonify({'ok': True}))
    resp.delete_cookie('session_token')
    return resp

@app.route('/')'''
c = c.replace(old_route, new_route)

# 5. Modify get_apartments to filter by user
c = c.replace(
    "rows = conn.execute('SELECT * FROM apartments ORDER BY id').fetchall()",
    "user = get_user()\n    if not user:\n        return jsonify({'error': 'Not logged in'}), 401\n    rows = conn.execute('SELECT * FROM apartments WHERE user_id=? ORDER BY id', (user['id'],)).fetchall()"
)

# 6. Modify add_apartment to set user_id
c = c.replace(
    "conn.execute(\n        'INSERT INTO apartments (location, price, details, condition, notes, link, status) VALUES (?,?,?,?,?,?,?)',\n        (data.get('location',''), data.get('price',''), data.get('details',''),\n         data.get('condition','-'), data.get('notes','-'), data.get('link','-'),\n         data.get('status','not_seen'))\n    )",
    "user = get_user()\n    if not user:\n        return jsonify({'error': 'Not logged in'}), 401\n    conn.execute(\n        'INSERT INTO apartments (location, price, details, condition, notes, link, status, user_id) VALUES (?,?,?,?,?,?,?,?)',\n        (data.get('location',''), data.get('price',''), data.get('details',''),\n         data.get('condition','-'), data.get('notes','-'), data.get('link','-'),\n         data.get('status','not_seen'), user['id']))\n    "
)

open('app.py', 'w', encoding='utf-8').write(c)
print('app.py updated with auth')
