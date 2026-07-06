from flask import Flask, jsonify, request
from flask_login import (
    LoginManager,
    UserMixin,
    current_user,
    login_required,
    login_user,
)

from backend.assessment_th.assessment import (
    add_assessment,
    add_multiple_question,
    assessment_overview,
    delete_assessment,
    display_assessment_questions,
    get_assesment_questions,
    get_assessments,
    get_questions_for_display,
    remove_multiple_question,
)
from backend.auth.auth import check_password, check_user

app = Flask(__name__)
app.secret_key = "dsaquiz3"

# routes from auth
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


@app.route("/login", methods=["POST"])
def login():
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


@app.route("/get_user")
@login_required
def get_user():
    return jsonify({"username": current_user.id})


@app.route("/display_questions")
def display_questions():
    df = get_questions_for_display()
    df.columns = [c.lower() for c in df.columns]
    data = df.to_dict(orient="records")
    # print(jsonify(data))
    return jsonify(data)


@app.route("/add_questions", methods=["POST"])
@login_required
def add_questions():
    data = request.get_json()
    username = data.get("username")
    assessment_name = data.get("assessment_name")
    question_list = data.get("question_list")

    status, result = add_multiple_question(username, assessment_name, question_list)
    if status:
        return jsonify({"status": True, "message": result})
    else:
        print(status, result)
        return jsonify({"status": False, "message": "Error adding questions"})


# @app.route("/remove_questions", methods=["DELETE"])
# @login_required
# def remove_questions():
#     data = request.get_json()
#     username = data.get("username")
#     assessment_name = data.get("assessment_name")
#     question_list = data.get("question_list")

#     status, result = remove_multiple_question(username, assessment_name, question_list)
#     if status:
#         return jsonify({"status": True, "message": result})
#     else:
#         return jsonify({"status": False, "message": "Error removing questions"})


@app.route("/remove_questions", methods=["POST"])
@login_required
def remove_questions():
    data = request.get_json()
    username = data.get("username")
    assessment_name = data.get("assessment_name")
    question_ids = data.get("question_ids", [])

    ok, message = remove_multiple_question(username, assessment_name, question_ids)
    return jsonify({"status": ok, "message": message})


@app.route("/get_questions")
@login_required
def get_questions():
    data = request.get_json()
    username = data.get("username")
    assessment_name = data.get("assessment_name")

    status, result = get_assesment_questions(username, assessment_name)
    if status:
        return jsonify({"status": True, "message": result})
    else:
        return jsonify({"status": False, "message": result})


@app.route("/display_assessment_questions")
@login_required
def display_user_assessment_questions():
    data = request.get_json()
    username = data.get("username")
    assessment_name = data.get("assessment_name")

    status, df = display_assessment_questions(username, assessment_name)
    if isinstance(df, str):
        return jsonify({"status": False, "message": df}), 400

    df.columns = [c.lower() for c in df.columns]
    data = df.to_dict(orient="records")
    return jsonify(data)


@app.route("/overview")
@login_required
def overview():
    data = request.get_json()
    username = data.get("username")
    assessment_name = data.get("assessment_name")

    status, result = assessment_overview(username, assessment_name)
    if status:
        return jsonify({"status": True, "message": result})
    else:
        return jsonify({"status": False, "message": result})


@app.route("/create_assessment", methods=["POST"])
@login_required
def create_asessment():
    data = request.get_json()
    username = data.get("username")
    assessment_name = data.get("assessment_name")
    module_code = data.get("module_code").lower()
    duration = data.get("duration")
    total_marks = data.get("total_marks")

    status, result = add_assessment(
        username, assessment_name, module_code, duration, total_marks
    )
    if status:
        return jsonify({"status": True, "message": result})
    else:
        return jsonify({"status": False, "message": result})


@app.route("/remove_assessment", methods=["DELETE"])
@login_required
def remove_asessment():
    data = request.get_json()
    username = data.get("username")
    assessment_name = data.get("assessment_name")

    status, result = delete_assessment(username, assessment_name)
    if status:
        return jsonify({"status": True, "message": result})
    else:
        return jsonify({"status": False, "message": result})


@app.route("/my_assessments")
@login_required
def my_assessments():
    data = request.get_json()
    username = data.get("username")

    status, result = get_assessments(username)
    if status:
        return jsonify({"status": True, "message": result})
    else:
        return jsonify({"status": False, "message": result})


app.run(port=8000)

# if __name__ == "__main__":
#     with app.test_client() as client:
#         response = client.get("/display_assessment_questions")
#         print(f"Status code: {response.status_code}")
#         print("Raw JSON response: ")
#         print(response.get_json())
