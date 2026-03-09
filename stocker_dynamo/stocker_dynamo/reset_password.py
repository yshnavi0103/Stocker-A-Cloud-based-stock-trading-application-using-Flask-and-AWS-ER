from dotenv import load_dotenv
load_dotenv()
from pymongo import MongoClient
from werkzeug.security import generate_password_hash
import os

client = MongoClient(os.getenv('MONGO_URI'))
db = client['stocker_db']

# Reset password to: stocker123
new_hash = generate_password_hash('stocker123')
result = db.users.update_one(
    {'email': 'venugopalchilukuri193@gmail.com'},
    {'$set': {'password_hash': new_hash}}
)
print('Updated:', result.modified_count, 'document(s)')
print('Login with:')
print('  Email:    venugopalchilukuri193@gmail.com')
print('  Password: stocker123')
