import os
import subprocess
import json
import secrets
import hashlib
import hmac
import uuid
import time
from datetime import datetime
from flask import Flask, request, jsonify, make_response
from azure.cosmos import CosmosClient, exceptions

app = Flask(__name__)

# Cosmos DB setup
COSMOS_ENDPOINT = os.environ.get('COSMOS_ENDPOINT', 'https://cosmos-shpele.documents.azure.com:443/')
COSMOS_KEY = os.environ.get('COSMOS_KEY', '')
COSMOS_DB = os.environ.get('COSMOS_DB', 'apartment-db')

SECRET_KEY = os.environ.get('SECRET_KEY', 'apartment-tracker-secret-key-2026')

SECRET_KEY = os.environ.get('SECRET_KEY', 'apartment-tracker-secret-key-2026')

client = None
users_container = None
apartments_container = None

def get_cosmos():
    global client, users_container, apartments_container
    if client is None:
        client = CosmosClient(COSMOS_ENDPOINT, COSMOS_KEY)
        db = client.get_database_client(COSMOS_DB)
        users_container = db.get_container_client('users')
        apartments_container = db.get_container_client('apartments')
    return users_container, apartments_container


def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def make_token(user_id):
    ts = str(int(time.time()))
    payload = f"{user_id}|{ts}"
    sig = hmac.new(SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()[:32]
    return f"{payload}|{sig}"

def verify_token(token):
    try:
        parts = token.split('|')
        if len(parts) != 3:
            return None
        user_id, ts, sig = parts
        payload = f"{user_id}|{ts}"
        expected = hmac.new(SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()[:32]
        if not hmac.compare_digest(sig, expected):
            return None
        if int(time.time()) - int(ts) > 30 * 86400:
            return None
        return user_id
    except:
        return None

def get_user():
    token = request.cookies.get('session_token')
    if not token:
        return None
    uid = verify_token(token)
    if not uid:
        return None
    users_c, _ = get_cosmos()
    try:
        user = users_c.read_item(uid, partition_key=uid)
        return {k: user[k] for k in ('id', 'email', 'first_name', 'last_name')}
    except:
        return None

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or not all(data.get(k) for k in ('email', 'password', 'first_name', 'last_name')):
        return jsonify({'error': 'All fields required'}), 400
    users_c, _ = get_cosmos()
    # Check if email exists
    existing = list(users_c.query_items(query="SELECT * FROM c WHERE c.email=@e", parameters=[{"name":"@e","value":data['email']}], enable_cross_partition_query=True))
    if existing:
        return jsonify({'error': 'Email already exists'}), 409
    user_id = str(uuid.uuid4())
    user_doc = {
        'id': user_id, 'email': data['email'],
        'password_hash': hash_pw(data['password']),
        'first_name': data['first_name'], 'last_name': data['last_name'],
        'created_at': datetime.utcnow().isoformat()
    }
    users_c.create_item(user_doc)
    token = make_token(user_id)
    resp = make_response(jsonify({'id': user_id, 'email': data['email'], 'first_name': data['first_name'], 'last_name': data['last_name']}))
    resp.set_cookie('session_token', token, httponly=True, samesite='Lax', max_age=30*86400)
    return resp, 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password required'}), 400
    users_c, _ = get_cosmos()
    results = list(users_c.query_items(query="SELECT * FROM c WHERE c.email=@e", parameters=[{"name":"@e","value":data['email']}], enable_cross_partition_query=True))
    if not results or results[0].get('password_hash') != hash_pw(data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    user = results[0]
    token = make_token(user['id'])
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
    resp = make_response(jsonify({'ok': True}))
    resp.delete_cookie('session_token')
    return resp

@app.route('/api/apartments', methods=['GET'])
def get_apartments():
    user = get_user()
    if not user:
        return jsonify({'error': 'Not logged in'}), 401
    _, apts_c = get_cosmos()
    items = list(apts_c.query_items(query="SELECT * FROM c WHERE c.user_id=@uid ORDER BY c.created_at DESC", parameters=[{"name":"@uid","value":user['id']}], enable_cross_partition_query=True))
    # Clean Cosmos metadata
    clean = []
    for item in items:
        clean.append({k: item.get(k) for k in ('id','location','price','details','condition','notes','link','status','created_at','user_id')})
    return jsonify(clean)

@app.route('/api/apartments', methods=['POST'])
def add_apartment():
    user = get_user()
    if not user:
        return jsonify({'error': 'Not logged in'}), 401
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data'}), 400
    _, apts_c = get_cosmos()
    apt_id = str(uuid.uuid4())
    doc = {
        'id': apt_id, 'user_id': user['id'],
        'location': data.get('location',''), 'price': data.get('price',''),
        'details': data.get('details',''), 'condition': data.get('condition','-'),
        'notes': data.get('notes','-'), 'link': data.get('link','-'),
        'status': data.get('status','not_seen'),
        'created_at': datetime.utcnow().isoformat()
    }
    apts_c.create_item(doc)
    return jsonify({'id': apt_id}), 201

@app.route('/api/apartments/<apt_id>', methods=['PATCH'])
def update_apartment(apt_id):
    user = get_user()
    if not user:
        return jsonify({'error': 'Not logged in'}), 401
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data'}), 400
    _, apts_c = get_cosmos()
    try:
        item = apts_c.read_item(apt_id, partition_key=user['id'])
    except:
        return jsonify({'error': 'Not found'}), 404
    allowed = {'location','price','details','condition','notes','link','status'}
    for k, v in data.items():
        if k in allowed:
            item[k] = v
    apts_c.replace_item(apt_id, item)
    return jsonify({'ok': True})

@app.route('/api/apartments/<apt_id>', methods=['DELETE'])
def delete_apartment(apt_id):
    user = get_user()
    if not user:
        return jsonify({'error': 'Not logged in'}), 401
    _, apts_c = get_cosmos()
    try:
        apts_c.delete_item(apt_id, partition_key=user['id'])
    except:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({'ok': True})

@app.route('/api/scrape', methods=['POST'])
def scrape_link():
    data = request.get_json()
    url = data.get('url', '').strip() if data else ''
    if not url or not url.startswith('https://'):
        return jsonify({'error': 'Invalid URL'}), 400
    try:
        scraper_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scraper.js')
        env = os.environ.copy()
        env['NODE_PATH'] = os.environ.get('NODE_PATH', '/usr/local/lib/node_modules:/usr/lib/node_modules')
        result = subprocess.run(
            ['node', scraper_path, url],
            capture_output=True, timeout=60, env=env,
            encoding='utf-8', errors='replace'
        )
        if result.returncode != 0:
            return jsonify({'error': result.stderr[:500]}), 500
        info = json.loads(result.stdout)
        return jsonify(info)
    except subprocess.TimeoutExpired:
        return jsonify({'error': 'Scraping timed out'}), 504
    except json.JSONDecodeError:
        return jsonify({'error': 'Failed to parse scraper output'}), 500
    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        print(tb, flush=True)
        return jsonify({'error': f'{str(e)}\n\n{tb}'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 3100))
    app.run(debug=os.environ.get('FLASK_DEBUG','0')=='1', host='0.0.0.0', port=port)
