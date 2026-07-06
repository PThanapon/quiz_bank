import pandas as pd
import requests
import streamlit as st

st.title("Asessment Testing")

if "session" not in st.session_state:
    st.session_state.session = requests.Session()

session = st.session_state.session

res = session.get("http://localhost:8000/get_user")
data = res.json()
if data.get("username"):
    username = data["username"]

    st.info(f"Logged in as {username}")

    res = session.get("http://localhost:8000/display_questions")
    qns = res.json()  # already json but just to be cautious
    df = pd.DataFrame(qns)
    st.info("Select Questions for your assessment:")

    with st.container():
        st.dataframe(df, width="stretch", height=400)

    selected_qns = st.multiselect(
        "Select Questions to add",
        options=df["question_id"].to_list(),
        format_func=lambda x: df.loc[df["question_id"] == x, "question_text"].iloc[0],  # type: ignore
    )
    selected_count = len(selected_qns)

    # to_add = [
    #     "cf6cde9929df8cb44e8ce711728aaae1",
    #     "bb84a329b6a6808dee2afab299c47c38",
    #     "72e672ffab95d968862c4cb5cb7ecdca",
    # ]

    # checkboxes = {}
    # for item in to_add:
    #     checkboxes[item] = st.checkbox(item)

    # selected_count = sum(checkboxes.values())
    # selected_qns = [k for k, v in checkboxes.items() if v]

    with st.form("Create an Assessment"):
        assessment_name = st.text_input("Enter Assessment Name")
        module_code = st.text_input("Enter the module code")
        options = [
            "30min",
            "45min",
            "60min",
            "75min",
            "90min",
            "105min",
            "120min",
            "135min",
            "150min",
        ]
        duration = st.selectbox("Assessment duration", options)
        total_marks = st.text_input(
            "Enter maximum attainable score as a number e.g. 100"
        )
        create = st.form_submit_button("Create assessment")

        if create:
            res = session.post(
                "http://localhost:8000/create_assessment",
                json={
                    "username": username,
                    "assessment_name": assessment_name,
                    "module_code": module_code,
                    "duration": duration,
                    "total_marks": total_marks,
                },
            )
            print(res.status_code)
            print(res.text)
            data = res.json()

            if data["status"]:
                st.success(f"Successfully created assessment: {assessment_name}")
                st.session_state.created = True
            else:
                st.warning(data["message"])

    res = session.get(
        "http://localhost:8000/my_assessments",
        json={"username": username, "assessment_name": assessment_name},
    )
    assessments = res.json()["message"]

    with st.form("Delete"):
        assessment_name = st.selectbox("Select an assessment", [""] + assessments)
        delete = st.form_submit_button("Delete assessment")

        if delete:
            res = session.delete(
                "http://localhost:8000/remove_assessment",
                json={"username": username, "assessment_name": assessment_name},
            )
            data = res.json()

            if data["status"]:
                st.success(f"Successfully delete assessment: {assessment_name}")
                res = session.get(
                    "http://localhost:8000/my_assessments",
                    json={"username": username, "assessment_name": assessment_name},
                )
                assessments = res.json()["message"]
            else:
                st.warning(data["message"])

    if assessments:
        st.write("Assessments:", ",".join(assessments))
    else:
        st.write("You do not have an assessment")

    with st.form("Add"):
        assessment_name = st.selectbox("Select an assessment", [""] + assessments)
        add = st.form_submit_button(f"Add {selected_count} questions")
        # add = st.form_submit_button("Add questions")

        if add:
            res = session.post(
                "http://localhost:8000/add_questions",
                json={
                    "username": username,
                    "assessment_name": assessment_name,
                    "question_list": selected_qns,
                },
            )
            data = res.json()

            if data["status"]:
                st.success(
                    f"Successfully added questions: {', '.join(data['message'])}"
                )
            else:
                st.warning(data["message"])

    with st.form("Get Questions"):
        assessment_name = st.selectbox("Select an assessment", [""] + assessments)
        get = st.form_submit_button("Get questions")

        if get:
            res = session.get(
                # "http://localhost:8000/get_questions",
                "http://localhost:8000/display_assessment_questions",
                json={"username": username, "assessment_name": assessment_name},
            )
            if res.status_code != 200:
                st.error(f"Error fetching the questions in this assessment: {res.text}")
            else:
                qns = res.json()
                if not qns:
                    st.info(f"No questions in {assessment_name}")
                else:
                    df = pd.DataFrame(qns)
                    with st.container():
                        st.dataframe(df, width="stretch", height=250)
            # data = res.json()

            # if data["status"]:
            #     if len(data["message"]) > 0:
            #         questions = data["message"]
            #         st.success(
            #             f"Questions in {assessment_name}: {', '.join(data['message'])}"
            #         )
            #     else:
            #         st.success(f"No question in {assessment_name}")
            # else:
            #     st.warning(data["message"])

    # assessment_name = st.selectbox("Select an assessment", [""] + assessments)
    # res = session.get(
    #     "http://localhost:8000/get_questions",
    #     json={"username": username, "assessment_name": assessment_name},
    # )
    # data = res.json()
    # if data["status"]:
    #     if len(data["message"]) > 0:
    #         questions = data["message"]
    #     else:
    #         questions = []
    #         st.success("No question")
    # else:
    #     st.warning(data["message"])

    assessment_name = st.selectbox(
        "Select an assessment for question removal", [""] + assessments
    )
    if assessment_name:
        res = session.get(
            # "http://localhost:8000/get_questions",
            "http://localhost:8000/display_assessment_questions",
            json={"username": username, "assessment_name": assessment_name},
        )
        if res.status_code != 200:
            st.error(f"Error fetching the questions in this assessment: {res.text}")
        else:
            qns = res.json()
            if not qns:
                st.info(f"No questions in {assessment_name}")
            else:
                df = pd.DataFrame(qns)
                with st.form("Remove Questions"):
                    selected_remove = st.multiselect(
                        "Select Questions to Remove",
                        options=df["question_id"].to_list(),
                        format_func=lambda x: df.loc[
                            df["question_id"] == x, "question_text"
                        ].iloc[0],  # type: ignore
                    )
                    remove_submit = st.form_submit_button("Remove Selected Questions")
                    if remove_submit:
                        if not selected_remove:
                            st.warning("Please select at least 1 question to remove")
                        else:
                            res = session.post(
                                "http://localhost:8000/remove_questions",
                                json={
                                    "username": username,
                                    "assessment_name": assessment_name,
                                    "question_ids": selected_remove,
                                },
                            )
                            data = res.json()
                            if data["status"]:
                                st.success(data["message"])
                            else:
                                st.warning(data["message"])

    # with st.form("Remove"):
    #     try:
    #         to_remove = {}
    #         for q in questions:
    #             to_remove[q] = st.checkbox(q)
    #     except Exception as e:
    #         st.warning(e)

    #     remove = st.form_submit_button("Remove")
    #     selected_remove = [k for k, v in to_remove.items() if v]

    #     if remove:
    #         res = session.post(
    #             "http://localhost:8000/remove_questions",
    #             json={
    #                 "username": username,
    #                 "assessment_name": assessment_name,
    #                 "question_list": selected_remove,
    #             },
    #         )
    #         data = res.json()

    #         if data["status"]:
    #             st.success(f"{data['message']}")
    #         else:
    #             st.warning(data["message"])

    with st.form("Get overview"):
        assessment_name = st.selectbox("Select an assessment", [""] + assessments)
        overview = st.form_submit_button("Get overview")

        if overview:
            res = session.get(
                "http://localhost:8000/overview",
                json={"username": username, "assessment_name": assessment_name},
            )
            data = res.json()

            if data["status"]:
                st.write(data)
            else:
                st.warning(data["message"])
else:
    st.warning("Please login to access questions")
    with st.form("Login"):
        user_login = st.text_input("Enter your username")
        pass_login = st.text_input("Enter your password", type="password")
        login = st.form_submit_button("Login")

        if login:
            res = session.post(
                "http://localhost:8000/login",
                json={"username": user_login, "password": pass_login},
            )
            data = res.json()

            if data["status"]:
                st.success("Login success")
                st.rerun()
            else:
                st.warning(data["message"])
