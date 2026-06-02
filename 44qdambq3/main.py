from flask import Flask, request, jsonify, g
from pymongo import MongoClient
from bcrypt import hashpw, gensalt, checkpw
import jwt
import time
from functools import wraps

app = Flask(__name__)
app.config["SECRET_KEY"] = "replace_with_a_secure_random_key"

client = MongoClient("mongodb+srv://jaswanth:1I57XCc7aIZhq0qn@cluster0.gs0g5gw.mongodb.net/?appName=Cluster0")
db = client["jwt"]
users_collection = db["users"]

def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid authorization header"}), 401
        token = auth_header.split(" ")[1]
        try:
            claims = jwt.decode(token, app.config["SECRET_KEY"], algorithms=["HS256"])
            g.user_claims = claims
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401
        return f(*args, **kwargs)
    return decorated_function

def role_auth(req_role):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):  
            user_role = g.user_claims.get("role")
            if user_role != req_role:
                return jsonify({"message": "Access Denied"}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator

@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    existing_user = users_collection.find_one({"email": data.get("email")})
    if existing_user:
        return jsonify({"message": "User already registered"}), 400
    hashed_pass = hashpw(data.get("password").encode('utf-8'), gensalt())
    new_user = {
        "name": data.get("name"),
        "email": data.get("email"),
        "password": hashed_pass,
        "role": data.get("role", "user")
    }
    users_collection.insert_one(new_user)
    return jsonify({"message": "User registered successfully"}), 201

@app.route('/login', methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")
    user = users_collection.find_one({"email": email})
    if not user:
        return jsonify({"message": "Invalid user"}), 404
    matched_pass = checkpw(password.encode('utf-8'), user["password"])
    if not matched_pass:
        return jsonify({"message": "Invalid password"}), 401
    payload = {
        "name": user["name"],
        "email": email,
        "role": user.get("role", "user"),
        "exp": int(time.time()) + 3600
    }
    token = jwt.encode(payload, app.config["SECRET_KEY"], algorithm="HS256")
    return jsonify({"message": "Login successful", "token": token}), 200

@app.route('/')
def home():
    return "Welcome home"

@app.route('/profile')
@require_auth
@role_auth("admin")
def profile():
    return jsonify({"message": "Welcome to profile", "user": g.user_claims})

if __name__ == "__main__":
    app.run(debug=True)



