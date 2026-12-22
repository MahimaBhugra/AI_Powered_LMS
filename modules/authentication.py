import bcrypt

from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from database.mongodb import get_collection
from config.settings import INSTRUCTOR_INVITE_CODE


# MongoDB users collection
users_collection = get_collection("users")


# Create a unique index for email addresses
users_collection.create_index("email", unique=True)


def hash_password(password):
    """Convert a plain password into a secure hash."""

    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )


def verify_password(password, hashed_password):
    """Verify the entered password."""

    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed_password
    )


def register_user(name, email, password, role, invite_code=None):

    name = name.strip()
    email = email.strip().lower()

    if not name or not email or not password:
        return False, "All fields are required."

    if role not in ["student", "instructor"]:
        return False, "Invalid user role."

    if len(password.encode("utf-8")) > 72:
        return False, "Password must not exceed 72 bytes."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    if "@" not in email or "." not in email.split("@")[-1]:
        return False, "Please enter a valid email address."

    # Only authorized users can register as instructors
    if role == "instructor":
        if not invite_code or invite_code != INSTRUCTOR_INVITE_CODE:
            return False, "Invalid instructor invitation code."

    try:
        hashed_password = hash_password(password)

        user = {
            "name": name,
            "email": email,
            "password": hashed_password,
            "role": role
        }

        users_collection.insert_one(user)

        return True, "Registration successful!"

    except DuplicateKeyError:
        return False, "An account with this email already exists."

    except Exception as error:
        return False, f"Registration failed: {str(error)}"


def login_user(email, password):

    email = email.strip().lower()

    user = users_collection.find_one({
        "email": email
    })

    if not user:
        return False, "Invalid email or password.", None

    if not verify_password(password, user["password"]):
        return False, "Invalid email or password.", None

    user_data = {
        "id": str(user["_id"]),
        "name": user["name"],
        "email": user["email"],
        "role": user["role"]
    }

    return True, "Login successful!", user_data


def get_user_by_id(user_id):

    try:
        user = users_collection.find_one({
            "_id": ObjectId(user_id)
        })

        if not user:
            return None

        return {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        }

    except Exception:
        return None