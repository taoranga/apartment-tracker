import os
import sqlite3
import hashlib
import uuid
from azure.cosmos import CosmosClient

COSMOS_ENDPOINT = os.environ.get('COSMOS_ENDPOINT', 'https://cosmos-shpele.documents.azure.com:443/')
COSMOS_KEY = os.environ['COSMOS_KEY']
COSMOS_DB = 'apartment-db'

client = CosmosClient(COSMOS_ENDPOINT, COSMOS_KEY)
db = client.get_database_client(COSMOS_DB)
users_c = db.get_container_client('users')
apts_c = db.get_container_client('apartments')

# Create user
user_id = str(uuid.uuid4())
pw_hash = hashlib.sha256(os.environ['ADMIN_PASSWORD'].encode()).hexdigest()
user_doc = {
    'id': user_id,
    'email': 'taoranga@gmail.com',
    'password_hash': pw_hash,
    'first_name': '\u05e9\u05de\u05d5\u05dc\u05d9\u05e7',
    'last_name': '\u05e4\u05dc\u05d3',
    'created_at': '2026-04-24T12:00:00'
}

# Check if user already exists
existing = list(users_c.query_items(query="SELECT * FROM c WHERE c.email='taoranga@gmail.com'", enable_cross_partition_query=True))
if existing:
    user_id = existing[0]['id']
    print(f'User already exists with id: {user_id}')
else:
    users_c.create_item(user_doc)
    print(f'Created user: {user_id}')

# Migrate apartments from SQLite
conn = sqlite3.connect('apartments.db')
conn.row_factory = sqlite3.Row
rows = conn.execute('SELECT * FROM apartments').fetchall()

migrated = 0
for row in rows:
    apt_id = str(uuid.uuid4())
    doc = {
        'id': apt_id,
        'user_id': user_id,
        'location': row['location'],
        'price': row['price'],
        'details': row['details'],
        'condition': row['condition'] or '-',
        'notes': row['notes'] or '-',
        'link': row['link'] or '-',
        'status': row['status'],
        'created_at': row['created_at'] or '2026-04-24T12:00:00'
    }
    apts_c.create_item(doc)
    migrated += 1

conn.close()
print(f'Migrated {migrated} apartments to Cosmos DB')

