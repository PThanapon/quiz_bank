from flask import Blueprint, jsonify, request
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    login_required,
    logout_user,
    current_user,
)

from backend.auth.auth import add_user, check_password, remove_user, check_user

auth_bp = Blueprint("auth", __name__)
# auth_bp.secret_key = "dsaquiz3"

login_manager = LoginManager()
login_manager.init_app(auth_bp)
login_manager.login_view = None


class User(UserMixin):
    def __init__(self, username):
        self.id = username

    @classmethod
    def get(cls, username):
        if check_user:
            return cls(username)
        else:
            return None


@login_manager.unauthorized_handler
def unauthorized_handler():
    """
    Is called when a request is send to a @login_required route without being authorized
    """
    return jsonify({"status": False, "message": "Unauthorized"}), 401


@login_manager.user_loader
def load_user(username):
    return User.get(username)


@auth_bp.route("/register", methods=["POST"])
def register():
    """
    allow user to register for an account
    """
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    result, message = add_user(username, password)
    if result:
        return jsonify({"status": True, "message": None}), 201
    else:
        return jsonify({"status": False, "message": message}), 409


@auth_bp.route("/login", methods=["POST"])
def login():
    """
    allow user to login
    """
    if current_user.is_authenticated:
        return jsonify({"status": False, "message": "Already logged in."}), 400

    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    result, message = check_password(username, password)
    if result:
        login_user(User.get(username))
        return jsonify({"status": True, "message": None}), 200
    else:
        return jsonify({"status": False, "message": message}), 401


@auth_bp.route("/logout")
@login_required
def logout():
    """
    allow user to logout
    """
    try:
        logout_user()
        return jsonify({"status": True}), 200
    except Exception:
        return jsonify({"status": False}), 501


@auth_bp.route("/delete", methods=["POST"])
@login_required
def delete():
    """
    allow user to delete their account
    """
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    result, message = check_password(username, password)
    if result:
        logout_user()
        result, message = remove_user(username, password)
        if result:
            return jsonify({"status": True, "message": None}), 200
        else:
            return jsonify({"status": False, "message": message}), 501
    else:
        return jsonify({"status": False, "message": message}), 403


@auth_bp.route("/get_user")
@login_required
def get_user():
    """
    return the username of the current logged in user
    """
    return jsonify({"username": current_user.id})


# auth_bp.run(port=8000)
