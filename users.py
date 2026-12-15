"""
User account storage for the Recipe Finder app.

Accounts are kept in a pickle file (users.pkl), as planned in the design doc.
Passwords are never stored as plain text: werkzeug (installed with Flask)
turns each one into a salted hash, and we only ever compare hashes.

The pickle holds one dictionary shaped like:
    {
        "athena": {
            "password_hash": "scrypt:...",
            "saved_recipes": []      # meal IDs, ready for the bookmark feature
        },
        ...
    }
"""

import os
import pickle

from werkzeug.security import check_password_hash, generate_password_hash

USERS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.pkl")

MIN_USERNAME_LENGTH = 3
MIN_PASSWORD_LENGTH = 6


def load_users():
    """Return the dictionary of all users (empty if no file yet)."""
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "rb") as file:
        return pickle.load(file)


def save_users(users):
    """Write the dictionary of all users back to the pickle file."""
    with open(USERS_FILE, "wb") as file:
        pickle.dump(users, file)


def normalize(username):
    """Usernames are case-insensitive, so 'Athena' and 'athena' are the same."""
    return username.strip().lower()


def create_user(username, password, confirm_password):
    """
    Try to make a new account.
    Returns an error message (str) if something is wrong, or None on success.
    """
    username = normalize(username)

    if len(username) < MIN_USERNAME_LENGTH:
        return f"Username must be at least {MIN_USERNAME_LENGTH} characters."
    if not username.replace("_", "").isalnum():
        return "Username can only use letters, numbers, and underscores."
    if len(password) < MIN_PASSWORD_LENGTH:
        return f"Password must be at least {MIN_PASSWORD_LENGTH} characters."
    if password != confirm_password:
        return "Passwords do not match."

    users = load_users()
    if username in users:
        return "That username is already taken."

    users[username] = {
        "password_hash": generate_password_hash(password),
        "saved_recipes": [],
    }
    save_users(users)
    return None


def check_login(username, password):
    """Return True if the username exists and the password matches."""
    user = load_users().get(normalize(username))
    if user is None:
        return False
    return check_password_hash(user["password_hash"], password)

def save_recipe(username, recipe_id):
    """Save a recipe ID to the user's saved_recipes list."""
    users = load_users()
    user = users.get(normalize(username))
    if user is not None:
        if recipe_id not in user["saved_recipes"]:
            user["saved_recipes"].append(recipe_id)
            save_users(users)

def fetch_saved_recipes(username):
    """Return the list of saved recipe IDs for the user."""
    user = load_users().get(normalize(username))
    if user is not None:
        return user["saved_recipes"]
    return []