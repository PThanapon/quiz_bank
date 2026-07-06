from flask import Blueprint, jsonify, request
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

assessment_bp = Blueprint("assessment", __name__)
# app.secret_key = "dsaquiz3"

# routes from auth
login_manager = LoginManager()
login_manager.init_app(assessment_bp)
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


@assessment_bp.route("/login", methods=["POST"])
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


@assessment_bp.route("/get_user")
@login_required
def get_user():
    return jsonify({"username": current_user.id})

# route for asessment
@assessment_bp.route("/display_questions")
def display_questions():
    """
    Return json of all questions in the database
    """
    df = get_questions_for_display()
    df.columns = [c.lower() for c in df.columns]
    data = df.to_dict(orient="records")
    # print(jsonify(data))
    return jsonify(data)


@assessment_bp.route("/add_questions", methods=["POST"])
@login_required
def add_questions():
    """ 
    add questions to the database give a list of question_id, username and assessment name
    """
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


@assessment_bp.route("/remove_questions", methods=["POST"])
@login_required
def remove_questions():
    """
    remvoe questions from the database given a list of question_id, username and assessment name
    """
    data = request.get_json()
    username = data.get("username")
    assessment_name = data.get("assessment_name")
    question_ids = data.get("question_ids", [])

    ok, message = remove_multiple_question(username, assessment_name, question_ids)
    return jsonify({"status": ok, "message": message})


@assessment_bp.route("/get_questions")
@login_required
def get_questions():
    """
    return list of question_id from an assessment given username and assessment name
    """
    data = request.get_json()
    username = data.get("username")
    assessment_name = data.get("assessment_name")

    status, result = get_assesment_questions(username, assessment_name)
    if status:
        return jsonify({"status": True, "message": result})
    else:
        return jsonify({"status": False, "message": result})


@assessment_bp.route("/display_assessment_questions")
@login_required
def display_user_assessment_questions():
    """
    return detailed questions from an assessment given username and assessment name
    """
    data = request.get_json()
    username = data.get("username")
    assessment_name = data.get("assessment_name")

    status, df = display_assessment_questions(username, assessment_name)
    if isinstance(df, str):
        return jsonify({"status": False, "message": df}), 400

    df.columns = [c.lower() for c in df.columns]
    data = df.to_dict(orient="records")
    return jsonify(data)


@assessment_bp.route("/overview")
@login_required
def overview():
    """
    return a breakdown of difficulty, question type and topic coverage of an assessment given username and assessment name
    """
    data = request.get_json()
    username = data.get("username")
    assessment_name = data.get("assessment_name")

    status, result = assessment_overview(username, assessment_name)
    if status:
        return jsonify({"status": True, "message": result})
    else:
        return jsonify({"status": False, "message": result})


@assessment_bp.route("/create_assessment", methods=["POST"])
@login_required
def create_asessment():
    """
    create an assessment tied to the user given username and assessment name 
    """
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


@assessment_bp.route("/remove_assessment", methods=["DELETE"])
@login_required
def remove_asessment():
    """
    remove the assessment associated with the user give username and assessment name
    """
    data = request.get_json()
    username = data.get("username")
    assessment_name = data.get("assessment_name")

    status, result = delete_assessment(username, assessment_name)
    if status:
        return jsonify({"status": True, "message": result})
    else:
        return jsonify({"status": False, "message": result})


@assessment_bp.route("/my_assessments")
@login_required
def my_assessments():
    """
    return a list of assessment name tied to the user
    """
    data = request.get_json()
    username = data.get("username")

    status, result = get_assessments(username)
    if status:
        return jsonify({"status": True, "message": result})
    else:
        return jsonify({"status": False, "message": result})
