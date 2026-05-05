import re

from flask import Blueprint, request, jsonify
from flask_bcrypt import Bcrypt
from flask_jwt_extended import create_access_token
from models.user_model import create_user, find_user_by_email

auth_bp = Blueprint("auth", __name__)
bcrypt = Bcrypt()

EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
PHONE_PATTERN = re.compile(r"^\d{11}$")
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128

# USER REGISTRATION
@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    if not data:
        return jsonify({"message": "No data received"}), 400

    email = (data.get("email") or "").strip()
    name = (data.get("name") or "").strip()
    password = data.get("password")
    number = str(data.get("number") or "").strip()

    if not email or not password or not name or not number:
        return jsonify({"message": "Missing required fields"}), 400

    if not EMAIL_PATTERN.match(email):
        return jsonify({"message": "Please enter a valid email address"}), 400

    if not PHONE_PATTERN.match(number):
        return jsonify({"message": "Contact number must be exactly 11 digits"}), 400

    if len(password) < MIN_PASSWORD_LENGTH or len(password) > MAX_PASSWORD_LENGTH:
        return jsonify({"message": "Password must be between 8 and 128 characters"}), 400

    existing_user = find_user_by_email(email)
    if existing_user:
        return jsonify({"message": "User already exists"}), 400

    hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

    user_data = {
        "name": name,
        "email": email,
        "number": number,
        "password": hashed_password,
        "role": "user"
    }

    create_user(user_data)

    return jsonify({"message": "User registered successfully"}), 201


# LOGIN (USER + ADMIN)
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    user = find_user_by_email(data["email"])
    if not user:
        return jsonify({"message": "User not found"}), 404

    if not bcrypt.check_password_hash(user["password"], data["password"]):
        return jsonify({"message": "Invalid password"}), 401

    access_token = create_access_token(identity=user["email"])

    return jsonify({
        "message": "Login successful",
        "token": access_token,
        "role": user["role"],
        "name": user["name"]
    }), 200
