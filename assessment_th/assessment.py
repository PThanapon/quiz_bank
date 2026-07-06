import pandas as pd
from sqlalchemy import and_, create_engine, delete, select
from sqlalchemy.orm import DeclarativeBase, Session

from backend.auth.auth import check_user

engine = create_engine("sqlite:///data/quiz_bank.db")
engine2 = create_engine("sqlite:///data/auth.db")  # combine later?


class Base(DeclarativeBase):
    pass


Base.metadata.reflect(engine)


class Questions(Base):
    __table__ = Base.metadata.tables["questions"]


class Assessments(Base):
    __table__ = Base.metadata.tables["assessments"]


Base.metadata.reflect(engine2)


class UserAssessments(Base):
    __table__ = Base.metadata.tables["user_assessments"]


def get_questions_for_display():
    """
    Returns dataframe of all questions stored in the database.
    Args:
        None
    Returns:
        Pandas Dataframe containing the questions stored, each column represents a single question    
    """
    with Session(engine) as session:
        query = select(
            Questions.question_id,  # type: ignore
            Questions.module_code,  # type: ignore
            Questions.exam_date,  # type: ignore
            Questions.question_text,  # type: ignore
            Questions.difficulty_score,  # type: ignore
        )
        result = session.execute(query)
        df = pd.DataFrame(result.fetchall(), columns=result.keys())  # type: ignore
    return df


def add_assessment_question(username, assessment_name, question_id):
    """
    Add the entry (username, assessment_name, question_id) to the database
    Args:
        username (str): the user's username
        assessment_name (str): desired assessment name
        question_id (str): the id associated to the question which is a MD5 hash
    Return:
        tuple:
            (True, List[str]) on success, the list contains the question_id successfully added
            (False, Str) on failure, the string contain the reason for failure
    """
    if not check_user(username):
        return (False, "User not found")

    with Session(engine2) as session:
        has_assessment = session.query(UserAssessments).filter_by(
            username=username, assessment_name=assessment_name
        )
        if not has_assessment:
            return (
                False,
                "No assessment found under this name. Please create an assessment under this name first before adding questions",
            )

    with Session(engine) as session:
        existing = session.query(Assessments).filter_by(
            username=username, assessment_name=assessment_name, question_id=question_id
        )
        if existing:
            return (False, "Question already exists")
        result = session.get(Questions, question_id)
        if not result:
            return (False, "Question not found")

        new_assessment = Assessments(
            username=username, assessment_name=assessment_name, question_id=question_id
        )
        session.add(new_assessment)
        session.commit()

    return (True, [question_id])


def add_multiple_question(username, assessment_name, question_list):
    """
    For each question_id in the question_list add the entry (username, assessment_name, question_id) to the database
    Args:
        username (str): the user's username
        assessment_name (str): desired assessment name
        question_list (List[str]): a list of the ids associated to the questions to be added which is a MD5 hash
    Return:
        tuple:
            (True, List[str]) on success, the list contains the question_id successfully added
            (False, Str) on failure, the string contain the error message
    """
    try:
        _, existing_qn = get_assesment_questions(username, assessment_name)
        print(existing_qn)
        qn_to_add = []
        qn_added = []

        with Session(engine) as session:
            for question_id in question_list:
                if question_id in existing_qn:
                    continue

                result = session.get(Questions, question_id)
                if not result:
                    continue

                qn_to_add.append(
                    Assessments(
                        username=username,
                        assessment_name=assessment_name,
                        question_id=question_id,
                    )
                )
                qn_added.append(question_id)
            session.add_all(qn_to_add)
            session.commit()
    except Exception as e:
        return (False, e)

    return (True, qn_added)


def get_assesment_questions(username, assessment_name):
    """
    Return a list of question associated with (username, assessment_name)
    Args:
        username (str): the user's username
        assessment_name (str): desired assessment name
    Returns:
        tuple:
            (True, List[Str]) on success, the list contain the questions_id in the assessment
            (False, Str) on failure, the string contain the reason for failure
    """
    if not check_user(username):
        return (False, "User not found")

    with Session(engine) as session:
        stmt = select(Assessments.question_id).where(
            and_(
                (Assessments.username == username),
                (Assessments.assessment_name == assessment_name),
            )
        )
        result = session.scalars(stmt).all()
        if not result:
            return (False, "No questions found for this assessment, please add some.")

        return (True, result)


