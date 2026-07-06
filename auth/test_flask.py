from flask import Flask, jsonify, request, session
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user

from backend.auth.auth import add_user, check_password, remove_user, check_user

app = Flask(__name__)
app.secret_key = "dsaquiz3"

login_manager = LoginManager()
login_manager.init_app(app)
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
    return jsonify({"status": False, "message": "Unauthorized"}), 401
        
@login_manager.user_loader
def load_user(username):
    return User.get(username)

@app.route("/register", methods = ["POST"])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    result, message = add_user(username, password)
    if result:
        return jsonify({"status": True, "message": None}), 201   
    else:
        return jsonify({"status": False, "message": message}), 409

@app.route("/login", methods = ["POST"])
def login():
    if current_user.is_authenticated:
        return jsonify({"status": False, "message": "Already logged in."}), 400
    
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    result, message = check_password(username, password)
    if result:
        login_user(User.get(username))
        return jsonify({"status": True, "message": None}), 200
    else:
        return jsonify({"status": False, "message": message}), 401
    
@app.route("/logout")
@login_required
def logout():
    try:
        logout_user()   
        return jsonify({"status": True}), 200
    except:
        return jsonify({"status": False}), 501

    
@app.route("/delete", methods = ["POST"])
@login_required
def delete():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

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
    
@app.route("/get_user")
@login_required
def get_user():
    return jsonify({"username": current_user.id})
    
app.run(port=8000)