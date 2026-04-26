c = open('app.py', 'r', encoding='utf-8').read()

# 1. Replace imports - add hmac and time
c = c.replace(
    'import secrets\nimport hashlib\nimport uuid',
    'import secrets\nimport hashlib\nimport hmac\nimport uuid\nimport time'
)

# 2. Add SECRET_KEY after Cosmos setup
c = c.replace(
    'client = None',
    "SECRET_KEY = os.environ.get('SECRET_KEY', 'apartment-tracker-secret-key-2026')\n\nclient = None"
)

# 3. Remove old sessions dict
c = c.replace("# In-memory sessions\nsessions = {}\n", "")

# 4. Replace hash_pw and get_user with signed token versions
old_auth = '''def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def get_user():
    token = request.cookies.get('session_token')
    if not token or token not in sessions:
        return None
    uid = sessions[token]
    users_c, _ = get_cosmos()
    try:
        user = users_c.read_item(uid, partition_key=uid)
        return {k: user[k] for k in ('id', 'email', 'first_name', 'last_name')}
    except:
        return None'''

new_auth = '''def hash_pw(pw):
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
        return None'''

c = c.replace(old_auth, new_auth)

# 5. Replace session token creation in register
c = c.replace(
    "    token = secrets.token_hex(32)\n    sessions[token] = user_id\n    resp = make_response(jsonify({'id': user_id",
    "    token = make_token(user_id)\n    resp = make_response(jsonify({'id': user_id"
)

# 6. Replace session token creation in login
c = c.replace(
    "    token = secrets.token_hex(32)\n    sessions[token] = user['id']\n    resp = make_response(jsonify({'id': user['id']",
    "    token = make_token(user['id'])\n    resp = make_response(jsonify({'id': user['id']"
)

# 7. Replace logout
c = c.replace(
    "    token = request.cookies.get('session_token')\n    if token and token in sessions:\n        del sessions[token]\n    resp = make_response(jsonify({'ok': True}))",
    "    resp = make_response(jsonify({'ok': True}))"
)

open('app.py', 'w', encoding='utf-8').write(c)
print('Fixed sessions with signed cookies')
print('Checking for hmac usage:', 'hmac.new' in c)
print('Checking sessions removed:', 'sessions = {}' not in c)
print('Checking make_token:', 'make_token' in c)
print('Checking verify_token:', 'verify_token' in c)