def display_assessment_questions(username, assessment_name):
    """
    Return the dataframe containing the questions associated with (username, assessment_name)
    Args:
        username (str): the user's username
        assessment_name (str): desired assessment name
    Returns:
        tuple:
            (True, pandas.DataFrame) on success, the dataframes contain the questions in the assessment
            (False, Str) on failure, the string contain the reason for failure    
    """
    if not check_user(username):
        return (False, "User not found")

    with Session(engine) as session:
        query = (
            select(
                Questions.question_id,  # type: ignore
                Questions.module_code,  # type: ignore
                Questions.exam_date,  # type: ignore
                Questions.question_text,  # type: ignore
                Questions.difficulty_score,  # type: ignore
            )
            .join(Assessments, Questions.question_id == Assessments.question_id)  # type: ignore
            .where(
                and_(
                    Assessments.username == username,  # type: ignore
                    Assessments.assessment_name == assessment_name,  # type: ignore
                )
            )
        )
        result = session.execute(query)
        rows = result.fetchall()
        if not rows:
            return (False, "No questions found for this assessment")

        df = pd.DataFrame(rows, columns=result.keys())  # type: ignore
        return (True, df)


def remove_multiple_question(username, assessment_name, question_ids):
    """
    For each question_id in the list question_ids, Remove the entry (username, assessment_name, question_id) from the database
    Args:
        username (str): the user's username
        assessment_name (str): desired assessment name
        question_ids (List[str]): a list of the ids associated to the questions to be added which is a MD5 hash
    Return:
        tuple:
            (True, str) on success, the string contain the number of questions removed and the assessment name
            (False, Str) on failure, the string contain the reason for failure
    """
    if not check_user(username):
        return (False, "User not found")

    if not question_ids:
        return (False, "No questions selected for removal")

    with Session(engine) as session:
        try:
            query = delete(Assessments).where(
                and_(
                    Assessments.username == username,
                    Assessments.assessment_name == assessment_name,
                    Assessments.question_id.in_(question_ids),
                )
            )
            result = session.execute(query)
            session.commit()
            num_removed = result.rowcount

            return (
                True,
                f"{num_removed} entries removed from your assessment {assessment_name}.",
            )

        except Exception as e:
            session.rollback()  # abandon deletion for safety
            return (False, f"Error removing selected questions from assessment: {e}")


def remove_assessment_question(username, assessment_name, question_id):
    """
    Remove the entry (username, assessment_name, question_id) to the database
    Args:
        username (str): the user's username
        assessment_name (str): desired assessment name
        question_id (str): the id associated to the question which is a MD5 hash
    Return:
        tuple:
            (True, List[str]) on success, the list contains the question_id successfully removed
            (False, Str) on failure, the string contain the reason for failure
    """
    if not check_user(username):
        return (False, "User not found")

    with Session(engine) as session:
        result = session.get(Questions, question_id)
        if not result:
            return (False, "Question not found")

        result = session.get(Assessments, (username, assessment_name, question_id))
        if not result:
            return (False, "Question not found")

        session.delete(result)
        session.commit()

    return (True, [question_id])


# def remove_multiple_question(username, assessment_name, question_list):
#     try:
#         qn_removed = []

#         with Session(engine) as session:
#             for question_id in question_list:
#                 result = session.get(Questions, question_id)
#                 if not result:
#                     continue

#                 result = session.get(
#                     Assessments, (username, assessment_name, question_id)
#                 )
#                 if not result:
#                     continue

#                 session.delete(result)
#                 qn_removed.append(question_id)
#             session.commit()
#     except Exception as e:
#         return (False, e)

#     return (True, qn_removed)


def get_attribute(username, assessment_name, attr):
    """
    Get a specific attribute of the questions from the database
    Args:
        username (str): the user's username
        assessment_name (str): desired assessment name
        attr (str): the attribute to select
    Return:
        attrs (List[str]): a list containing the attribute selected of the questions associated with (username, assessment_name)
    """
    _, qns = get_assesment_questions(username, assessment_name)

    with Session(engine) as session:
        results = session.query(Questions).filter(Questions.question_id.in_(qns)).all()
        attrs = [getattr(r, attr) for r in results]

    return attrs


def count(lst):
    """
    Convert a list to a dictonary of the elements and the number of its occurence
    Args:
        lst (List(str)): a list of attributes from get_attribute()
    Returns:
        dct (dict[str, int]: dictionary containing key value pairs of attribute and its occurence
    """
    lst = sorted(lst)
    dct = dict()
    for l in lst:
        dct[l] = dct.get(l, 0) + 1
    return dct


def count_percentage(lst):
    """
    Convert a list to a dictonary of the elements and the number of its occurence converted to percentage
    Args:
        lst (List(str)): a list of attributes from get_attribute()
    Returns:
        dct (dict[str, str]: dictionary containing key value pairs of attribute and the percentage of its occurence
    """
    n = len(lst)
    dct = count(lst)

    for k, v in dct.items():
        dct[k] = f"{round(v / n * 100, 1)}%"

    return dct


def assessment_overview(username, assessment_name):
    """
    Get the overview of the assessment, containing the breakdown of difficulty, question type and concepts covered.
    Args:
        username (str): the user's username
        assessment_name (str): desired assessment name
    Returns:
        tuple:
            (True, dict[str, dict]) on success, the dictionary contains 3 dictionaries for the attributes: difficulty, question type and concepts
            (False, str) on failure, the string contains the error message
    """
    try:
        diff = get_attribute(username, assessment_name, "difficulty_score")
        diff_dict = count_percentage(diff)

        qn_type = get_attribute(username, assessment_name, "question_type")
        qn_type_dict = count(qn_type)
        qn_type_dict["Total Question"] = len(qn_type)

        concepts = get_attribute(username, assessment_name, "subtopic")
        concepts_dict = count_percentage(concepts)

        overview = {
            "Difficulty": diff_dict,
            "Question Type": qn_type_dict,
            "Concepts": concepts_dict,
        }

        return (True, overview)
    except Exception as e:
        return (False, e)


def delete_assessment(username, assessment_name):
    """
    Remove the assessment associated with (username, assessment_name) from the database
    Args:
        username (str): the user's username
        assessment_name (str): desired assessment name
    Returns:
        tuple:
            (True, List[str]) on success, the list contained the id of the questions removed
            (False, str) on failure, the string contains the reason why it fail or the id of the question causing the failure
    """
    try:
        res, qns = get_assesment_questions(username, assessment_name)
        if not res:
            return (False, qns)

        res, qn_removed = remove_multiple_question(username, assessment_name, qns)
        if not res:
            return (False, qns)

    except Exception as e:
        return (False, e)

    with Session(engine2) as session:
        result = session.get(UserAssessments, (assessment_name, username))
        if not result:
            return (False, "Assessment not found")

        session.delete(result)
        session.commit()

    return (True, qn_removed)


def add_assessment(username, assessment_name, module_code, duration, total_marks):
    """
    Add the entry (username, assessment_name, module_code, duration, total_marks) to the database
    Args:
        username (str): the user's username
        assessment_name (str): desired assessment name
        module_code (str): NUS' module code, in lower caps
        duration (str): duration of the assessment in the format "<duration>min"
        total_marks (int): total marks of the assessment
    Returns:
        tuple:
            (True, None) on success
            (False, str) on failure, the string contains the reason why it fail
    """
    if not check_user(username):
        return (False, "User not found")

    with Session(engine2) as session:
        existing = (
            session.query(UserAssessments)
            .filter_by(username=username, assessment_name=assessment_name)
            .first()
        )
        if existing:
            return (False, "Assessment already exists")

        new_assessment = UserAssessments(
            username=username,
            assessment_name=assessment_name,
            module_code=module_code,
            duration=duration,
            total_marks=total_marks,
        )
        session.add(new_assessment)
        session.commit()
        return (True, None)


def get_assessments(username):
    """
    Return all the assessment names associated with the user 
    Args:
        username (str): the user's username
    Returns:
        tuple:
            (True, List[str]) on success, the list contains the user's assessment names
            (False, str) on failure if the username does not exist
    """
    if not check_user(username):
        return (False, "User not found")

    with Session(engine2) as session:
        stmt = select(UserAssessments.assessment_name).where(
            UserAssessments.username == username
        )
        result = session.scalars(stmt).all()

        return (True, result)


if __name__ == "__main__":
    # to_add = [
    #     "cf6cde9929df8cb44e8ce711728aaae1",
    #     "bb84a329b6a6808dee2afab299c47c38",
    #     "72e672ffab95d968862c4cb5cb7ecdca",
    # ]

    # print(add_multiple_question("username", "Test Assessment", to_add))
    print(get_assesment_questions("username", "assessment1"))
    # print(assessment_overview("username", "Test Assessment"))
    # print(delete_assessment("username", "Test Assessment"))
    #df = get_questions_for_display()
    #print(df.head())
